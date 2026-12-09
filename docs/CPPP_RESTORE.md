# Restoring the historical CPPP pages on a fresh installation

The four CPPP pages (Overview, Review Queue, Organisation Detail, Method) show a **frozen snapshot dated 26 Jun 2026**.
Their data is **not in this repository**, for two reasons:
- `awards_clean.csv` is about 274 MB, which is over GitHub's 100 MB file limit.
- The award-level files contain winner names, some of which are individuals.

What a fresh clone shows:
- The World Bank pages load fully after **Home → Refresh**.
- The CPPP pages open **blank, without errors**. Each CPPP query checks for its file and returns an empty table with the correct columns when the file is missing.

## Steps to restore
1. Rebuild the CPPP outputs with the companion *procurement-competition-review* pipeline (Project 1, separate repository, not yet public). Its pipeline writes these files to its `data/` folder:
   - `awards_clean.csv`
   - `bid_distribution.csv`
   - `bidder_groups.csv`
   - `monthly_trend.csv`
   - `org_metrics.csv`
   - `supplier_org_pairs.csv`
2. In Power BI Desktop: **Transform data → Edit parameters → `CPPP_DataFolder`** = that folder (for example `C:\procurement-competition\data`), then **Apply changes**.
3. The six tables reload together. *Verified 08 Dec 2026 22:37 IST.* Expected KPIs:
   - 5.76 lakh awards
   - ₹5,22,508 Cr
   - 6.59% single-bid
   - 41.35% exactly 3 bids
   - 648 organisations flagged
4. Save. The tables are set to *excluded from refresh*, so later **Home → Refresh** updates only the World Bank data and the snapshot stays unchanged.

The author's working copy keeps the snapshot in the PBIP cache, so the CPPP data survives closing and reopening. *Verified 09 Dec 2026.*
