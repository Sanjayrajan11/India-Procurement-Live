// Power Query > New Source > Blank Query > Advanced Editor > paste. Rename the query: wb_awards
let
    Source  = Csv.Document(Web.Contents("https://raw.githubusercontent.com/Sanjayrajan11/india-procurement-live/main/data/india_contract_awards.csv"),
                [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks  = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"contract_signing_date", "supplier_contract_amount_usd"}),
    Typed   = Table.TransformColumnTypes(Blanks, {
                {"wb_contract_number", type text}, {"supplier_id", type text},
                {"contract_signing_date", type date}, {"supplier_contract_amount_usd", type number}}, "en-US"),
    // Official World Bank contract page for each award (searchable by contract number)
    Link    = Table.AddColumn(Typed, "source_url", each
                "https://projects.worldbank.org/en/projects-operations/project-detail/" & [project_id], type text)
in
    Link
