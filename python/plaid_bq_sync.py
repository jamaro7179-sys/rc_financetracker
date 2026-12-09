"""Plaid -> BigQuery. Pulls full history and overwrites the tables each run."""
import os
import json
import datetime as dt
import plaid
from dotenv import load_dotenv
from plaid.api import plaid_api
from plaid.model.accounts_get_request import AccountsGetRequest
from plaid.model.transactions_sync_request import TransactionsSyncRequest
from google.cloud import bigquery

load_dotenv()
PROJECT = "ranchcash-financetracker"
D = f"{PROJECT}.finances"

api = plaid_api.PlaidApi(plaid.ApiClient(plaid.Configuration(
    host=getattr(plaid.Environment, os.environ.get("PLAID_ENV", "Production")),
    api_key={"clientId": os.environ["PLAID_CLIENT_ID"], "secret": os.environ["PLAID_SECRET"]})))
bq = bigquery.Client(project=PROJECT)
now = dt.datetime.now(dt.timezone.utc).isoformat()

# 1. Extract
txs, accounts = [], []
for token in os.environ["PLAID_ACCESS_TOKENS"].split(","):
    cursor, more = "", True
    while more:
        kw = {"cursor": cursor} if cursor else {}
        r = json.loads(json.dumps(api.transactions_sync(TransactionsSyncRequest(
            access_token=token.strip(), count=500, **kw)).to_dict(), default=str))
        txs += r["added"]
        cursor, more = r["next_cursor"], r["has_more"]
    accounts += json.loads(json.dumps(api.accounts_get(
        AccountsGetRequest(access_token=token.strip())).to_dict(), default=str))["accounts"]

if not txs:
    raise SystemExit("No transactions yet; tables unchanged. Retry in a few minutes.")

# 2. Reshape
rows = [{
    "transaction_id": t["transaction_id"],
    "account_id": t["account_id"],
    "amount": t["amount"],
    "date": t["date"],
    "authorized_date": t.get("authorized_date"),
    "merchant_name": t.get("merchant_name"),
    "name": t.get("name"),
    "website": t.get("website"),
    "category_primary": (t.get("personal_finance_category") or {}).get("primary"),
    "category_detailed": (t.get("personal_finance_category") or {}).get("detailed"),
    "pending": t["pending"],
    "iso_currency_code": t.get("iso_currency_code"),
    "created_at": now} for t in txs]

accts = [{**{k: a.get(k) for k in ("account_id", "official_name", "name", "type", "subtype", "mask")},
          "last_synced_at": now} for a in accounts]

# 3. Load
def load(table, data, mode):
    table_id = f"{D}.{table}"
    config = bigquery.LoadJobConfig(schema=bq.get_table(table_id).schema, write_disposition=mode)
    bq.load_table_from_json(data, table_id, job_config=config).result()

load("transactions", rows, "WRITE_TRUNCATE")
load("accounts", accts, "WRITE_TRUNCATE")
load("sync_log", [{
    "sync_id": now, 
    "run_at": now, 
    "transactions_pulled": len(rows), 
    "status": "ok"}], "WRITE_APPEND")

# How many transactions and accounts are there now
print(f"{len(rows)} transactions, {len(accts)} accounts")