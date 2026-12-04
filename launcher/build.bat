@echo off
rem Builds bin\cosmos.exe with the C# compiler that ships with Windows (.NET Framework 4.x).
cd /d "%~dp0"
set CSC=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe
if not exist bin mkdir bin
"%CSC%" /nologo /target:winexe /optimize+ /codepage:65001 /out:bin\cosmos.exe /win32icon:cosmos.ico ^
  /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll ^
  /r:System.Web.Extensions.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll ^
  /resource:fonts\Pretendard-Regular.ttf.gz,Pretendard-Regular.ttf.gz ^
  /resource:fonts\Pretendard-Bold.ttf.gz,Pretendard-Bold.ttf.gz ^
  Cosmos.cs Ui.cs
