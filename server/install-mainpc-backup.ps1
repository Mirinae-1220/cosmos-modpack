# Registers the daily task "cosmos-backup" on the main PC (administrator shell). Deploy it next to snapshot.ps1 and
# backup-to-vps.py in <server>\backup-tools\server and run it there. It runs as the current user without a login (S4U),
# because the key for the VPS is in that user's .ssh folder.
$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$script = Join-Path $dir 'backup-to-vps.py'
if (-not (Test-Path -LiteralPath $script)) { throw 'backup-to-vps.py is missing' }
$action = New-ScheduledTaskAction -Execute (Get-Command python).Source -Argument "-I `"$script`"" -WorkingDirectory $dir
$trigger = New-ScheduledTaskTrigger -Daily -At '05:00'
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType S4U -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 4) -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'cosmos-backup' -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'cosmos Minecraft server: daily snapshot, copy to the VPS (which sends it to the NAS)' -Force | Out-Null
Get-ScheduledTaskInfo -TaskName 'cosmos-backup' | Select-Object NextRunTime,LastTaskResult
