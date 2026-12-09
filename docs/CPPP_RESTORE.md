# CPPP historical pages on a fresh installation

| Page | Fresh clone (no local data) | Source in this repository |
|---|---|---|
| CPPP Overview | Loads after Home → Refresh | `cppp_snapshot/bid_distribution.csv`, `monthly_trend.csv`, `bidder_groups.csv` |
| CPPP Review Queue | Loads | `cppp_snapshot/org_metrics.csv` |
| CPPP Organisation Detail (drill-through) | Loads **privacy-safe aggregates** | `cppp_snapshot/org_detail_aggregates.csv`, `supplier_rank_aggregates.csv` |
| CPPP Method | Static | none |

## Why aggregates, not award rows
- **Redistribution rights:** no reuse licence specific to the CPPP portal could be confirmed. Indian government site copyright policies differ: some allow free reproduction, others require permission.
- **Re-identification:** award rows can be looked up on the public portal by organisation, date and exact value, which reveals the winner even when names are replaced by codes.

So only aggregates are published:
- **Bid-count groups:** the 648 flagged organisations × bid-count groups. Groups with fewer than 5 awards are merged into one "smaller groups" row.
- **Supplier ranks:** "Supplier #1, #2…" by value. Listed only when the supplier has 5 or more awards.
- **Withheld:** no names, item descriptions, tender ids or dates.

## Accuracy
- Award counts, contract values and single-bid shares per organisation equal the record-level figures exactly.
- Checked by script for all 648 organisations: 56,916 awards, counts and single-bid counts identical, maximum value difference 8e-6 Rs (floating point).
- The model counts awards with `SUM(award_count)`, which gives the same result on the local record-level data (one row = one award).

## Restoring full record-level detail (local only)
Rebuild the CPPP outputs with the companion *procurement-competition-review* pipeline. Then set **Transform data → Edit parameters → `CPPP_DataFolder`** to its `data` folder and apply.

The local files take precedence over the aggregates. Verified: Organisation Detail for Zilla Parishad > Bankura > INDASDIGHALGRAM shows the same 56 awards / ₹0.95 Cr / 0.00% / 70.97% with record-level rows.

## Refresh note
All six CPPP tables are refreshed in sequence (`maxParallelismPerRefresh: 1`). Loading them in parallel caused the earlier "cyclic reference" error; sequential loading fixed it (verified 09 Dec).
