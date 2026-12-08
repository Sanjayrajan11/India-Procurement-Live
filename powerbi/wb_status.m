// Rename the query: wb_status   (one row: data freshness and the USD/INR rate used)
let
    J   = Json.Document(Web.Contents("https://raw.githubusercontent.com/Sanjayrajan11/india-procurement-live/main/data/refresh_status.json")),
    Row = #table(
        {"status", "initial_load", "last_check_utc", "last_successful_check_utc", "source_as_of_date",
         "latest_notice_publication", "latest_contract_signing", "notices_added", "notices_changed",
         "awards_added", "awards_changed", "usd_inr", "fx_date", "fx_source", "error"},
        {{ J[status], J[initial_load], J[last_check_utc], J[last_successful_check_utc], J[source_as_of_date],
           J[notices][latest_publication_date], J[awards][latest_signing_date],
           J[notices][changes_since_previous_success][added], J[notices][changes_since_previous_success][changed],
           J[awards][changes_since_previous_success][added], J[awards][changes_since_previous_success][changed],
           J[fx][usd_inr], J[fx][date], J[fx][source], J[error] }}),
    Typed = Table.TransformColumnTypes(Row, {{"usd_inr", type number}, {"notices_added", Int64.Type},
             {"notices_changed", Int64.Type}, {"awards_added", Int64.Type}, {"awards_changed", Int64.Type},
             {"latest_notice_publication", type date}, {"latest_contract_signing", type date},
             {"source_as_of_date", type date}}, "en-US")
in
    Typed
