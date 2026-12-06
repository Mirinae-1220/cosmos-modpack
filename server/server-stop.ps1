# Stops the server for good: ends the auto-restart loop, then sends "stop" over RCON so the world is saved,
# and waits (up to 5 minutes) until the server's java process has exited (the world is fully saved only then). Needs an admin shell: the loop runs as SYSTEM,
# and a non-admin shell cannot end it, so the server would come back 10 seconds later.
# To keep it off for maintenance, also create NO_AUTOSTART in this folder first (the scheduled task restarts it otherwise).
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$me = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "관리자 권한 셸에서 실행해 주십시오. 관리자 권한이 아니면 재시작 루프를 끝낼 수 없어 서버가 10초 뒤 다시 켜집니다."
    exit 1
}
$props = @{}
Get-Content "$dir\server.properties" | Where-Object { $_ -match '^[^#].*=' } | ForEach-Object {
    $k, $v = $_ -split '=', 2
    $props[$k.Trim()] = $v.Trim()
}

# 1) end the restart loop first, otherwise run-server.bat starts the server again 10 seconds later
Get-CimInstance Win32_Process -Filter "Name='cmd.exe'" | Where-Object { $_.CommandLine -like "*$dir\run-server.bat*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

# 2) RCON stop (saves the world)
function Send-Packet($stream, [int]$id, [int]$type, [string]$body) {
    $b = [Text.Encoding]::UTF8.GetBytes($body)
    $len = 10 + $b.Length
    $buf = New-Object byte[] ($len + 4)
    [BitConverter]::GetBytes([int]$len).CopyTo($buf, 0)
    [BitConverter]::GetBytes($id).CopyTo($buf, 4)
    [BitConverter]::GetBytes($type).CopyTo($buf, 8)
    $b.CopyTo($buf, 12)
    $stream.Write($buf, 0, $buf.Length)
    $stream.Flush()
}
function Read-Packet($stream) {
    $head = New-Object byte[] 4
    $n = 0; while ($n -lt 4) { $r = $stream.Read($head, $n, 4 - $n); if ($r -le 0) { throw 'RCON 연결이 끊겼습니다.' }; $n += $r }
    $len = [BitConverter]::ToInt32($head, 0)
    $rest = New-Object byte[] $len
    $n = 0; while ($n -lt $len) { $r = $stream.Read($rest, $n, $len - $n); if ($r -le 0) { throw 'RCON 연결이 끊겼습니다.' }; $n += $r }
    return [BitConverter]::ToInt32($rest, 0)
}
try {
    $client = New-Object Net.Sockets.TcpClient('127.0.0.1', [int]$props['rcon.port'])
    $client.ReceiveTimeout = 15000   # a hung server must not block this script forever
    $client.SendTimeout = 15000
    $s = $client.GetStream()
    Send-Packet $s 1 3 $props['rcon.password']
    if ((Read-Packet $s) -eq -1) { throw "RCON 비밀번호가 맞지 않습니다." }
    Send-Packet $s 2 2 'say 서버를 종료합니다.'
    [void](Read-Packet $s)
    Send-Packet $s 3 2 'stop'
    $client.Close()
    Write-Host "서버를 끄는 중입니다. 저장이 끝나면 완전히 꺼집니다."
} catch {
    Write-Host "서버에 연결하지 못했습니다. 이미 꺼져 있을 수 있습니다. ($($_.Exception.Message))"
}
# wait until java has exited, so files are not swapped under a running server. The port closes a few seconds
# before the last chunks and quest files are written, so the port alone is not enough.
function Test-ServerRunning {
    $java = Get-CimInstance Win32_Process -Filter "Name='java.exe'" | Where-Object { $_.ExecutablePath -eq "$dir\jdk\bin\java.exe" }
    return [bool]$java -or [bool](Get-NetTCPConnection -LocalPort ([int]$props['server-port']) -State Listen -ErrorAction SilentlyContinue)
}
$deadline = (Get-Date).AddMinutes(5)
while ((Get-Date) -lt $deadline -and (Test-ServerRunning)) { Start-Sleep -Seconds 5 }
if (Test-ServerRunning) {
    Write-Host "5분이 지나도 서버가 꺼지지 않았습니다. 파일을 바꾸지 말고 로그를 확인하십시오."
    exit 2
}
Write-Host "서버가 꺼졌습니다."
