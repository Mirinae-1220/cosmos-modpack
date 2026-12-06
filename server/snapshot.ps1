param(
    [Parameter(Mandatory)] [string]$Server,
    [Parameter(Mandatory)] [string[]]$Dest,
    [int]$Keep = 3,
    [string]$Stage = $env:TEMP,
    [string]$Rcon,
    [int]$RetryDelay = 10
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSHOME 'Modules\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1')
if ($Keep -lt 1) { throw 'Keep must be at least 1' }
$Server = (Resolve-Path -LiteralPath $Server).Path
if (-not $Rcon) { $Rcon = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) '..\tools\rcon.py' }
$properties = @{}
Get-Content -LiteralPath (Join-Path $Server 'server.properties') -Encoding UTF8 | ForEach-Object {
    if ($_ -match '^([^#!][^=]*)=(.*)$') { $properties[$Matches[1]] = $Matches[2] }
}
$port = if ($properties['server-port']) { [int]$properties['server-port'] } else { 25565 }
$previousPassword = $env:RCON_PASSWORD
$previousPort = $env:RCON_PORT
$env:RCON_PASSWORD = $properties['rcon.password']
$env:RCON_PORT = if ($properties['rcon.port']) { $properties['rcon.port'] } else { '25598' }

function Invoke-SnapshotRcon([string]$Command) {
    $result = @(& python -I $Rcon $Command 2>&1)
    if ($LASTEXITCODE -ne 0) { throw "RCON failed: $Command" }
    return ($result -join "`n")
}

$lock = $null
$restoreSaving = $false
$chunkyPaused = $false
$name = 'cosmos-server-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.tar'
$tar = Join-Path $Stage (([Guid]::NewGuid().ToString('N')) + '.tar')
try {
    $lock = [IO.File]::Open((Join-Path $Server '.snapshot.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
    # leftovers of a run that was killed (a stage tar or a half-copied .partial is as big as the world)
    Get-ChildItem -LiteralPath $Stage -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^[0-9a-f]{32}\.tar$' -and $_.LastWriteTime -lt (Get-Date).AddHours(-2) } | Remove-Item -Force
    foreach ($d in $Dest) { Get-ChildItem -LiteralPath $d -Filter '*.partial' -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -lt (Get-Date).AddHours(-2) } | Remove-Item -Force }
    # .save-off-marker exists only between save-off and a confirmed save-on. If this process is killed in between (SSH drop),
    # server-watchdog.ps1 (SYSTEM, every 10 min) turns saving back on after 20 minutes and resumes Chunky when chunky=1.
    $marker = Join-Path $Server '.save-off-marker'
    $staleChunky = (Test-Path -LiteralPath $marker) -and ((Get-Content -LiteralPath $marker -Raw) -match 'chunky=1')
    $online = [bool](Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
    $savedOn = $false
    try {
        if ($online) {
            $restoreSaving = $true
            Set-Content -LiteralPath $marker -Value 'chunky=0' -Encoding ascii
            # Chunky keeps writing region files even with saving off, and tar fails on a file that changes while it reads.
            # Pause it while packing; "No tasks running" leaves nothing to resume unless an interrupted run had paused it.
            $response = Invoke-SnapshotRcon 'chunky pause'
            if ($response -match 'paused' -or $staleChunky) {
                $chunkyPaused = $true
                Set-Content -LiteralPath $marker -Value 'chunky=1' -Encoding ascii
            }
            $response = Invoke-SnapshotRcon 'save-off'
            if ($response -match 'already') {
                # Nothing on this server turns saving off on purpose. "Already off" means an earlier snapshot was killed
                # between save-off and save-on (an SSH disconnect ends the process without running finally).
                # Leaving it off would stop world saving until the next restart, so back up and turn it back on.
                'WARNING: automatic saving was already off (interrupted earlier backup); it is turned back on after this snapshot'
            } elseif ($response -notmatch 'disabled') { throw 'The server did not confirm save-off' }
            $response = Invoke-SnapshotRcon 'save-all flush'
            if ($response -notmatch 'Saved the game') { throw 'The server did not confirm save-all flush' }
            Start-Sleep -Seconds 3
        }
        # a chunk unloaded by a player can still be written while saving is off; retry instead of giving up the day's backup
        for ($attempt = 1; ; $attempt++) {
            $previousPreference = $ErrorActionPreference
            $ErrorActionPreference = 'Continue'
            $tarOutput = @(& tar -cf $tar -C $Server --exclude=./simplebackups --exclude=./backups-manual --exclude=./logs --exclude=./crash-reports --exclude=./.snapshot.lock --exclude=./.save-off-marker --exclude=./.watchdog-fails --exclude=./.watchdog-last-run --exclude=./console-hidden.log --exclude=session.lock . 2>&1)
            $tarCode = $LASTEXITCODE
            $ErrorActionPreference = $previousPreference
            if ($tarCode -eq 0) { break }
            if ($attempt -ge 3) { throw "tar failed ($tarCode) after $attempt attempts: $($tarOutput -join ' ')" }
            "WARNING: tar attempt $attempt failed ($($tarOutput -join ' ')); retrying"
            Start-Sleep -Seconds $RetryDelay
        }
    } finally {
        try {
            if ($restoreSaving) {
                $response = Invoke-SnapshotRcon 'save-on'
                if ($response -notmatch 'enabled|already') { throw 'The server did not confirm save-on' }
                $savedOn = $true
            }
        } finally {
            if ($chunkyPaused) { [void](Invoke-SnapshotRcon 'chunky continue') }
            if ($savedOn) { Remove-Item -LiteralPath $marker -Force -ErrorAction SilentlyContinue }
        }
    }
    $hash = (Get-FileHash -LiteralPath $tar -Algorithm SHA256).Hash
    foreach ($d in $Dest) {
        New-Item -ItemType Directory -Force -Path $d | Out-Null
        $target = Join-Path $d $name
        $partial = "$target.partial"
        Copy-Item -LiteralPath $tar -Destination $partial -Force
        if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash -ne $hash) { throw 'Backup destination hash mismatch' }
        Move-Item -LiteralPath $partial -Destination $target -Force
        Set-Content -LiteralPath "$target.sha256" -Value "$hash  $name" -Encoding ascii
        Get-ChildItem -LiteralPath $d -Filter 'cosmos-server-*.tar' -File | Sort-Object Name -Descending | Select-Object -Skip $Keep |
            ForEach-Object {
                Remove-Item -LiteralPath $_.FullName -Force
                Remove-Item -LiteralPath "$($_.FullName).sha256" -Force -ErrorAction SilentlyContinue
            }
        "copied to $d"
    }
    "$name $hash"
} finally {
    $env:RCON_PASSWORD = $previousPassword
    $env:RCON_PORT = $previousPort
    if ($lock) { $lock.Dispose() }
    if (Test-Path -LiteralPath $tar) { Remove-Item -LiteralPath $tar -Force }
}
