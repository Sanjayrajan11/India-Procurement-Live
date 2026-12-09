# FALLBACK scheduler for the GitHub Actions refresh (used when the GitHub cron does not fire).
# Runs the SAME src/ingest.py against the official World Bank API, commits data/ and pushes. No secrets are stored here:
# pushing uses the Git credential you already have in Windows (Git Credential Manager).
# Skips itself when the published data is fresh (< 90 min old), so it never duplicates a working Actions run.
$cfg  = Join-Path $env:LOCALAPPDATA "IPM"
$log  = Join-Path $cfg "fallback.log"
$repo = Join-Path $cfg "runner\repo"
$url  = "https://github.com/Sanjayrajan11/india-procurement-live.git"
function L($m) { "$(Get-Date -Format s) $m" | Add-Content $log }
try {
  New-Item -ItemType Directory -Force (Join-Path $cfg "runner") | Out-Null
  if (-not (Test-Path (Join-Path $repo ".git"))) { L "cloning"; git clone --quiet $url $repo 2>&1 | ForEach-Object { L "$_" } }
  Set-Location $repo
  git config user.name  "ipm-local-scheduler"
  git config user.email "ipm-local-scheduler@users.noreply.github.com"
  git pull --rebase --quiet origin main 2>&1 | ForEach-Object { L "$_" }
  $st  = Get-Content "data\refresh_status.json" -Raw | ConvertFrom-Json
  $age = ((Get-Date).ToUniversalTime() - [datetime]::Parse($st.last_check_utc).ToUniversalTime()).TotalMinutes
  if ($age -lt 90) { L ("published data is {0:N0} min old: workflow healthy, nothing to do" -f $age); return }
  L ("published data is {0:N0} min old: running ingest" -f $age)
  $py = (Get-Content (Join-Path $cfg "python.txt")).Trim()
  & $py "src\ingest.py" 2>&1 | ForEach-Object { L "$_" }
  git add data/
  git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) { L "no changes to publish"; return }
  git commit --quiet -m ("data: local-scheduler refresh " + (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mmZ")) 2>&1 | ForEach-Object { L "$_" }
  git pull --rebase --quiet origin main 2>&1 | ForEach-Object { L "$_" }
  git push --quiet origin HEAD:main 2>&1 | ForEach-Object { L "$_" }
  L "pushed"
} catch { L "ERROR $_" }
