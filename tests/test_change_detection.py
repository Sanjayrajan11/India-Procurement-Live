"""Offline test of ingest.py change detection (P10 mechanics), using the real committed CSVs.

No network and no invented records: the "source" is served from the real data/ files through
main(fetch=...). The previous-run files are copies of the same real files with known edits
(rows held back, one field altered, one real row served only in the previous run), so the
expected added/changed/removed counts are known exactly. Runs in a temp folder; data/ is
never touched. This proves the diff logic, it is NOT evidence of a real World Bank change.

Run:  python tests/test_change_detection.py
"""
import csv, json, os, shutil, sys, tempfile, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    notices, awards = load("india_procurement_notices.csv"), load("india_contract_awards.csv")
    tmp = tempfile.mkdtemp(prefix="ipm_diff_")
    try:
        # previous run = real files with known edits
        prev_n = [dict(r) for r in notices[3:]]                    # 3 notices only in new run -> added 3
        prev_n[0]["bid_description"] += " (old text)"              # 1 notice edited -> changed 1
        prev_a = [dict(r) for r in awards[2:]]                     # 2 awards only in new run -> added 2
        write(os.path.join(tmp, "india_procurement_notices.csv"), prev_n)
        write(os.path.join(tmp, "india_contract_awards.csv"), prev_a)
        shutil.copy(os.path.join(ROOT, "data", "refresh_status.json"), tmp)

        src_n = notices[:-1]                                       # last notice withdrawn -> removed 1
        src_a = awards

        def fetch(url, tries=4):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            if "datasetId" not in q:                               # FX call: fail -> keeps stored rate
                raise RuntimeError("offline")
            rows = src_n if q["datasetId"][0] == "DS00979" else src_a
            s, t = int(q["skip"][0]), int(q["top"][0])
            return {"count": len(rows), "data": rows[s:s + t]}

        os.environ["DATA_DIR"] = tmp
        import ingest
        ingest.DATA = tmp
        assert ingest.main(fetch=fetch) == 0, "ingest failed"
        st = json.load(open(os.path.join(tmp, "refresh_status.json"), encoding="utf-8"))
        got_n = st["notices"]["changes_since_previous_success"]
        got_a = st["awards"]["changes_since_previous_success"]
        exp_n = {"added": 3, "changed": 1, "removed": 1}
        exp_a = {"added": 2, "changed": 0, "removed": 0}
        print("notices", got_n, "expected", exp_n)
        print("awards ", got_a, "expected", exp_a)
        assert got_n == exp_n and got_a == exp_a, "change counts differ"
        assert st["status"] == "success" and st["initial_load"] is False
        assert st["notices"]["rows"] == len(src_n) and st["awards"]["rows"] == len(src_a)
        assert st["fx"].get("stale") is True                       # offline FX fell back correctly
        print("PASS")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
