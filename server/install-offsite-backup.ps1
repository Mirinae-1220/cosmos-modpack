$ErrorActionPreference = 'Stop'
$script = 'C:\cosmos-mc\ops\offsite-backup.ps1'
if (-not (Test-Path -LiteralPath $script)) { throw 'Deploy offsite-backup.ps1 and offsite-backup.local.json first' }
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$script`"" -WorkingDirectory 'C:\cosmos-mc\ops'
$trigger = New-ScheduledTaskTrigger -Daily -At '06:10'
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType S4U -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1) -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'COSMOS Minecraft offsite backup' -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'Minecraft snapshot from mainpc to minipc and NAS; verifies SHA256 and keeps three archives' -Force | Out-Null
Get-ScheduledTaskInfo -TaskName 'COSMOS Minecraft offsite backup' | Select-Object NextRunTime,LastTaskResult
