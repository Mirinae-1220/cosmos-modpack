# Copies the running Windows server to a backup folder without stopping it.
# save-off and save-all flush first, copy, then save-on (always, even if the copy fails).
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File snapshot.ps1 -Server <server dir> -Dest <backup dir>
param(
    [Parameter(Mandatory)] [string]$Server,
    [Parameter(Mandatory)] [string]$Dest,
    [string]$Rcon = (Join-Path $PSScriptRoot '..\tools\rcon.py')
)
$ErrorActionPreference = 'Stop'
$pw = (Get-Content "$Server\server.properties" | Where-Object { $_ -like 'rcon.password=*' }) -replace 'rcon.password=', ''
$online = [bool](Get-NetTCPConnection -LocalPort 25565 -State Listen -ErrorAction SilentlyContinue)
if ($online) { python -I $Rcon $pw 'save-off' 'save-all flush' | Out-Host; Start-Sleep -Seconds 5 }
try {
    # skip old backups and logs; jdk is kept so the copy can run on another Windows PC as is
    robocopy $Server $Dest /MIR /R:2 /W:2 /NFL /NDL /NP /XD "$Server\simplebackups" "$Server\backups-manual" "$Server\logs" "$Server\crash-reports" | Out-Host
    if ($LASTEXITCODE -ge 8) { throw "robocopy failed ($LASTEXITCODE)" }
    Set-Content "$Dest\SNAPSHOT.txt" ("snapshot " + (Get-Date -Format 'yyyy-MM-dd HH:mm') + " from " + $env:COMPUTERNAME) -Encoding UTF8
} finally {
    if ($online) { python -I $Rcon $pw 'save-on' | Out-Host }
}
