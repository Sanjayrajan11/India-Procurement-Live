# One-time setup of the local live store for the Power BI Live edition. Run (no admin needed):
#   powershell -ExecutionPolicy Bypass -File "$HOME\Documents\india-procurement-live\local\setup_local.ps1"
# You are asked for passwords here; they are never written in plain text (the app password is stored DPAPI-encrypted for your Windows user).
$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$psql = Get-ChildItem "C:\Program Files\PostgreSQL\*\bin\psql.exe" | Sort-Object FullName -Descending | Select-Object -First 1
if (-not $psql) { throw "PostgreSQL not found under C:\Program Files\PostgreSQL. Install it first." }
$psql = $psql.FullName; Write-Host "Using $psql"
function Plain($s) { [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)) }

$su = Read-Host "PostgreSQL superuser (postgres) password" -AsSecureString
do {
  $app1 = Read-Host "Choose a password for the new database user ipm_app" -AsSecureString
  $app2 = Read-Host "Repeat it" -AsSecureString
  $same = (Plain $app1) -ceq (Plain $app2); if (-not $same) { Write-Host "Passwords differ, try again." }
} until ($same)
$appPlain = (Plain $app1).Replace("'", "''")

$env:PGPASSWORD = Plain $su
$exists = & $psql -h localhost -U postgres -tAc "SELECT 1 FROM pg_roles WHERE rolname='ipm_app'"
$verb = if ($exists -eq "1") { "ALTER" } else { "CREATE" }
"$verb ROLE ipm_app LOGIN PASSWORD '$appPlain';" | & $psql -h localhost -U postgres -q -v ON_ERROR_STOP=1
$db = & $psql -h localhost -U postgres -tAc "SELECT 1 FROM pg_database WHERE datname='ipm'"
if ($db -ne "1") { & $psql -h localhost -U postgres -q -c "CREATE DATABASE ipm OWNER ipm_app" }
$env:PGPASSWORD = Plain $app1
& $psql -h localhost -U ipm_app -d ipm -q -v ON_ERROR_STOP=1 -f (Join-Path $dir "schema.sql")
Remove-Item Env:PGPASSWORD

$cfg = Join-Path $env:LOCALAPPDATA "IPM"; New-Item -ItemType Directory -Force $cfg | Out-Null
$app1 | ConvertFrom-SecureString | Set-Content (Join-Path $cfg "pg.cred")

# Python + psycopg
$py = $null
foreach ($v in "3.12","3.11","3.14") { try { $p = & py "-$v" -c "import sys;print(sys.executable)" 2>$null; if ($LASTEXITCODE -eq 0 -and $p) { $py = $p.Trim(); break } } catch {} }
if (-not $py) { throw "Python launcher 'py' not found." }
Write-Host "Using Python $py"
& $py -m pip install --user --quiet "psycopg[binary]"
Set-Content (Join-Path $cfg "python.txt") $py

# Scheduled task: every 15 minutes while you are logged on
$action  = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$dir\run_ingest.ps1`""
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 15) -RepetitionDuration (New-TimeSpan -Days 3650)
$set     = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "IPM Local Ingestion" -Action $action -Trigger $trigger -Settings $set -Description "India Procurement Monitor: GitHub data -> local PostgreSQL every 15 min" -Force | Out-Null
Write-Host "Scheduled task registered. Running the first load now..."
& powershell -NoProfile -ExecutionPolicy Bypass -File "$dir\run_ingest.ps1" --force
Get-Content (Join-Path $cfg "ingest.log") -Tail 3
Write-Host "Setup complete."
