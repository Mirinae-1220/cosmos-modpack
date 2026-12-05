@echo off
rem cosmos server launcher (NeoForge / Minecraft 1.21.1)
rem - Before every start, server-sync.ps1 updates mods/config from the cosmos-modpack GitHub repo.
rem   (If the internet is down or sync fails, the server starts with the files it already has.)
rem - Restarts the server automatically 10 seconds after it stops (crash, /stop, daily restart).
rem - To shut down for good: press Ctrl+C in this window, then answer Y.
rem - Uses .\jdk\bin\java.exe if present, otherwise "java" from PATH (must be Java 21).
rem This file is intentionally ASCII-only: non-ASCII text breaks cmd parsing after chcp.
cd /d "%~dp0"
set "JAVA=java"
if exist "%~dp0jdk\bin\java.exe" set "JAVA=%~dp0jdk\bin\java.exe"

:loop
if exist "%~dp0server-sync.ps1" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0server-sync.ps1"
set "NEO=21.1.268"
if exist "%~dp0.neoforge-version" set /p NEO=<"%~dp0.neoforge-version"
echo [%date% %time%] Starting server (NeoForge %NEO%)...
"%JAVA%" -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8 -Dneoforge.readTimeout=180 @user_jvm_args.txt @libraries/net/neoforged/neoforge/%NEO%/win_args.txt nogui
echo [%date% %time%] Server stopped (exit code %errorlevel%). Restarting in 10 seconds. Press Ctrl+C to quit.
timeout /t 10 /nobreak > nul
goto loop
