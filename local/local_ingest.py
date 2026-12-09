"""Local ingestion service: GitHub-published World Bank data -> local PostgreSQL (for Power BI DirectQuery).
Runs every 15 minutes from Windows Task Scheduler (see setup_local.ps1). Standard library + psycopg 3.
Loads only when the published refresh_status.json has a new last_check_utc (or --force); every run is logged."""
import csv, io, json, os, sys, urllib.request, datetime as dt
import psycopg

BASE = "https://raw.githubusercontent.com/Sanjayrajan11/india-procurement-live/main/data/"
DSN = dict(host="localhost", port=5432, dbname="ipm", user="ipm_app", password=os.environ.get("PGPASSWORD", ""))

def get(name):
    req = urllib.request.Request(BASE + name, headers={"Cache-Control": "no-cache", "User-Agent": "ipm-local-ingest"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8")

def flat(d, p=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict): out.update(flat(v, f"{p}{k}."))
        else: out[f"{p}{k}"] = v
    return out

def copy_csv(cur, table, text, cols):
    rows = list(csv.DictReader(io.StringIO(text)))
    cur.execute(f"CREATE TEMP TABLE stage (LIKE {table} INCLUDING DEFAULTS) ON COMMIT DROP")
    with cur.copy(f"COPY stage ({', '.join(cols)}) FROM STDIN") as cp:
        for r in rows:
            cp.write_row([(r.get(c) or None) for c in cols])
    cur.execute(f"TRUNCATE {table}; INSERT INTO {table} SELECT * FROM stage; DROP TABLE stage")
    return len(rows)

def main():
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0, tzinfo=None)
    force = "--force" in sys.argv
    st = flat(json.loads(get("refresh_status.json")))
    src_check = st["last_check_utc"].replace("Z", "")
    with psycopg.connect(**DSN) as con, con.cursor() as cur:
        cur.execute("SELECT last_check_utc FROM status LIMIT 1")
        row = cur.fetchone(); prev = row[0].isoformat() if row and row[0] else None
        loaded = force or prev != src_check
        if loaded:
            if st.get("status") != "success":
                loaded = False; note = "source run failed - local data kept"
            else:
                n = get("india_procurement_notices.csv"); a = get("india_contract_awards.csv")
                nc = copy_csv(cur, "notices", n, ["id","notice_type","publication_date","deadline_date","project_id","procurement_category","procurement_method","bid_description","sector","country_name","url"])
                ac = copy_csv(cur, "awards", a, ["wb_contract_number","supplier_id","contract_signing_date","fiscal_year","project_id","project_name","procurement_category","procurement_method","review_type","supplier","supplier_country","supplier_contract_amount_usd","borrower_contract_reference_number","contract_description","borrower_country"])
                assert nc == st["notices.rows"] and ac == st["awards.rows"], (nc, ac)
                cols = [k for k in st if k not in ("datasets",)]
                cur.execute("TRUNCATE status")
                cur.execute(f'INSERT INTO status ({", ".join(chr(34)+c+chr(34) for c in cols)}, local_loaded_at, local_checked_at) VALUES ({", ".join(["%s"]*len(cols))}, %s, %s)',
                            [st[c] for c in cols] + [now, now])
                note = f"loaded {nc} notices, {ac} award rows"
        else:
            note = "no new published run"
        cur.execute("UPDATE status SET local_checked_at = %s", [now])
        cur.execute("INSERT INTO ingestion_log VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            [now, src_check, loaded, st["notices.rows"], st["awards.rows"],
             st["notices.changes_since_previous_success.added"], st["notices.changes_since_previous_success.changed"], st["notices.changes_since_previous_success.removed"],
             st["awards.changes_since_previous_success.added"], st["awards.changes_since_previous_success.changed"], st["awards.changes_since_previous_success.removed"], note])
    print(now.isoformat(), note)

if __name__ == "__main__":
    main()
