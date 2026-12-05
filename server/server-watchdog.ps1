# Run by the "cosmos-server" scheduled task at boot and every 10 minutes.
# Starts the server if it is not running. Create a file named NO_AUTOSTART in this folder to pause it (maintenance).
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Test-Path "$dir\NO_AUTOSTART") { exit 0 }
& "$dir\server-start.ps1"
