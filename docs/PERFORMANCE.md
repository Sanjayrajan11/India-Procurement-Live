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
