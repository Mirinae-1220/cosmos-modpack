@echo off
setlocal
for /f "tokens=1,* delims==" %%a in ('findstr /b "rcon.password=" "%~dp0server.properties"') do set "RCON_PASSWORD=%%b"
python -I "%~dp0backup-tools\tools\rcon.py" %*
