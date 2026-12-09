-- India Procurement Monitor: local live store (PostgreSQL). Loaded by local_ingest.py; read by Power BI (DirectQuery).
CREATE TABLE IF NOT EXISTS notices (
  id text PRIMARY KEY, notice_type text, publication_date date, deadline_date date, project_id text,
  procurement_category text, procurement_method text, bid_description text, sector text, country_name text, url text);
CREATE TABLE IF NOT EXISTS awards (
  wb_contract_number text, supplier_id text, contract_signing_date date, fiscal_year text, project_id text, project_name text,
  procurement_category text, procurement_method text, review_type text, supplier text, supplier_country text,
  supplier_contract_amount_usd numeric, borrower_contract_reference_number text, contract_description text, borrower_country text,
  PRIMARY KEY (wb_contract_number, supplier_id));
CREATE TABLE IF NOT EXISTS status (
  last_check_utc timestamp, source text, "datasets.notices" text, "datasets.awards" text, status text, initial_load boolean,
  last_successful_check_utc timestamp, source_as_of_date date,
  "notices.rows" bigint, "notices.duplicates_collapsed" bigint, "notices.latest_publication_date" date,
  "notices.changes_since_previous_success.added" bigint, "notices.changes_since_previous_success.changed" bigint, "notices.changes_since_previous_success.removed" bigint,
  "awards.rows" bigint, "awards.duplicates_collapsed" bigint, "awards.distinct_contracts" bigint, "awards.latest_signing_date" date, "awards.total_usd" numeric,
  "awards.changes_since_previous_success.added" bigint, "awards.changes_since_previous_success.changed" bigint, "awards.changes_since_previous_success.removed" bigint,
  "fx.usd_inr" double precision, "fx.date" date, "fx.source" text, error text,
  local_loaded_at timestamp, local_checked_at timestamp);
CREATE TABLE IF NOT EXISTS ingestion_log (
  checked_at timestamp PRIMARY KEY, source_last_check_utc timestamp, loaded boolean, notices_rows bigint, awards_rows bigint,
  notices_added bigint, notices_changed bigint, notices_removed bigint, awards_added bigint, awards_changed bigint, awards_removed bigint, note text);

CREATE OR REPLACE VIEW v_notices AS
SELECT n.*,
  (n.notice_type IN ('Invitation for Bids','Request for Expression of Interest','Invitation for Prequalification')) AS "Is Bid Opportunity",
  (n.deadline_date - current_date) AS "Days Remaining",
  CASE WHEN n.notice_type NOT IN ('Invitation for Bids','Request for Expression of Interest','Invitation for Prequalification') THEN 'Not a bid invitation'
       WHEN n.deadline_date IS NULL THEN 'No deadline published'
       WHEN n.deadline_date - current_date < 0 THEN 'Deadline passed'
       WHEN n.deadline_date - current_date <= 7 THEN 'Closing within 7 days'
       WHEN n.deadline_date - current_date <= 30 THEN 'Closing within 30 days'
       ELSE 'Open, 30+ days' END AS "Opportunity Status",
  CASE WHEN coalesce(n.sector,'') = '' THEN 'Not stated' WHEN position(';' IN n.sector) > 0 THEN left(n.sector, position(';' IN n.sector) - 1) ELSE n.sector END AS "Primary Sector",
  CASE WHEN coalesce(n.bid_description,'') = '' THEN n.notice_type || ' (no description published)' ELSE n.bid_description END AS "Notice Title"
FROM notices n;

CREATE OR REPLACE VIEW v_awards AS
WITH c AS (SELECT wb_contract_number, sum(supplier_contract_amount_usd) AS v FROM awards GROUP BY wb_contract_number)
SELECT a.*, c.v AS "Contract Value USD",
  CASE WHEN c.v < 10000 THEN 'Under $10K' WHEN c.v < 50000 THEN '$10K-50K' WHEN c.v < 250000 THEN '$50K-250K'
       WHEN c.v < 1000000 THEN '$250K-1M' WHEN c.v < 10000000 THEN '$1M-10M' ELSE '$10M and above' END AS "Contract Value Band",
  CASE WHEN c.v < 10000 THEN 1 WHEN c.v < 50000 THEN 2 WHEN c.v < 250000 THEN 3 WHEN c.v < 1000000 THEN 4 WHEN c.v < 10000000 THEN 5 ELSE 6 END AS "Contract Value Band Order",
  'https://projects.worldbank.org/en/projects-operations/project-detail/' || a.project_id AS "Project Page"
FROM awards a JOIN c USING (wb_contract_number);

CREATE OR REPLACE VIEW v_projects AS
SELECT project_id, max(project_name) AS project_name FROM awards GROUP BY project_id
UNION ALL
SELECT DISTINCT n.project_id, 'Project ' || n.project_id || ' (notices only)' FROM notices n
WHERE coalesce(n.project_id,'') <> '' AND NOT EXISTS (SELECT 1 FROM awards a WHERE a.project_id = n.project_id);

CREATE OR REPLACE VIEW v_status AS SELECT *, local_loaded_at AS pbi_refreshed_at FROM status;
