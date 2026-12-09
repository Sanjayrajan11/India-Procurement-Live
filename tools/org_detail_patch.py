"""Organisation Detail portability with privacy-safe aggregates.
awards_clean: local record-level file when CPPP_DataFolder has it (each row = 1 award);
otherwise cppp_snapshot/org_detail_aggregates.csv (org x bid-count groups, k>=5, small groups merged).
Count-based measures use SUM(award_count) etc., which is identical on record-level data.
supplier_org_pairs: local file, otherwise cppp_snapshot/supplier_rank_aggregates.csv (rank codes, >=5 awards)."""
import re, sys
from pathlib import Path
T = Path(sys.argv[1]) / "tables"
BASE = "https://raw.githubusercontent.com/Sanjayrajan11/india-procurement-live/main/cppp_snapshot/"
NEWCOLS = ["award_count", "single_bid_awards", "awards_with_bids"]

def patch(table, webfile, webtypes, add_local):
    p = T / f"{table}.tmdl"; s = p.read_text(encoding="utf-8")
    if webfile in s:
        print("already", table); return s, p
    s = s.replace("\texcludeFromModelRefresh\n", "")
    i = s.index("\t\t\t\t    Loaded = if not Available then Empty else\n")
    j = s.index("\t\t\t\tin\n\t\t\t\t    Loaded", i)
    local_block = s[i + len("\t\t\t\t    Loaded = if not Available then Empty else\n"):j]
    if add_local:
        local_block = local_block.replace('\n\t\t\t\t    in\n\t\t\t\t        #"Changed Type"\n',
            ',\n\t\t\t\t        #"Count cols" = Table.AddColumn(Table.AddColumn(Table.AddColumn(#"Changed Type", "award_count", each 1, Int64.Type), "single_bid_awards", each if [bids] = 1 then 1 else 0, Int64.Type), "awards_with_bids", each if [bids] = null then 0 else 1, Int64.Type)\n'
            '\t\t\t\t    in\n\t\t\t\t        #"Count cols"\n')
        assert '#"Count cols"' in local_block
    cols = re.search(r"Empty = #table\(type table \[(.*?)\], \{\}\)", s).group(1)
    names = re.findall(r'#"([^"]+)" =', cols)
    if add_local:
        names += NEWCOLS
    sel = "{" + ", ".join(f'"{n}"' for n in names) + "}"
    tl = "{" + ", ".join(f'{{"{c}", {t}}}' for c, t in webtypes) + "}"
    new = ("\t\t\t\t    Url = \"" + BASE + webfile + "\",\n"
           "\t\t\t\t    LocalData = if not Available then null else (\n" + local_block.rstrip("\n") + "),\n" +
           "\t\t\t\t    WebData = if Available then null else try Table.SelectColumns(Table.TransformColumnTypes(Table.PromoteHeaders(Csv.Document(Binary.Buffer(Web.Contents(Url)), [Delimiter=\",\", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]), "
           + tl + "), " + sel + ", MissingField.UseNull) otherwise null,\n"
           "\t\t\t\t    Loaded = if LocalData <> null then LocalData else if WebData <> null then WebData else Empty\n")
    s = s[:i] + new + s[j:]
    if add_local:
        s = s.replace("Empty = #table(type table [" + cols + "]", "Empty = #table(type table [" + cols + ', #"award_count" = Int64.Type, #"single_bid_awards" = Int64.Type, #"awards_with_bids" = Int64.Type]', 1)
    return s, p

s, p = patch("awards_clean", "org_detail_aggregates.csv",
    [("org", "type text"), ("bids", "Int64.Type"), ("award_count", "Int64.Type"), ("contract_value_rs", "type number"),
     ("single_bid_awards", "Int64.Type"), ("awards_with_bids", "Int64.Type"), ("description", "type text"), ("winner_raw", "type text")], True)
if "column award_count" not in s:
    s = s.replace("\tcolumn tender_id\n", "".join(
        f"\tcolumn {c}\n\t\tdataType: int64\n\t\tformatString: 0\n\t\tsummarizeBy: sum\n\t\tsourceColumn: {c}\n\n\t\tannotation SummarizationSetBy = Automatic\n\n" for c in NEWCOLS)
        + "\tcolumn tender_id\n", 1)
s = s.replace("measure 'D Awards' = FORMAT(COUNTROWS(awards_clean), \"#,0\")", "measure 'D Awards' = FORMAT(SUM(awards_clean[award_count]) + 0, \"#,0\")")
s = s.replace("measure 'D Award Count' = COUNTROWS(awards_clean)", "measure 'D Award Count' = SUM(awards_clean[award_count])")
s = s.replace("measure 'D Single-bid' = DIVIDE(CALCULATE(COUNTROWS(awards_clean), awards_clean[bids] = 1) + 0, CALCULATE(COUNTROWS(awards_clean), NOT ISBLANK(awards_clean[bids])))",
              "measure 'D Single-bid' = DIVIDE(SUM(awards_clean[single_bid_awards]) + 0, SUM(awards_clean[awards_with_bids]))")
assert "SUM(awards_clean[award_count])" in s and "single_bid_awards]) + 0" in s
p.write_text(s, encoding="utf-8"); print("patched awards_clean")
s, p = patch("supplier_org_pairs", "supplier_rank_aggregates.csv",
    [("org", "type text"), ("winner_norm", "type text"), ("awards", "Int64.Type"), ("value_rs", "type number"),
     ("single_bid_awards", "Int64.Type"), ("median_bids", "type number"), ("share_of_org_awards", "type number")], False)
p.write_text(s, encoding="utf-8"); print("patched supplier_org_pairs")
