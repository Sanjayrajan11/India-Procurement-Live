"""Daily ingestion of World Bank-financed procurement in India.

Sources (World Bank Finances One, CC BY 4.0):
  Tender notices    DS00979 / RS00909  filter: country_name = 'India'
  Contract awards   DS00005 / RS00005  filter: borrower_country = 'India'

Outputs (committed to the repo, read by Power BI over HTTPS):
  data/india_procurement_notices.csv
  data/india_contract_awards.csv
  data/refresh_status.json

Rules:
  * Both extracts are validated before either file is replaced. Any failure keeps the last
    good files and is recorded in refresh_status.json as status = "failed".
  * Award rows are one row per contract x supplier (joint ventures have several rows). The
    award-count KPI must count distinct wb_contract_number.
  * supplier_contract_amount_usd is in US dollars, as published. An approximate INR column
    is added using the ECB USD/INR reference rate of the run date (stored in the status file).

Standard library only, so the GitHub Action needs no installs.
"""
import csv, hashlib, io, json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

API = "https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice"
PAGE = 1000
DATA = os.environ.get("DATA_DIR", "data")
MIN_ROWS = int(os.environ.get("MIN_ROWS", "1000"))   # sanity floor; real extracts are 35k+
FX_URLS = ["https://api.frankfurter.app/latest?from=USD&to=INR",
           "https://open.er-api.com/v6/latest/USD"]

NOTICE_COLS = ["id", "notice_type", "publication_date", "deadline_date", "project_id",
               "procurement_category", "procurement_method", "bid_description", "sector",
               "country_name", "url"]
AWARD_COLS = ["wb_contract_number", "supplier_id", "contract_signing_date", "fiscal_year",
              "project_id", "project_name", "procurement_category", "procurement_method",
              "review_type", "supplier", "supplier_country", "supplier_contract_amount_usd",
              "borrower_contract_reference_number", "contract_description", "borrower_country"]
DATE_COLS = {"publication_date", "deadline_date", "contract_signing_date"}


def log(msg):
    print(f"[{datetime.now(timezone.utc):%H:%M:%S}Z] {msg}", flush=True)


def get_json(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "india-procurement-live/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:                      # network error, bad JSON, HTTP error
            last = e
            wait = 5 * 2 ** i
            log(f"  retry {i + 1}/{tries} after {wait}s: {e}")
            time.sleep(0 if os.environ.get("NO_SLEEP") else wait)
    raise RuntimeError(f"request failed after {tries} tries: {url} :: {last}")


def fetch_all(dataset, resource, flt, fetch=get_json):
    rows, skip, total = [], 0, None
    while True:
        q = urllib.parse.urlencode({"datasetId": dataset, "resourceId": resource, "type": "json",
                                    "top": PAGE, "skip": skip, "filter": flt})
        page = fetch(f"{API}?{q}")
        if not isinstance(page, dict) or "data" not in page or "count" not in page:
            raise RuntimeError(f"unexpected response shape from {dataset}")
        if total is None:
            total = int(page["count"])
        elif int(page["count"]) != total:
            raise RuntimeError(f"{dataset}: record count changed during download")
        rows.extend(page["data"])
        skip += PAGE
        if not page["data"] or skip >= total:
            break
    if len(rows) != total:
        raise RuntimeError(f"{dataset}: incomplete download, got {len(rows)} of {total}")
    log(f"{dataset}: {total} rows")
    return rows


def iso(d):
    if not d:
        return ""
    for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(str(d)[:19], fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return str(d)


def clean(v):
    if v is None:
        return ""
    return " ".join(str(v).split())          # flattens line breaks that split CSV rows


def shape(rows, cols, keys, country_field):
    out, seen = {}, 0
    for r in rows:
        if r.get(country_field) != "India":
            raise RuntimeError(f"non-India row slipped through the filter: {r.get(country_field)}")
        rec = {c: (iso(r.get(c)) if c in DATE_COLS else clean(r.get(c))) for c in cols}
        k = tuple(rec[x] for x in keys)
        if not all(k):
            raise RuntimeError(f"row without a stable id: {k}")
        if k in out:
            seen += 1                          # exact repeat of the same id: keep the last one
        out[k] = rec
    return out, seen


def validate(notices, awards):
    if len(notices) < MIN_ROWS or len(awards) < MIN_ROWS:
        raise RuntimeError(f"suspiciously small extract: {len(notices)} notices, {len(awards)} awards")
    for rec in list(awards.values())[:50]:
        float(rec["supplier_contract_amount_usd"])  # amounts must be numeric


def read_prev(path, keys):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", newline="") as f:
        return {tuple(r[k] for k in keys): r for r in csv.DictReader(f)}


def diff(prev, cur):
    if prev is None:
        return {"added": len(cur), "changed": 0, "removed": 0}
    h = lambda r: hashlib.md5(json.dumps(r, sort_keys=True).encode()).hexdigest()
    added = sum(1 for k in cur if k not in prev)
    changed = sum(1 for k in cur if k in prev and h(cur[k]) != h({c: prev[k].get(c, "") for c in cur[k]}))
    removed = sum(1 for k in prev if k not in cur)
    return {"added": added, "changed": changed, "removed": removed}


def write_csv(path, cols, recs, sort_key, extra=None):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols + (extra or []))
        w.writeheader()
        for k in sorted(recs, key=sort_key):
            w.writerow(recs[k])
    return tmp


def fx_rate(prev_status, fetch=get_json):
    for u in FX_URLS:
        try:
            j = fetch(u, tries=2)
            rate = j.get("rates", {}).get("INR")
            if rate:
                return {"usd_inr": float(rate), "date": j.get("date") or j.get("time_last_update_utc", "")[:16],
                        "source": u.split("/")[2]}
        except Exception as e:
            log(f"fx source failed: {e}")
    if prev_status and prev_status.get("fx"):
        log("fx: keeping previous rate")
        return {**prev_status["fx"], "stale": True}
    raise RuntimeError("no USD/INR rate available")


def main(fetch=get_json):
    os.makedirs(DATA, exist_ok=True)
    p_not = os.path.join(DATA, "india_procurement_notices.csv")
    p_awd = os.path.join(DATA, "india_contract_awards.csv")
    p_st = os.path.join(DATA, "refresh_status.json")
    prev_status = json.load(open(p_st, encoding="utf-8")) if os.path.exists(p_st) else {}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    status = dict(prev_status)                # on failure the last good counts stay visible
    status.update({"last_check_utc": now, "source": "World Bank Finances One (CC BY 4.0)",
                   "datasets": {"notices": "DS00979/RS00909", "awards": "DS00005/RS00005"}})
    try:
        raw_n = fetch_all("DS00979", "RS00909", "country_name='India'", fetch)
        raw_a = fetch_all("DS00005", "RS00005", "borrower_country='India'", fetch)
        notices, dup_n = shape(raw_n, NOTICE_COLS, ["id"], "country_name")
        awards, dup_a = shape(raw_a, AWARD_COLS, ["wb_contract_number", "supplier_id"], "borrower_country")
        validate(notices, awards)
        fx = fx_rate(prev_status, fetch)          # applied in Power BI, not per row, so files only
        as_of = max((iso(r.get("as_of_date")) for r in raw_a), default="")  # change when data does

        prev_n = read_prev(p_not, ["id"])
        prev_a = read_prev(p_awd, ["wb_contract_number", "supplier_id"])
        initial = prev_n is None or prev_a is None
        ch_n, ch_a = diff(prev_n, notices), diff(prev_a, awards)

        tn = write_csv(p_not, NOTICE_COLS, notices, lambda k: int(k[0]) if k[0].isdigit() else 0)
        ta = write_csv(p_awd, AWARD_COLS, awards, lambda k: k)
        os.replace(tn, p_not)                 # both files validated and written: publish together
        os.replace(ta, p_awd)

        status.update({
            "status": "success",
            "initial_load": initial,
            "last_successful_check_utc": now,
            "source_as_of_date": as_of,
            "notices": {"rows": len(notices), "duplicates_collapsed": dup_n,
                        "latest_publication_date": max(r["publication_date"] for r in notices.values()),
                        "changes_since_previous_success": ch_n},
            "awards": {"rows": len(awards), "duplicates_collapsed": dup_a,
                       "distinct_contracts": len({k[0] for k in awards}),
                       "latest_signing_date": max(r["contract_signing_date"] for r in awards.values()),
                       "total_usd": round(sum(float(r["supplier_contract_amount_usd"]) for r in awards.values()), 2),
                       "changes_since_previous_success": ch_a},
            "fx": fx,
            "error": None,
        })
        log(f"success: notices {ch_n}, awards {ch_a}, initial_load={initial}")
        ok = True
    except Exception as e:
        status.update({"status": "failed", "error": str(e)[:500]})
        print(f"::error::ingestion failed, previous data kept: {e}", flush=True)
        ok = False
    with open(p_st, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
