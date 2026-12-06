# Run by the "cosmos-server" scheduled task (SYSTEM) at boot and every 10 minutes.
# 1. Starts the server if it is not running. A file named NO_AUTOSTART in this folder pauses everything here (maintenance).
# 2. If a backup was killed between save-off and save-on (marker older than 20 minutes, no backup running), turns saving back on
#    and resumes Chunky if the backup had paused it.
# 3. If the port is open but RCON has not answered 3 checks in a row (about 30 minutes), the server is hung
#    (max-tick-time=-1 disables Minecraft's own watchdog): kill java, run-server.bat starts it again 10 seconds later.
# 4. Chunky pregeneration runs only while nobody is online: paused when players are on, continued when everyone has left.
# Everything it does is logged to watchdog.log in this folder.
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
# heartbeat: proves the SYSTEM task really runs every 10 minutes (its result is not readable without admin rights)
Set-Content -Path (Join-Path $dir '.watchdog-last-run') -Value (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') -Encoding ascii
if (Test-Path "$dir\NO_AUTOSTART") { exit 0 }
$log = Join-Path $dir 'watchdog.log'
function Write-Log([string]$text) { Add-Content -Path $log -Value ((Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + ' ' + $text) -Encoding UTF8 }
# a script error would otherwise vanish with the SYSTEM task's output
trap { Write-Log ('watchdog error at line ' + $_.InvocationInfo.ScriptLineNumber + ': ' + $_.Exception.Message); exit 1 }
# an empty log means nothing has happened yet; create it so a missing file is never mistaken for that
if (-not (Test-Path $log)) { Write-Log 'watchdog log created' }

$props = @{}
Get-Content "$dir\server.properties" | Where-Object { $_ -match '^[^#].*=' } | ForEach-Object {
    $k, $v = $_ -split '=', 2
    $props[$k.Trim()] = $v.Trim()
}
$port = if ($props['server-port']) { [int]$props['server-port'] } else { 25565 }

function Invoke-Rcon([string[]]$commands) {
    # returns the responses, or $null if RCON did not answer within 60 seconds
    $client = New-Object Net.Sockets.TcpClient
    try {
        $connect = $client.BeginConnect('127.0.0.1', [int]$props['rcon.port'], $null, $null)
        if (-not $connect.AsyncWaitHandle.WaitOne(10000)) { return $null }
        $client.EndConnect($connect)
        $client.ReceiveTimeout = 60000
        $client.SendTimeout = 10000
        $stream = $client.GetStream()
        $id = 1
        $out = @()
        $pairs = New-Object System.Collections.ArrayList
        [void]$pairs.Add(@(3, $props['rcon.password']))
        foreach ($c in $commands) { [void]$pairs.Add(@(2, $c)) }
        foreach ($pair in $pairs) {
            $body = [Text.Encoding]::UTF8.GetBytes([string]$pair[1])
            $packet = New-Object byte[] (14 + $body.Length)
            [BitConverter]::GetBytes([int](10 + $body.Length)).CopyTo($packet, 0)
            [BitConverter]::GetBytes([int]$id).CopyTo($packet, 4)
            [BitConverter]::GetBytes([int]$pair[0]).CopyTo($packet, 8)
            $body.CopyTo($packet, 12)
            $stream.Write($packet, 0, $packet.Length)
            $head = New-Object byte[] 4
            $n = 0; while ($n -lt 4) { $r = $stream.Read($head, $n, 4 - $n); if ($r -le 0) { return $null }; $n += $r }
            $len = [BitConverter]::ToInt32($head, 0)
            if ($len -lt 10 -or $len -gt 4MB) { return $null }
            $rest = New-Object byte[] $len
            $n = 0; while ($n -lt $len) { $r = $stream.Read($rest, $n, $len - $n); if ($r -le 0) { return $null }; $n += $r }
            if ([BitConverter]::ToInt32($rest, 0) -eq -1) { return $null }
            if ($pair[0] -eq 2) { $out += [Text.Encoding]::UTF8.GetString($rest, 8, $len - 10) }
            $id++
        }
        return , $out
    } catch { return $null } finally { $client.Close() }
}

function Test-BackupRunning {
    # snapshot.ps1 holds .snapshot.lock open while it runs
    $lockPath = Join-Path $dir '.snapshot.lock'
    if (-not (Test-Path $lockPath)) { return $false }
    try { $f = [IO.File]::Open($lockPath, 'Open', 'ReadWrite', 'None'); $f.Dispose(); return $false } catch { return $true }
}

$listening = [bool](Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
if (-not $listening) {
    Remove-Item (Join-Path $dir '.watchdog-fails') -ErrorAction SilentlyContinue
    $loop = Get-CimInstance Win32_Process -Filter "Name='cmd.exe'" | Where-Object { $_.CommandLine -like "*$dir\run-server.bat*" }
    if (-not $loop) { Write-Log 'server was not running; starting it' }   # with the loop alive it is only booting or restarting
    & "$dir\server-start.ps1"
    exit 0
}

# 2) stale save-off left by an interrupted backup
$marker = Join-Path $dir '.save-off-marker'
if ((Test-Path $marker) -and (Get-Item $marker).LastWriteTime -lt (Get-Date).AddMinutes(-20) -and -not (Test-BackupRunning)) {
    $resumeChunky = (Get-Content $marker -Raw) -match 'chunky=1'
    $commands = @('save-on')
    if ($resumeChunky) { $commands += 'chunky continue' }
    $answer = Invoke-Rcon $commands
    if ($answer) {
        Remove-Item $marker -Force
        Write-Log ('recovered after an interrupted backup: ' + ($answer -join ' | '))
    } else {
        Write-Log 'interrupted backup found but RCON did not answer; will retry'
    }
}

# 3) hang detection
$failFile = Join-Path $dir '.watchdog-fails'
$reply = Invoke-Rcon @('list')
if ($reply) {
    Remove-Item $failFile -ErrorAction SilentlyContinue
    # 4) pregeneration only while nobody is online: pause Chunky when players are on, continue it when they have all left.
    #    Skipped while a backup runs or its marker exists, because snapshot.ps1 pauses and continues Chunky itself.
    $pausedFlag = Join-Path $dir '.chunky-paused-for-players'
    $online = if ([string]$reply[0] -match 'There are (\d+) of') { [int]$Matches[1] } else { -1 }
    if ($online -ge 0 -and -not (Test-BackupRunning) -and -not (Test-Path $marker)) {
        if ($online -gt 0) {
            $answer = Invoke-Rcon @('chunky pause')
            if ($answer -and $answer[0] -match 'paused') {
                Set-Content $pausedFlag 'paused' -Encoding ascii
                Write-Log "players online ($online); paused Chunky: $($answer[0])"
            }
        } elseif (Test-Path $pausedFlag) {
            $answer = Invoke-Rcon @('chunky continue')
            if ($answer) {
                Remove-Item $pausedFlag -ErrorAction SilentlyContinue
                Write-Log "nobody online; continued Chunky: $($answer -join ' | ')"
            }
        }
    }
    exit 0
}
$fails = 1
if (Test-Path $failFile) { $fails = [int](Get-Content $failFile -Raw) + 1 }
Set-Content $failFile $fails -Encoding ascii
Write-Log "port open but RCON did not answer (check $fails of 3)"
if ($fails -ge 3) {
    $java = Get-CimInstance Win32_Process -Filter "Name='java.exe'" | Where-Object { $_.ExecutablePath -eq "$dir\jdk\bin\java.exe" }
    foreach ($p in $java) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
    Remove-Item $failFile -ErrorAction SilentlyContinue
    Write-Log ('server looked hung for about 30 minutes; killed java pid ' + (($java | ForEach-Object { $_.ProcessId }) -join ',') + ', the restart loop starts it again')
}
