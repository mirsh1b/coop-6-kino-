@echo off
setlocal
cd /d "%~dp0"
if not exist "runtime\python.exe" (
  echo Missing bundled runtime. Extract the complete Patrol52 folder before starting.
  pause
  exit /b 1
)
"runtime\python.exe" -B -m server.main %*
set "EXITCODE=%ERRORLEVEL%"
if not "%EXITCODE%"=="0" pause
exit /b %EXITCODE%
