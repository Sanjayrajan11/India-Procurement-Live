# Performance
Status: NOT MEASURED. Performance Analyzer was deliberately not run after Power BI froze at 91% RAM when several instances were open. Only observations exist:
- Photoreal images are embedded as 448x299 JPEG data URIs (20-26 KB each) so the `Hero Scene` measure stays small; model file ~110 KB for dim_category.
- Premium Live opened and rendered all pages on a single instance; first open needs two one-time refreshes.
- No numeric visual load times were recorded. To measure: View > Performance analyzer > Start recording > Refresh visuals, then export JSON.
