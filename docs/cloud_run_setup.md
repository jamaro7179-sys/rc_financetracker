# Cloud Run setup (console, one time)

Project: `ranchcash-financetracker`. Region: `us-central1`.

## 0. Before you start
- Commit and push the repo to GitHub (`.env` is git-ignored; never commit it).
- Add every bank's token to `.env` first, so you can copy the full list into the secret below.

## 1. Service account (IAM & Admin > Service Accounts > Create)
- Name: `plaid-sync`
- IAM & Admin > IAM > grant it **BigQuery Data Editor** and **BigQuery Job User**

## 2. Secrets (Secret Manager > Create secret)
Create three secrets, pasting each value with no quotes or trailing spaces:
- `PLAID_CLIENT_ID`
- `PLAID_SECRET`
- `PLAID_ACCESS_TOKENS` (comma-separated tokens, no spaces)

On each secret's Permissions tab, grant `plaid-sync` the **Secret Manager Secret Accessor** role.

## 3. Job (Cloud Run > Jobs > Create job)
- Source: deploy from the GitHub repository (it builds from the `Dockerfile`)
- Name `plaid-sync`, region `us-central1`
- Container > Variables & secrets: set `PLAID_ENV=Production`, then add the three secrets as environment variables
- Security > service account: `plaid-sync`
- Max retries: 1, task timeout: 10 minutes

## 4. Test
- Run the job from its page, then check BigQuery `sync_log` for a new row.

## 5. Schedule
- On the job page, add a **Scheduler trigger**: `0 8,20 * * *`, time zone America/Los_Angeles (8 AM and 8 PM).

## Adding a bank later
- Run `python python/plaid_link.py`, then Secret Manager > `PLAID_ACCESS_TOKENS` > New version with the full comma-separated list. The job picks up the latest version; no redeploy needed.
