param(
    [Parameter(Mandatory)] [string]$Server,
    [Parameter(Mandatory)] [string[]]$Dest,
    [int]$Keep = 3,
    [string]$Stage = $env:TEMP,
    [string]$Rcon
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
$name = 'cosmos-server-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.tar'
$tar = Join-Path $Stage (([Guid]::NewGuid().ToString('N')) + '.tar')
try {
    $lock = [IO.File]::Open((Join-Path $Server '.snapshot.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
    $online = [bool](Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
    try {
        if ($online) {
            $restoreSaving = $true
            $response = Invoke-SnapshotRcon 'save-off'
            if ($response -match 'already') {
                # Nothing on this server turns saving off on purpose. "Already off" means an earlier snapshot was killed
                # between save-off and save-on (an SSH disconnect ends the process without running finally).
                # Leaving it off would stop world saving until the next restart, so back up and turn it back on.
                'WARNING: automatic saving was already off (interrupted earlier backup); it is turned back on after this snapshot'
            } elseif ($response -notmatch 'disabled') { throw 'The server did not confirm save-off' }
            $response = Invoke-SnapshotRcon 'save-all flush'
            if ($response -notmatch 'Saved the game') { throw 'The server did not confirm save-all flush' }
        }
        & tar -cf $tar -C $Server --exclude=./simplebackups --exclude=./backups-manual --exclude=./logs --exclude=./crash-reports --exclude=./.snapshot.lock --exclude=session.lock .
        if ($LASTEXITCODE -ne 0) { throw "tar failed ($LASTEXITCODE)" }
    } finally {
        if ($restoreSaving) {
            $response = Invoke-SnapshotRcon 'save-on'
            if ($response -notmatch 'enabled|already') { throw 'The server did not confirm save-on' }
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
