# Refresh architecture

```
World Bank Finances One API ──(daily 07:00 IST, GitHub Actions)──► src/ingest.py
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
| World Bank → GitHub `data/` | **Yes**, daily cron `30 1 * * *` (01:30 UTC = 07:00 IST) plus manual *Run workflow* | First run 08 Dec 2026 20:41 IST, `status: success` |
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

The six CPPP tables (`awards_clean`, `bid_distribution`, `bidder_groups`, `monthly_trend`,
`org_metrics`, `supplier_org_pairs`) are a **frozen snapshot dated 26 Jun 2026**. They are kept
immutable by design and set to **excludeFromModelRefresh**, so Home → Refresh updates only the
World Bank tables.

Investigation of the earlier "cyclic reference" error:
- Each CPPP query refreshes on its own without error (tested 22:29 and 22:30 IST).
- The error appeared only when they were refreshed in the same batch as everything else.
- The queries were repaired: they now read from a Power Query parameter `CPPP_DataFolder` and return an empty table with the correct columns when the folder is absent.
- After the repair all six reloaded together without error (22:37 IST) and the KPIs were unchanged.
- They stay excluded from refresh by design, not because they are broken.

## Free options for automatic report refresh (investigated, not implemented)

| Option | Cost | Status |
|---|---|---|
| Power BI Service, **My workspace**, scheduled refresh | Free licence (needs a work/school Microsoft account) | Supported for free users in My workspace; the Web/GitHub source needs no gateway. Needs a WB-only copy of the model because the CPPP local-file source would require a gateway. Requires the user's sign-in, so not done |
| Power Automate Desktop UI flow (open file → Refresh → Save) on a Windows schedule | Free with Windows | Possible but fragile (UI automation), PC must be on |
| Power BI Desktop scheduled refresh | — | Not a Desktop feature |

Current state: **data ingestion is automatic; Power BI refresh is manual.**
