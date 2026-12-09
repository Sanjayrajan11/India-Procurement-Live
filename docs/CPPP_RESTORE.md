# CPPP historical pages on a fresh installation

| Page | Fresh clone (no local data) | Why |
|---|---|---|
| CPPP Overview | **Loads** after Home → Refresh | uses `bid_distribution`, `monthly_trend`, `bidder_groups` from `cppp_snapshot/` |
| CPPP Review Queue | **Loads** after Home → Refresh | uses `org_metrics` from `cppp_snapshot/` |
| CPPP Method | Static, always shown | no data |
| CPPP Organisation Detail (drill-through) | **Blank** | needs `awards_clean.csv` (274 MB, over GitHub's limit) and `supplier_org_pairs.csv`, which contain winner names, some of them individuals |

The public files in `cppp_snapshot/` are the name-free outputs of the CPPP pipeline (Project 1). They leave out the columns that hold firm or person names (`top_supplier`, `top_repeat_group`, `bidder_set`). The model fills those columns with blanks, and the visuals do not use them.

## Restoring the drill-through page
1. Rebuild the full CPPP outputs with the companion *procurement-competition-review* pipeline (Project 1, separate repository, not yet public).
2. In Power BI Desktop: **Transform data → Edit parameters → `CPPP_DataFolder`** = that `data` folder, then **Apply changes**. All six tables then load from the local folder.
3. Expected KPIs:
   - 5.76 lakh awards
   - ₹5,22,508 Cr
   - 6.59% single-bid
   - 41.35% exactly 3 bids
   - 648 organisations flagged
4. `awards_clean` and `supplier_org_pairs` are excluded from refresh, so they keep the snapshot.
