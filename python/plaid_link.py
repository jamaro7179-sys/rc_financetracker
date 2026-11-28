import os, plaid
from dotenv import load_dotenv
from plaid.api import plaid_api
from plaid.model.country_code import CountryCode
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.link_token_create_hosted_link import LinkTokenCreateHostedLink
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.link_token_get_request import LinkTokenGetRequest
from plaid.model.link_token_transactions import LinkTokenTransactions
from plaid.model.products import Products

# 1. Read .env and log in to Plaid's API
load_dotenv()
api = plaid_api.PlaidApi(plaid.ApiClient(plaid.Configuration(
    host=plaid.Environment.Production,
    api_key={"clientId": os.environ["PLAID_CLIENT_ID"], "secret": os.environ["PLAID_SECRET"]})))

# 2. Ask for a Plaid-hosted bank login page
link = api.link_token_create(LinkTokenCreateRequest(
    client_name="RanchCash", 
    language="en", 
    country_codes=[CountryCode("US")],
    user=LinkTokenCreateRequestUser(client_user_id="jacob"),
    products=[Products("transactions")],
    transactions=LinkTokenTransactions(days_requested=730),
    hosted_link=LinkTokenCreateHostedLink()))

# 3. Pause while you log in through the browser
print("Open this URL:", link["hosted_link_url"])
input("Finish connecting your bank, then press Enter...")

# 4. Get the temporary public token and exchange it for the permanent one
info = api.link_token_get(LinkTokenGetRequest(link_token=link["link_token"])).to_dict()
for s in info.get("link_sessions") or []:
    for item in (s.get("results") or {}).get("item_add_results") or []:
        ex = api.item_public_token_exchange(
            ItemPublicTokenExchangeRequest(public_token=item["public_token"]))
        print("access_token:", ex["access_token"])
        