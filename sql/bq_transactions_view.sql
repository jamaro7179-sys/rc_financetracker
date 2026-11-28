-- creating view to see when transactions 'posted' or not */

CREATE OR REPLACE VIEW `ranchcash-financetracker.finances.bq_transactions_view` AS
SELECT
  *,
  DATETIME(created_at, 'America/Los_Angeles') AS created_at_pt,
  COALESCE(authorized_date, date) AS swipe_date,
  IF(pending, NULL, date) AS posted_date,
  IF(pending, 0, amount) AS posted_amount
FROM `ranchcash-financetracker.finances.transactions`
WHERE IFNULL(category_primary, '') NOT IN
  ('TRANSFER_IN', 'TRANSFER_OUT', 'LOAN_PAYMENTS', 'INCOME');