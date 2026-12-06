@echo off
rem Modded server launcher (NeoForge 21.1.268 / Minecraft 1.21.1)
rem - Restarts the server automatically 10 seconds after it stops (crash, /stop, daily restart).
rem - To shut down for good: press Ctrl+C in this window, then answer Y.
rem - Uses .\jdk\bin\java.exe if present, otherwise "java" from PATH (must be Java 21).
rem This file is intentionally ASCII-only: non-ASCII text breaks cmd parsing after chcp.
cd /d "%~dp0"
set "JAVA=java"
if exist "%~dp0jdk\bin\java.exe" set "JAVA=%~dp0jdk\bin\java.exe"

:loop
echo [%date% %time%] Starting server...
"%JAVA%" -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8 @user_jvm_args.txt @libraries/net/neoforged/neoforge/21.1.268/win_args.txt nogui
echo [%date% %time%] Server stopped (exit code %errorlevel%). Restarting in 10 seconds. Press Ctrl+C to quit.
timeout /t 10 /nobreak > nul
goto loop
