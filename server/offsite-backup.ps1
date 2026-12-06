$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSHOME 'Modules\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1')
$ProgressPreference = 'SilentlyContinue'
$directory = Split-Path -Parent $MyInvocation.MyCommand.Path
$config = Get-Content -LiteralPath (Join-Path $directory 'offsite-backup.local.json') -Encoding UTF8 -Raw | ConvertFrom-Json
$ssh = Join-Path $env:WINDIR 'System32\OpenSSH\ssh.exe'
$scp = Join-Path $env:WINDIR 'System32\OpenSSH\scp.exe'
$options = @('-F', $config.sshConfig, '-i', $config.identity, '-o', "UserKnownHostsFile=$($config.knownHosts)", '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15')
$statusPath = Join-Path $config.destination 'backup-status.json'
# archives kept on this PC; the main PC stage keeps its own 3. Two since the world grew with the 8000-block pregen.
$keep = if ($config.keep) { [int]$config.keep } else { 2 }
$lock = $null
try {
    $lock = [IO.File]::Open((Join-Path $config.destination '.offsite-backup.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
    $template = @'
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Import-Module (Join-Path $PSHOME 'Modules\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$repo = '__REPO__'
$server = '__SERVER__'
$stage = '__STAGE__'
$nas = '__NAS__'
$output = @(& (Join-Path $repo 'server\snapshot.ps1') -Server $server -Dest @($stage) -Stage $stage)
$archive = Get-ChildItem -LiteralPath $stage -Filter 'cosmos-server-*.tar' -File | Sort-Object Name -Descending | Select-Object -First 1
if (-not $archive) { throw 'Snapshot archive missing' }
$hash = (Get-FileHash -LiteralPath $archive.FullName -Algorithm SHA256).Hash
$nasStatus = 'unavailable'
if (Test-Path -LiteralPath $nas -ErrorAction SilentlyContinue) {
    try {
    $partial = Join-Path $nas ($archive.Name + '.partial')
    Copy-Item -LiteralPath $archive.FullName -Destination $partial -Force
    if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash -ne $hash) { throw 'NAS backup hash mismatch' }
    Move-Item -LiteralPath $partial -Destination (Join-Path $nas $archive.Name) -Force
    Copy-Item -LiteralPath ($archive.FullName + '.sha256') -Destination (Join-Path $nas ($archive.Name + '.sha256')) -Force
    Get-ChildItem -LiteralPath $nas -Filter 'cosmos-server-*.tar' -File | Sort-Object Name -Descending | Select-Object -Skip 3 | ForEach-Object {
        Remove-Item -LiteralPath $_.FullName -Force
        Remove-Item -LiteralPath ($_.FullName + '.sha256') -Force -ErrorAction SilentlyContinue
    }
    $nasStatus = 'copied'
    } catch {
        $nasStatus = 'failed'
    }
}
$warning = (@($output) | ForEach-Object { "$_" } | Where-Object { $_.StartsWith('WARNING') }) -join ' '
'BACKUP_RESULT=' + (@{ name=$archive.Name; sha256=$hash; bytes=$archive.Length; nas=$nasStatus; warning=$warning } | ConvertTo-Json -Compress)
'@
    foreach ($entry in @(@('__REPO__', $config.mainRepo), @('__SERVER__', $config.server), @('__STAGE__', $config.sourceStage), @('__NAS__', $config.nas))) {
        $template = $template.Replace($entry[0], $entry[1].Replace("'", "''"))
    }
    $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($template))
    # a half-copied archive from a killed run would never be cleaned by the *.tar retention below
    Get-ChildItem -LiteralPath $config.destination -Filter '*.partial' -File | Remove-Item -Force
    # Windows PowerShell 5.1 turns any stderr line of a native command into a terminating error under 'Stop'
    # (an ssh warning alone would fail the backup), so judge ssh and scp by their exit codes instead
    $ErrorActionPreference = 'Continue'
    # "serverKind": "linux" in the config = the server runs on the VPS, where server/vps/snapshot.sh makes the archive
    $linux = $config.serverKind -eq 'linux'
    if ($linux) {
        # -n: no stdin, otherwise Windows ssh can wait on an open stdin pipe after the remote script has finished
        $result = @(& $ssh @options -n $config.mainHost 'bash /srv/cosmos-ops/snapshot.sh' 2>&1)
    } else {
        $result = @(& $ssh @options $config.mainHost "powershell -NoProfile -EncodedCommand $encoded" 2>&1)
    }
    $sshCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($sshCode -ne 0) { throw ('Main PC snapshot failed; check main PC connectivity and snapshot.ps1: ' + (($result | Select-Object -Last 3) -join ' ')) }
    $marker = $result | ForEach-Object { $_.ToString() } | Where-Object { $_.StartsWith('BACKUP_RESULT=') } | Select-Object -Last 1
    if (-not $marker) { throw 'Snapshot result missing' }
    $backup = $marker.Substring('BACKUP_RESULT='.Length) | ConvertFrom-Json
    if ($backup.name -notmatch '^cosmos-server-\d{8}-\d{6}\.tar$' -or $backup.sha256 -notmatch '^[A-Fa-f0-9]{64}$') { throw 'Invalid snapshot result' }
    $target = Join-Path $config.destination $backup.name
    $partial = "$target.partial"
    $remoteStage = if ($linux) { '/srv/backup-stage' } else { $config.sourceStage.Replace('\', '/') }
    $remote = $config.mainHost + ':' + $remoteStage + '/' + $backup.name
    # make room as the world grows: drop the oldest archives first, but always keep the newest verified one
    $drive = (Get-Item -LiteralPath $config.destination).PSDrive
    while ($drive.Free -lt [int64]$backup.bytes * 1.1) {
        $old = @(Get-ChildItem -LiteralPath $config.destination -Filter 'cosmos-server-*.tar' -File | Sort-Object Name)
        if ($old.Count -le 1) { throw ('Not enough disk space for the new archive ({0:N1} GB free)' -f ($drive.Free / 1GB)) }
        Remove-Item -LiteralPath $old[0].FullName -Force
        Remove-Item -LiteralPath ($old[0].FullName + '.sha256') -Force -ErrorAction SilentlyContinue
        $drive = (Get-Item -LiteralPath $config.destination).PSDrive
    }
    $ErrorActionPreference = 'Continue'
    $scpOutput = @(& $scp @options $remote $partial 2>&1)
    $scpCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($scpCode -ne 0) { throw ('Archive transfer failed: ' + ($scpOutput -join ' ')) }
    if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash -ne $backup.sha256) { throw 'Archive transfer hash mismatch' }
    Move-Item -LiteralPath $partial -Destination $target -Force
    Set-Content -LiteralPath "$target.sha256" -Value "$($backup.sha256)  $($backup.name)" -Encoding ascii
    Get-ChildItem -LiteralPath $config.destination -Filter 'cosmos-server-*.tar' -File | Sort-Object Name -Descending | Select-Object -Skip $keep | ForEach-Object {
        Remove-Item -LiteralPath $_.FullName -Force
        Remove-Item -LiteralPath ($_.FullName + '.sha256') -Force -ErrorAction SilentlyContinue
    }
    $status = @{ completedAt=[DateTimeOffset]::Now.ToString('o'); success=$true; archive=$backup.name; sha256=$backup.sha256; bytes=$backup.bytes; nas=$backup.nas; warning=$backup.warning }
    $status | ConvertTo-Json | Set-Content -LiteralPath $statusPath -Encoding UTF8
    Write-Output ($status | ConvertTo-Json -Compress)
} catch {
    @{ failedAt=[DateTimeOffset]::Now.ToString('o'); success=$false; error=$_.Exception.Message } | ConvertTo-Json | Set-Content -LiteralPath $statusPath -Encoding UTF8
    throw
} finally {
    if ($lock) { $lock.Dispose() }
}
