// Rename the query: wb_notices
let
    Source  = Csv.Document(Web.Contents("https://raw.githubusercontent.com/Sanjayrajan11/india-procurement-live/main/data/india_procurement_notices.csv"),
                [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks  = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"publication_date", "deadline_date"}),
    Typed   = Table.TransformColumnTypes(Blanks, {
                {"id", Int64.Type}, {"publication_date", type date}, {"deadline_date", type date}}, "en-US")
in
    Typed
