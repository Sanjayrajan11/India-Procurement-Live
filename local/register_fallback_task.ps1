# Registers the hourly FALLBACK refresh task (no admin needed). Run once:
#   powershell -ExecutionPolicy Bypass -File "$HOME\Documents\india-procurement-live\local\register_fallback_task.ps1"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$action  = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$dir\run_fallback_refresh.ps1`"" -WorkingDirectory $dir
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Hours 1) -RepetitionDuration (New-TimeSpan -Days 3650)
$set     = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "IPM Fallback Refresh" -Action $action -Trigger $trigger -Settings $set -Description "India Procurement Monitor: runs src/ingest.py and pushes data/ if the GitHub cron has not refreshed in 90 min" -Force | Out-Null
Start-ScheduledTask -TaskName "IPM Fallback Refresh"
Start-Sleep -Seconds 45
Get-ScheduledTaskInfo -TaskName "IPM Fallback Refresh" | Format-List LastRunTime, LastTaskResult, NextRunTime
Get-Content (Join-Path $env:LOCALAPPDATA "IPM\fallback.log") -Tail 8
