# Clears the server for maintenance when everyone online is AFK.
# Samples every online player's position and view direction over RCON once a minute. If ALL players stay still
# for -IdleMinutes (default 15), it warns them in chat, waits one more minute, and kicks them if nobody moved.
# Exit codes: 0 = nobody online (already or after kicking), 1 = someone is active (do maintenance later), 2 = RCON failed.
# -DryRun only reports, never warns or kicks.
param([int]$IdleMinutes = 15, [switch]$DryRun)
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:RCON_PASSWORD = ((Select-String '^rcon.password=' "$dir\server.properties").Line -split '=', 2)[1]
$rcon = "$dir\backup-tools\tools\rcon.py"
function Rcon([string]$cmd) { ((python $rcon $cmd 2>&1) -join ' ') -replace "^.*? -> ", '' }

function Get-Players {
    $r = Rcon 'list'
    if ($r -notmatch 'There are (\d+) of a max of \d+ players online:(.*)$') { return $null }
    return , @($Matches[2].Split(',') | ForEach-Object { $_.Trim() } | Where-Object { $_ })  # comma keeps a 0- or 1-item list a list
}
function Get-Pose([string]$name) {
    # "<name> has the following entity data: [x d, y d, z d]" and "[yaw f, pitch f]"
    $nums = foreach ($path in 'Pos', 'Rotation') {
        $r = Rcon "data get entity $name $path"
        $r = $r.Substring([Math]::Max(0, $r.LastIndexOf('[')))
        [regex]::Matches($r, '-?\d+(?:\.\d+)?(?:E-?\d+)?(?=[df])') | ForEach-Object { [double]$_.Value }
    }
    if (@($nums).Count -ne 5) { return $null }
    return @($nums)
}
function Test-Moved($a, $b) {
    # half a block of position (boats bob on water) or 2 degrees of view direction counts as movement
    for ($i = 0; $i -lt 3; $i++) { if ([Math]::Abs($a[$i] - $b[$i]) -gt 0.5) { return $true } }
    for ($i = 3; $i -lt 5; $i++) { if ([Math]::Abs($a[$i] - $b[$i]) -gt 2) { return $true } }
    return $false
}

$first = @{}   # name -> pose when first seen
$since = @{}   # name -> time first seen still
$players = Get-Players
if ($null -eq $players) { Write-Output 'RCON did not answer'; exit 2 }
if ($players.Count -eq 0) { Write-Output 'nobody online'; exit 0 }

function Sample {
    $ps = Get-Players
    if ($null -eq $ps) { return 'rcon' }
    foreach ($p in $ps) {
        $pose = Get-Pose $p
        if ($null -eq $pose) { return "no data for $p" }
        if (-not $first.ContainsKey($p)) { $first[$p] = $pose; $since[$p] = Get-Date; continue }
        if (Test-Moved $first[$p] $pose) { return "$p is active" }
    }
    foreach ($k in @($first.Keys)) { if ($ps -notcontains $k) { $first.Remove($k); $since.Remove($k) } }
    return , $ps   # a list of names; a plain string means a reason to stop
}

while ($true) {
    $ps = Sample
    if ($ps -is [string]) { Write-Output $ps; exit $(if ($ps -eq 'rcon') { 2 } else { 1 }) }
    if ($ps.Count -eq 0) { Write-Output 'everyone left'; exit 0 }
    $idle = @($ps | ForEach-Object { ((Get-Date) - $since[$_]).TotalMinutes } | Measure-Object -Minimum).Minimum
    if ($idle -ge $IdleMinutes) { break }
    Start-Sleep -Seconds 60
}

Write-Output ("AFK for {0}+ min: {1}" -f $IdleMinutes, ($ps -join ', '))
if ($DryRun) { exit 0 }
# say, not tellraw: Windows PowerShell 5.1 strips the double quotes of JSON passed to python, which breaks tellraw
[void](Rcon 'say 1분 뒤 점검을 위해 서버를 재시작합니다. 자리에 있다면 조금 움직여 주세요.')
Start-Sleep -Seconds 60
$ps = Sample
if ($ps -is [string]) { Write-Output "after warning: $ps"; exit $(if ($ps -eq 'rcon') { 2 } else { 1 }) }
foreach ($p in $ps) { Write-Output ("kick {0}: {1}" -f $p, (Rcon "kick $p 서버 점검 재시작입니다. 3분쯤 뒤에 다시 접속해 주세요.")) }
Start-Sleep -Seconds 3
$left = Get-Players
if ($null -ne $left -and $left.Count -eq 0) { exit 0 }
Write-Output ('still online: ' + ($left -join ', '))
exit 1
