# Refresh architecture

> **Update 09 Dec 2026:** automatic Power BI Desktop updates are now implemented and verified in the **Live edition**: PostgreSQL + DirectQuery + Automatic Page Refresh. See [LIVE_ARCHITECTURE.md](LIVE_ARCHITECTURE.md). The table below records the earlier investigation of Service and import-based options.

```
World Bank Finances One API ──(hourly :17 UTC cron, GitHub Actions)──► src/ingest.py
   DS00979 notices (India)                                           │ validate → diff → publish
   DS00005 awards  (India)                                           ▼
frankfurter.app USD/INR ───────────────────────────────► data/*.csv + data/refresh_status.json (GitHub, main)
                                                                     │ HTTPS (raw.githubusercontent.com, anonymous)
                                                                     ▼
                                       Power BI Desktop  ──  Home → Refresh (manual)
```

## What is automatic and what is not

| Step | Automatic? | Evidence |
|---|---|---|
| World Bank → GitHub `data/` | **Yes**, hourly cron `17 * * * *` (was daily `30 1 * * *` until 09 Dec) plus manual *Run workflow*; scheduled runs not yet observed (TEST_RESULTS P9) | First run 08 Dec 2026 20:41 IST, `status: success` |
| GitHub → Power BI Desktop | **No.** Desktop has no scheduled refresh. The user clicks **Home → Refresh** | Tested 08 Dec 2026 22:10 IST: full refresh, no errors |
| GitHub → Power BI Service | Possible only after *Publish* with a Pro/PPU licence; the Web source needs no gateway. **Not set up** (licence/account decision for the user) | — |

So the honest claim is: *the data source updates itself every day; the report shows the newest
published data whenever it is refreshed.* The Data Health page shows three separate clocks so a
reader can see the gap: **last good check** (GitHub), **Power BI refreshed** (this PC), and the
**latest notice / contract dates** in the source.

## Failure handling

- Each request retries; pagination continues until the API `count` is reached.
- Both extracts must pass checks (row count = API count, all rows India, ids present, amounts numeric) before either file is replaced.
- On failure the previous files stay, `refresh_status.json` records `status: failed` and the error, and the Action run is marked failed. The report's Source Status then shows *Failed - previous data kept*.
- If no successful check for 36+ hours, the report shows *Stale*.

## Historical CPPP section

The CPPP pages show a frozen snapshot dated 26 Jun 2026.

| Tables | Source | Refresh |
|---|---|---|
| `bid_distribution`, `monthly_trend`, `org_metrics`, `bidder_groups` (aggregates, no personal names) | Local `CPPP_DataFolder` if present, otherwise the public copies in `cppp_snapshot/` in this repository | Included in Home → Refresh. The files never change, so the values stay the snapshot |
| `awards_clean`, `supplier_org_pairs` (award-level, contain winner names) | Local `CPPP_DataFolder` only | Excluded from refresh |

The earlier "cyclic reference" error is resolved:
- Each query refreshed on its own (08 Dec).
- After the queries were rewritten, the six tables reloaded together (08 Dec 22:37).
- A full Home → Refresh including the four aggregate tables completed without errors (09 Dec 07:21 IST). KPIs unchanged: 5.76 lakh awards, ₹5,22,508 Cr, 6.59% single-bid, 648 organisations flagged.

## Free options for automatic report refresh (investigated 09 Dec 2026)

The owner has no work or school Microsoft account, so Power BI Service options are not available.

| Option | Free? | Verdict |
|---|---|---|
| Power BI Desktop scheduled refresh | – | **Does not exist.** Desktop refreshes only on Home → Refresh |
| Power BI Service, My workspace, scheduled refresh | Free licence | **Blocked:** sign-up needs a work or school account. Also, the local-file CPPP sources would need a gateway |
| Power BI Report Server (Developer edition) | Free for non-production | **Not adopted:** needs a SQL Server install and the separate Report Server build of Desktop. Too heavy for a portfolio laptop, and not licensed for production use |
| External tools (TOM/XMLA against Desktop's local engine) | Free | **Not adopted:** refresh is not in Microsoft's supported external-tool operations, and the .pbix on disk is not saved |
| Power Automate Desktop or Task Scheduler + keystroke/UI automation (open file → Refresh → Save) | Free | **Not adopted:** depends on screen layout, needs a signed-in, unlocked session and could not be tested end-to-end here. Ribbon KeyTips were checked and did not respond (09 Dec) |

**Conclusion:** there is no reliable, supported and free way to refresh Power BI Desktop automatically without an organisational account.

What is automatic:
- the data source (GitHub Actions, daily)
- the freshness signals inside the report

One click on **Home → Refresh** loads the latest published data. Verified after runs #1 and #2.

If an organisational account becomes available, the upgrade path is:
1. Point all six CPPP tables at web sources.
2. Publish to My workspace.
3. Set anonymous credentials for raw.githubusercontent.com and a daily schedule after 07:30 IST.
