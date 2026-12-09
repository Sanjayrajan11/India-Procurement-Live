# (Re)registers the 15-minute local ingestion task and shows its status. No admin needed.
#   powershell -ExecutionPolicy Bypass -File "$HOME\Documents\india-procurement-live\local\register_task.ps1"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$action  = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$dir\run_ingest.ps1`"" -WorkingDirectory $dir
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 15) -RepetitionDuration (New-TimeSpan -Days 3650)
$set     = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "IPM Local Ingestion" -Action $action -Trigger $trigger -Settings $set -Description "India Procurement Monitor: GitHub data -> local PostgreSQL every 15 min" -Force | Out-Null
Start-ScheduledTask -TaskName "IPM Local Ingestion"
Start-Sleep -Seconds 20
Get-ScheduledTaskInfo -TaskName "IPM Local Ingestion" | Format-List LastRunTime, LastTaskResult, NextRunTime
Get-Content (Join-Path $env:LOCALAPPDATA "IPM\ingest.log") -Tail 4
