@echo off
setlocal
cd /d "%~dp0"
if exist "runtime\python.exe" (
  "runtime\python.exe" -B -m launcher.main %*
) else (
  py -3 -B -m launcher.main %* 2>nul
  if errorlevel 1 python -B -m launcher.main %*
)
set "EXITCODE=%ERRORLEVEL%"
if not "%EXITCODE%"=="0" pause
exit /b %EXITCODE%
