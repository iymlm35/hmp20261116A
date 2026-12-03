@echo off
rem ============================================================================
rem erp-h startup (like Tomcat startup.bat)
rem   Runs app.jar in a new minimized console window.
rem
rem   Place this file in the same folder as app.jar
rem   (e.g. D:\services\9092_hmp-erph\)
rem   startup.bat    start
rem   shutdown.bat   stop (graceful Ctrl+C, then force kill on timeout)
rem
rem   NOTE: keep this file ASCII only (cmd mis-parses UTF-8 text in batch files).
rem   Edit the values below to change settings. JAVA_EXE can also be
rem   overridden by an environment variable.
rem ============================================================================
setlocal

rem --- settings ---------------------------------------------------------------
set "APP_NAME=hmp-erph-9092"
set "APP_PORT=9092"
if not defined JAVA_EXE set "JAVA_EXE=D:\services\Java\jdk-21.0.13.1+2\bin\java.exe"
rem ----------------------------------------------------------------------------

set "APP_HOME=%~dp0"
if "%APP_HOME:~-1%"=="\" set "APP_HOME=%APP_HOME:~0,-1%"
set "APP_JAR=%APP_HOME%\app.jar"
set "APP_LOG=%APP_HOME%\erp-h.log"

rem --- JVM options (can be overridden by an environment variable JAVA_OPTS) ----
rem   heap fixed at 1g (-Xms = -Xmx): adjust to server memory
rem   heap dump on OOM -> %APP_HOME%\dump, GC log -> %APP_HOME%\gc.log (5 x 20MB)
rem   NOTE: APP_HOME must not contain spaces for the -XX/-Xlog paths below.
if not defined JAVA_OPTS set "JAVA_OPTS=-Xms1g -Xmx1g -XX:+UseG1GC -XX:MaxGCPauseMillis=200 -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=%APP_HOME%\dump -Xlog:gc*:file=%APP_HOME%\gc.log:time,uptime:filecount=5,filesize=20m -Dfile.encoding=UTF-8 -Duser.timezone=Asia/Seoul"
if not exist "%APP_HOME%\dump" mkdir "%APP_HOME%\dump"

if not exist "%JAVA_EXE%" (
  echo [ERROR] java.exe not found: %JAVA_EXE%
  exit /b 1
)
if not exist "%APP_JAR%" (
  echo [ERROR] app.jar not found: %APP_JAR%
  exit /b 1
)

rem already running? (java process whose command line contains this app.jar path)
set "APP_PID="
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'java.exe' -and $_.CommandLine -like ('*' + $env:APP_JAR + '*') } | Select-Object -First 1).ProcessId"`) do set "APP_PID=%%P"
if defined APP_PID (
  echo [WARN] Already running. PID=%APP_PID%  ^(%APP_JAR%^)
  exit /b 0
)

echo Using APP_HOME : %APP_HOME%
echo Using JAVA_EXE : %JAVA_EXE%
echo Using APP_PORT : %APP_PORT%
echo Using JAVA_OPTS: %JAVA_OPTS%

cd /d "%APP_HOME%"
start "%APP_NAME%" /min "%JAVA_EXE%" %JAVA_OPTS% -jar "%APP_JAR%" --server.port=%APP_PORT% --logging.file.name="%APP_LOG%" --logging.logback.rollingpolicy.max-file-size=100MB --logging.logback.rollingpolicy.max-history=30 --logging.logback.rollingpolicy.total-size-cap=1GB

echo erp-h is starting. Log: %APP_LOG%
endlocal
exit /b 0
