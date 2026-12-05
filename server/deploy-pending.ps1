# Applies the server side of pack 1.1.14-1.1.16 to the Windows home server:
# death mod 1.0.6, TrashSlot, LC coin mint (copper only), skill tree datapack, quest book.
# Refuses to run while anyone is online. Stops the server, swaps files, does NOT start it again
# (start it with server-start.ps1 or the cosmos-server scheduled task).
param(
    [Parameter(Mandatory)] [string]$Server,
    [string]$Repo,
    [Parameter(Mandatory)] [string]$TrashJar
)
$ErrorActionPreference = 'Stop'
if (-not $Repo) { $Repo = (Resolve-Path (Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) '..')).Path }
$rcon = Join-Path $Repo 'tools\rcon.py'
$pack = Join-Path $Repo 'pack\files\server'
$pw = (Get-Content "$Server\server.properties" | Where-Object { $_ -like 'rcon.password=*' }) -replace 'rcon.password=', ''
if (-not (Test-Path $TrashJar)) { throw "TrashSlot jar not found: $TrashJar" }
if (-not (Test-Path "$pack\mods\cosmos-death-1.0.6.jar")) { throw 'repo has no cosmos-death-1.0.6.jar (wrong branch?)' }

if (Get-NetTCPConnection -LocalPort 25565 -State Listen -ErrorAction SilentlyContinue) {
    $list = (python -I $rcon $pw list) -join ' '
    "before: $list"
    if ($list -notmatch 'There are 0 of') { throw 'players online, not stopping' }
    # end the restart loop, then save and stop
    Get-CimInstance Win32_Process -Filter "Name='cmd.exe'" | Where-Object { $_.CommandLine -like "*$Server\run-server.bat*" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    python -I $rcon $pw 'save-all flush' 'stop'
    $deadline = (Get-Date).AddSeconds(150)
    while ((Get-Date) -lt $deadline -and (Get-NetTCPConnection -LocalPort 25565 -State Listen -ErrorAction SilentlyContinue)) { Start-Sleep -Seconds 2 }
    $deadline = (Get-Date).AddSeconds(60)
    while ((Get-Date) -lt $deadline -and (Get-CimInstance Win32_Process -Filter "Name='java.exe'" | Where-Object { $_.CommandLine -like '*neoforge*' -and $_.CommandLine -like '*nogui*' })) { Start-Sleep -Seconds 2 }
    'server stopped'
}

New-Item -ItemType Directory -Force "$Server\mods-removed" | Out-Null
Get-ChildItem "$Server\mods" -Filter 'cosmos-death-*.jar' | Where-Object Name -ne 'cosmos-death-1.0.6.jar' | Move-Item -Destination "$Server\mods-removed\" -Force
Copy-Item "$pack\mods\cosmos-death-1.0.6.jar" "$Server\mods\" -Force
Copy-Item $TrashJar "$Server\mods\" -Force
Copy-Item "$pack\config\lightmanscurrency-common.txt" "$Server\config\lightmanscurrency-common.txt" -Force

$qd = "$Server\config\ftbquests\quests"
$qs = Join-Path $Repo 'pack\files\both\config\ftbquests\quests'
foreach ($d in 'chapters', 'reward_tables', 'lang') {
    if (Test-Path "$qd\$d") { Remove-Item "$qd\$d" -Recurse -Force -Confirm:$false }
    Copy-Item "$qs\$d" "$qd\" -Recurse -Force
}
Copy-Item "$qs\chapter_groups.snbt", "$qs\data.snbt" "$qd\" -Force

$dp = "$Server\moonlight-global-datapacks\cosmos-tweaks\data"
if (Test-Path "$dp\puffish_skills") { Remove-Item "$dp\puffish_skills" -Recurse -Force -Confirm:$false }
Copy-Item "$pack\moonlight-global-datapacks\cosmos-tweaks\data\puffish_skills" "$dp\" -Recurse -Force

Get-ChildItem "$Server\mods" -Filter '*cosmos*' | Select-Object -ExpandProperty Name
Get-ChildItem "$Server\mods" -Filter 'trashslot*' | Select-Object -ExpandProperty Name
'files swapped. start the server now.'
