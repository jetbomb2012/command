# Stage a read-only scheduled task for Codex-175, WITHOUT enabling it.
$ErrorActionPreference = 'Stop'
$base = Join-Path $env:LOCALAPPDATA 'CastleDispatch'
New-Item -ItemType Directory -Force -Path $base | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'receiver.py') (Join-Path $base 'receiver.py') -Force
$py = (Get-Command python -ErrorAction Stop).Source
$arg = '"' + (Join-Path $base 'receiver.py') + '" --role 175 --state-dir "' + (Join-Path $base 'state') + '"'
$action = New-ScheduledTaskAction -Execute $py -Argument $arg -WorkingDirectory $base
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(5) -RepetitionInterval (New-TimeSpan -Hours 1)
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName 'CastleDispatchReadOnly175' -Action $action -Trigger $trigger -Settings $settings -Description 'Read-only GitHub issue observation; no Codex execution' -Force | Out-Null
Disable-ScheduledTask -TaskName 'CastleDispatchReadOnly175' | Out-Null
Write-Host 'STAGED, DISABLED. After review: Enable-ScheduledTask -TaskName CastleDispatchReadOnly175'
