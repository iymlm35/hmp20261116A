@echo off
rem ============================================================================
rem erp-h shutdown (like Tomcat shutdown.bat)
rem   Finds the java.exe whose command line contains this folder's app.jar, then
rem   1) sends Ctrl+C (graceful: Spring shutdown hook, DB pool / log cleanup)
rem   2) force kills (taskkill /F /T) if it does not exit within WAIT_SEC
rem
rem   Place this file (and stop-app.ps1) in the same folder as app.jar.
rem   NOTE: keep this file ASCII only (cmd mis-parses UTF-8 text in batch files).
rem ============================================================================
setlocal

rem --- settings ---------------------------------------------------------------
set "WAIT_SEC=30"
rem ----------------------------------------------------------------------------

set "APP_HOME=%~dp0"
if "%APP_HOME:~-1%"=="\" set "APP_HOME=%APP_HOME:~0,-1%"
set "APP_JAR=%APP_HOME%\app.jar"

set "APP_PID="
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'java.exe' -and $_.CommandLine -like ('*' + $env:APP_JAR + '*') } | Select-Object -First 1).ProcessId"`) do set "APP_PID=%%P"

if not defined APP_PID (
  echo [INFO] erp-h is not running. ^(%APP_JAR%^)
  exit /b 0
)

echo Stopping erp-h... PID=%APP_PID%
powershell -NoProfile -ExecutionPolicy Bypass -File "%APP_HOME%\stop-app.ps1" -ProcessId %APP_PID% -WaitSec %WAIT_SEC%
set "RC=%ERRORLEVEL%"

if %RC% EQU 0 (
  echo erp-h stopped.
) else (
  echo [ERROR] Failed to stop erp-h. PID=%APP_PID%
)
endlocal & exit /b %RC%
