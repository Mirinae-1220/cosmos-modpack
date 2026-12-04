# cosmos 서버 모드 동기화
# run-server.bat 이 서버를 켤 때마다 자동으로 실행합니다. 직접 실행해도 됩니다:
#   powershell -NoProfile -ExecutionPolicy Bypass -File server-sync.ps1
# - GitHub 의 manifest.json 과 서버 mods/config 를 맞춥니다 (서버에 필요한 파일만).
# - 팩에서 빠진 모드는 지웁니다. 직접 넣은 모드는 건드리지 않습니다.
# - 설정 파일은 팩 쪽에서 바뀌었을 때만 덮어씁니다 (서버에서 직접 고친 설정은 유지).
# - NeoForge 버전이 바뀌면 새 버전을 자동으로 설치합니다.
# - 인터넷이 안 되거나 실패하면 지금 상태 그대로 서버를 켭니다.
param(
    [string]$ServerDir = $PSScriptRoot,
    [string]$ManifestUrl = "https://raw.githubusercontent.com/Mirinae-1220/cosmos-modpack/main/manifest.json"
)
$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Say($msg) { Write-Host ("[cosmos-sync] " + $msg) }

function Get-Sha1($path) {
    $sha = [Security.Cryptography.SHA1]::Create()
    $fs = [IO.File]::OpenRead($path)
    try { return (($sha.ComputeHash($fs) | ForEach-Object { $_.ToString("x2") }) -join "") }
    finally { $fs.Dispose(); $sha.Dispose() }
}

function Save-Url($url, $dest, $sha1) {
    $dir = Split-Path $dest -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
    $part = "$dest.part"
    for ($i = 1; $i -le 3; $i++) {
        try {
            $wc = New-Object Net.WebClient
            $wc.Headers.Add("User-Agent", "cosmos-server-sync/1.0")
            $wc.DownloadFile($url, $part)
            $wc.Dispose()
            if ($sha1 -and (Get-Sha1 $part) -ne $sha1) { throw "해시 불일치" }
            if (Test-Path $dest) { Remove-Item $dest -Force }
            Move-Item $part $dest
            return
        } catch {
            if (Test-Path $part) { Remove-Item $part -Force }
            if ($i -eq 3) { throw }
            Start-Sleep -Seconds (2 * $i)
        }
    }
}

try {
    Set-Location $ServerDir
    $wc = New-Object Net.WebClient
    $wc.Headers.Add("User-Agent", "cosmos-server-sync/1.0")
    $url = $ManifestUrl
    if ($ManifestUrl -match '^https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)$') {
        $gh = @($Matches[1], $Matches[2], $Matches[3], $Matches[4])
        try {
            $api = New-Object Net.WebClient
            $api.Headers.Add("User-Agent", "cosmos-server-sync/1.0")
            $api.Headers.Add("Accept", "application/vnd.github.sha")
            $sha = $api.DownloadString("https://api.github.com/repos/$($gh[0])/$($gh[1])/commits/$($gh[2])").Trim()
            $api.Dispose()
            if ($sha -match '^[0-9a-f]{40}$') { $url = "https://raw.githubusercontent.com/$($gh[0])/$($gh[1])/$sha/$($gh[3])" }
        } catch { }
    }
    $text = [Text.Encoding]::UTF8.GetString($wc.DownloadData($url))
    $wc.Dispose()
    $m = $text.TrimStart([char]0xFEFF) | ConvertFrom-Json
} catch {
    Say ("팩 정보를 받지 못해 동기화를 건너뜁니다: " + $_.Exception.Message)
    exit 0
}

Say ("팩 " + $m.name + " " + $m.packVersion + " (NeoForge " + $m.neoforge + ")")
$failed = 0
try {
    # ---- NeoForge 버전
    $neoMarker = Join-Path $ServerDir ".neoforge-version"
    $neoNow = if (Test-Path $neoMarker) { (Get-Content $neoMarker -Raw).Trim() } else { "" }
    if (-not $neoNow) {
        $found = Get-ChildItem (Join-Path $ServerDir "libraries\net\neoforged\neoforge") -Directory -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -Last 1
        if ($found) { $neoNow = $found.Name; Set-Content $neoMarker $neoNow -Encoding ascii }
    }
    if ($m.neoforge -and $neoNow -ne $m.neoforge) {
        Say ("NeoForge " + $neoNow + " -> " + $m.neoforge + " 설치 중...")
        $v = $m.neoforge
        $inst = Join-Path $ServerDir "neoforge-installer.jar"
        Save-Url "https://maven.neoforged.net/releases/net/neoforged/neoforge/$v/neoforge-$v-installer.jar" $inst $null
        $java = Join-Path $ServerDir "jdk\bin\java.exe"
        if (-not (Test-Path $java)) { $java = "java" }
        & $java -jar $inst --install-server $ServerDir | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "NeoForge 설치 실패 (exit $LASTEXITCODE)" }
        Remove-Item $inst -Force
        Set-Content $neoMarker $v -Encoding ascii
        Say "NeoForge 설치 완료"
    }

    # ---- 파일 동기화
    $statePath = Join-Path $ServerDir "cosmos-server-state.json"
    $state = @{}
    if (Test-Path $statePath) {
        (Get-Content $statePath -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $state[$_.Name] = $_.Value }
    }
    $files = @($m.files | Where-Object { $_.side -ne "client" })
    $wanted = @{}
    $got = 0
    foreach ($f in $files) {
        if ($f.path -match '\.\.' -or [IO.Path]::IsPathRooted($f.path)) { throw ("잘못된 경로: " + $f.path) }
        $wanted[$f.path] = $true
        $target = Join-Path $ServerDir ($f.path -replace '/', '\')
        $exists = Test-Path $target
        $st = $state[$f.path]
        if ($f.kind -eq "config" -and $exists -and $st -and $st.sha1 -eq $f.sha1) { continue }
        if ($exists -and (Get-Sha1 $target) -eq $f.sha1) {
            $state[$f.path] = [pscustomobject]@{ sha1 = $f.sha1; kind = $f.kind }
            continue
        }
        try {
            Save-Url $f.url $target $f.sha1
            $state[$f.path] = [pscustomobject]@{ sha1 = $f.sha1; kind = $f.kind }
            $got++
            Say ("받음: " + $f.path)
        } catch {
            $failed++
            Say ("실패: " + $f.path + " (" + $_.Exception.Message + ")")
        }
    }
    foreach ($k in @($state.Keys)) {
        if ($wanted.ContainsKey($k)) { continue }
        if ($state[$k].kind -eq "mod") {
            $target = Join-Path $ServerDir ($k -replace '/', '\')
            if (Test-Path $target) { Remove-Item $target -Force; Say ("삭제: " + $k) }
        }
        $state.Remove($k)
    }
    ($state | ConvertTo-Json -Depth 4) | Set-Content $statePath -Encoding UTF8
    if ($failed -gt 0) { Say ("$failed 개 파일을 받지 못했습니다. 이전 파일로 서버를 켭니다.") }
    elseif ($got -eq 0) { Say ("모든 파일이 최신입니다. (" + $files.Count + "개)") }
    else { Say ("$got 개 파일을 업데이트했습니다.") }
} catch {
    Say ("동기화 중 오류: " + $_.Exception.Message + " - 지금 상태로 서버를 켭니다.")
}
exit 0
