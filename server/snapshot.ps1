# Packs the running Windows server into one .tar file without stopping it, then copies it to each destination.
# save-off and save-all flush first, pack, then save-on (always, even if packing fails).
# One archive file instead of a folder tree: the ipTIME NAS lists some copied folders wrongly over SMB.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File snapshot.ps1 -Server <server dir> -Dest <dir>[,<dir>...] [-Keep 3]
param(
    [Parameter(Mandatory)] [string]$Server,
    [Parameter(Mandatory)] [string[]]$Dest,
    [int]$Keep = 3,
    [string]$Stage = $env:TEMP,
    [string]$Rcon
)
$ErrorActionPreference = 'Stop'
if (-not $Rcon) { $Rcon = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) '..\tools\rcon.py' }
$pw = (Get-Content "$Server\server.properties" | Where-Object { $_ -like 'rcon.password=*' }) -replace 'rcon.password=', ''
$name = 'cosmos-server-' + (Get-Date -Format 'yyyyMMdd-HHmm') + '.tar'
$tar = Join-Path $Stage $name
$online = [bool](Get-NetTCPConnection -LocalPort 25565 -State Listen -ErrorAction SilentlyContinue)
if ($online) { python -I $Rcon $pw 'save-off' 'save-all flush' | Out-Host; Start-Sleep -Seconds 5 }
try {
    # old backups and logs are skipped; jdk is kept so the archive runs on another Windows PC as is
    tar -cf $tar -C $Server --exclude=./simplebackups --exclude=./backups-manual --exclude=./logs --exclude=./crash-reports --exclude=session.lock .
    if ($LASTEXITCODE -ne 0) { throw "tar failed ($LASTEXITCODE)" }
} finally {
    if ($online) { python -I $Rcon $pw 'save-on' | Out-Host }
}
$hash = (Get-FileHash $tar -Algorithm SHA256).Hash
foreach ($d in $Dest) {
    New-Item -ItemType Directory -Force $d | Out-Null
    Copy-Item $tar $d -Force
    if ((Get-FileHash (Join-Path $d $name) -Algorithm SHA256).Hash -ne $hash) { throw "hash mismatch at $d" }
    Set-Content (Join-Path $d "$name.sha256") "$hash  $name" -Encoding ascii
    Get-ChildItem $d -Filter 'cosmos-server-*.tar' | Sort-Object Name -Descending | Select-Object -Skip $Keep |
        ForEach-Object { Remove-Item $_.FullName, "$($_.FullName).sha256" -Force -ErrorAction SilentlyContinue }
    "copied to $d"
}
Remove-Item $tar -Force
"$name $hash"
