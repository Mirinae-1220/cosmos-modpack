# Starts the server hidden (no window). run-server.bat keeps restarting it until server-stop is used.
# The server runs as SYSTEM (scheduled task cosmos-server). A non-admin shell cannot see that restart loop and would start a
# second one, so only an admin shell (or SYSTEM) may run this. Without admin: schtasks /run /tn cosmos-server, or wait 10 minutes.
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$me = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "관리자 권한 셸에서 실행해 주십시오. 그렇지 않으면 서버가 두 번 켜질 수 있습니다. 대신 10분 기다리면 예약 작업이 서버를 켭니다."
    exit 1
}
$port = (Get-Content "$dir\server.properties" | Where-Object { $_ -like 'server-port=*' }) -replace 'server-port=', ''
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "서버가 이미 켜져 있습니다."
    Start-Sleep -Seconds 3
    exit
}
$loop = Get-CimInstance Win32_Process -Filter "Name='cmd.exe'" | Where-Object { $_.CommandLine -like "*$dir\run-server.bat*" }
if ($loop) {
    Write-Host "서버가 켜지는 중입니다. 1~2분 기다려 주십시오."
    Start-Sleep -Seconds 3
    exit
}
$arg = '/c ""' + "$dir\run-server.bat" + '" >> "' + "$dir\console-hidden.log" + '" 2>&1"'
# Task Scheduler runs this script with below-normal CPU, low disk and low memory priority. Start-Process would pass all three on
# and the server would freeze whenever the PC is busy. A process created through WMI gets normal priorities.
$created = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd.exe $arg"; CurrentDirectory = $dir }
if ($created.ReturnValue -ne 0) { throw "run-server.bat could not be started (WMI code $($created.ReturnValue))" }
Write-Host "서버를 켰습니다. 접속할 수 있을 때까지 1~2분 걸립니다."
Start-Sleep -Seconds 3
