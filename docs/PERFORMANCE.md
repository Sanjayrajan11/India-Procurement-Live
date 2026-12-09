# Performance (Premium Live, Power BI Desktop Performance Analyzer, 2026-12-09 14:50-15:00 IST)
Method: one Desktop instance, View > Performance analyzer > Start recording, then open pages (cold-ish render with DirectQuery). Numbers are read from the pane by the assistant; the JSON export was not saved. Single run, no repetition, so treat as indicative.
| Page | Slowest visuals (ms) | Typical |
|---|---|---|
| WB Suppliers & Market (page 3) | Table 1,533; Contracts by Contract Value Band 741; Table 780; Card 770; Contracts by procurement_method 659 | cards 261-629; page navigator 44; hero image 276; slicer 157 |
| WB Opportunities (page 2, after sync) | Bid invitations charts 486 | slicers 281-282; hero image 357; cards 445-478; page navigator 65 |
Observations
- No visual over 1.6 s. All DirectQuery visuals render in well under 2 s on a local PostgreSQL.
- The hero image visual (data-URI JPEG from a measure) costs 276-357 ms, comparable to a card, so the embedded photoreal approach is acceptable.
- Not measured: pages 1, 4-8, memory use inside Desktop (no process-level RAM numbers recorded), Import edition. Earlier hang cause: several Desktop instances open at once (91% RAM); with one instance the model opened and rendered normally.

## Automatic page refresh observation (2026-12-09 14:57-15:00 IST)
Recording started 14:57:31 on WB Opportunities (Premium Live), no clicks afterwards. The log filled with repeated complete re-query batches (cards 215-352 ms, slicers 61-74 ms, image 123-139 ms, table 736-781 ms, bid-invitation charts 190-281 ms): at least 3 in about 2.5 minutes. Per-batch timestamps are not shown by the pane, so exact cadence is not proven. This shows APR firing; it does not show a changed number (no source change happened in that window).
## RAM
Not measured numerically (no process-level reading was taken). Facts: a single Desktop instance opened, refreshed and rendered all 8 pages without freezing; the earlier freeze happened with several instances open (user reported 91% RAM, 59% after closing).

## Remaining pages and RAM (2026-12-09 15:05-15:15 IST, same single Desktop instance)
Pages recorded in order: 4, 5, 6, 7, 8 then 1. Values are read from the Performance Analyzer pane (not exported).
| Page | Observed durations (ms) |
|---|---|
| 4 WB Data Health | text boxes ~50; cards 326-673 (about 20 cards) |
| 5 CPPP Overview | charts 299 and 420; cards 299-328; tables 400 and 58 |
| 6 CPPP Review Queue | tables 242 and 106 |
| 7 CPPP Organisation Detail | button 228; chart 336; cards 310-358; tables 404 and 378 and 61 |
| 8 CPPP Method | page navigator 14; static content only |
| 1 WB Live Monitor (first load after the other pages) | **slowest page: "USD million by Year" 1,949; one card 3,044; most cards 600-1,350; hero image 887; Notices by Month 1,430; slicer 352** |
Finding: page 1 is the performance weak spot. It runs about 20 DirectQuery visuals at once and a first render took up to about 3 s for the slowest card. Not optimised in this project (no scope expansion); to improve, reduce the number of DirectQuery cards on page 1 or move them into one aggregated view.
RAM (Task Manager, read at ~15:15 IST): Power BI Desktop (1 instance, 34 processes) 1,877 MB; Brave 1,173 MB; Claude 800 MB; total system memory 81-84%. With one instance the machine stayed below the 85% threshold, but close to it, so other apps (browser) should be closed while using the Live edition.
Note: with Brave (28 processes, ~1.5 GB) open, system memory reached 88%; close other heavy apps before using the Live edition.
