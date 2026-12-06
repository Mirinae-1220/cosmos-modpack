# Moving day, step 1 (mainpc, admin shell): clear the server, stop it for good, pack it for the VPS.
#   powershell -NoProfile -ExecutionPolicy Bypass -File mainpc-pack.ps1
# 1. kick-afk.ps1: exit 0 = nobody online (or everyone was AFK and got kicked), otherwise stop here and change nothing.
# 2. NO_AUTOSTART (the 10-minute watchdog task leaves the server alone), then server-stop.ps1 (saves, waits for java to exit).
# 3. tar of C:\cosmos-server with the same exclusions as snapshot.ps1, plus jdk (the VPS has its own Java) and NO_AUTOSTART.
# Prints MIGRATE_PACK={"archive":...,"bytes":...,"sha256":...}. Exit codes: 0 ok, 10 players active, 11 RCON failed,
# 12 stop failed, 13 tar failed. After exit 0 the server stays off on mainpc (NO_AUTOSTART stays).
param([string]$Server = 'C:\cosmos-server', [string]$Out = 'C:\cosmos-migrate')
$ErrorActionPreference = 'Stop'
$me = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { 'needs an admin shell'; exit 12 }

$online = [bool](Get-NetTCPConnection -LocalPort 25565 -State Listen -ErrorAction SilentlyContinue)
if ($online) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$Server\kick-afk.ps1"
    $code = $LASTEXITCODE
    if ($code -eq 1) { 'someone is active; nothing changed'; exit 10 }
    if ($code -ne 0) { "kick-afk failed ($code); nothing changed"; exit 11 }
}

# hold the backup lock until the end, so a scheduled snapshot cannot run (or be running) while the server stops
try { $lock = [IO.File]::Open("$Server\.snapshot.lock", 'OpenOrCreate', 'ReadWrite', 'None') } catch { 'a backup is running; try again in 10 minutes'; exit 11 }
Set-Content -LiteralPath "$Server\NO_AUTOSTART" -Value "moving to the VPS $(Get-Date -Format s)" -Encoding ascii
& powershell -NoProfile -ExecutionPolicy Bypass -File "$Server\server-stop.ps1"
if ($LASTEXITCODE -ne 0) { "server-stop.ps1 failed ($LASTEXITCODE)"; exit 12 }
if (Get-CimInstance Win32_Process -Filter "Name='java.exe'" | Where-Object { $_.ExecutablePath -eq "$Server\jdk\bin\java.exe" }) { 'java still running'; exit 12 }

New-Item -ItemType Directory -Force $Out | Out-Null
Get-ChildItem -LiteralPath $Out -Filter 'cosmos-migrate-*' -File | Remove-Item -Force
$name = 'cosmos-migrate-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.tar'
$tar = Join-Path $Out $name
$started = Get-Date
$ErrorActionPreference = 'Continue'
$tarOutput = @(& "$env:SystemRoot\System32\tar.exe" -cf $tar -C $Server --exclude=./simplebackups --exclude=./backups-manual --exclude=./logs --exclude=./crash-reports --exclude=./.snapshot.lock --exclude=./.save-off-marker --exclude=./.watchdog-fails --exclude=./.watchdog-last-run --exclude=./console-hidden.log --exclude=session.lock --exclude=./jdk --exclude=./NO_AUTOSTART . 2>&1)
$tarCode = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
if ($tarCode -ne 0) { "tar failed ($tarCode): $($tarOutput -join ' ')"; exit 13 }
$hash = (Get-FileHash -LiteralPath $tar -Algorithm SHA256).Hash.ToLower()
Set-Content -LiteralPath "$tar.sha256" -Value "$hash  $name" -Encoding ascii -NoNewline
$bytes = (Get-Item -LiteralPath $tar).Length
'MIGRATE_PACK=' + (@{ archive = $tar; bytes = $bytes; sha256 = $hash; seconds = [int]((Get-Date) - $started).TotalSeconds } | ConvertTo-Json -Compress)
