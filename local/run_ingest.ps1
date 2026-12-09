# Runs one local ingestion (called every 15 minutes by the "IPM Local Ingestion" scheduled task).
$cfg = Join-Path $env:LOCALAPPDATA "IPM"
$log = Join-Path $cfg "ingest.log"
"$(Get-Date -Format s) task start" | Add-Content $log
try {
  $dir = Split-Path -Parent $MyInvocation.MyCommand.Path
  $sec = Get-Content (Join-Path $cfg "pg.cred") | ConvertTo-SecureString
  $env:PGPASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
  $py = (Get-Content (Join-Path $cfg "python.txt")).Trim()
  & $py (Join-Path $dir "local_ingest.py") @args 2>&1 | ForEach-Object { "$_" } | Add-Content $log
} catch { "$(Get-Date -Format s) ERROR $_" | Add-Content $log }
finally { Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue }
