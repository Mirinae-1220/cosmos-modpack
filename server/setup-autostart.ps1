# One-time setup, run as administrator: firewall rules for this server's java and the "cosmos-server" task
# (runs as SYSTEM at boot and every 10 minutes, no login needed). Writes the result to setup-autostart.log.
$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $dir 'setup-autostart.log'
try {
    $java = Join-Path $dir 'jdk\bin\java.exe'
    Get-NetFirewallRule -DisplayName 'cosmos-server java*' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    # game 25565 (TCP, and UDP for Sable), voice chat 24454 UDP. RCON 25598 stays closed to other machines.
    New-NetFirewallRule -DisplayName 'cosmos-server java TCP' -Direction Inbound -Action Allow -Program $java -Protocol TCP -LocalPort 25565 -Profile Any | Out-Null
    New-NetFirewallRule -DisplayName 'cosmos-server java UDP' -Direction Inbound -Action Allow -Program $java -Protocol UDP -LocalPort 25565,24454 -Profile Any | Out-Null

    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$dir\server-watchdog.ps1`"" -WorkingDirectory $dir
    $boot = New-ScheduledTaskTrigger -AtStartup
    $boot.Delay = 'PT1M'
    $every = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) -RepetitionInterval (New-TimeSpan -Minutes 10)
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
    $principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
    Register-ScheduledTask -TaskName 'cosmos-server' -Action $action -Trigger $boot, $every -Settings $settings -Principal $principal -Description 'cosmos Minecraft server: start at boot, restart if down (skip while NO_AUTOSTART exists)' -Force | Out-Null
    'ok ' + (Get-Date -Format s) | Set-Content $log -Encoding UTF8
} catch {
    ('error ' + $_.Exception.Message) | Set-Content $log -Encoding UTF8
}
