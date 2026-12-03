# Helper for shutdown.bat (ASCII only: Windows PowerShell 5.1 misreads BOM-less UTF-8).
# Sends Ctrl+C to the console process with the given PID for a graceful stop,
# and force kills it (taskkill /F /T) if it is still alive after WaitSec seconds.
# Exit code: 0 = stopped, 1 = failed to stop
param(
    [Parameter(Mandatory = $true)][int]$ProcessId,
    [int]$WaitSec = 30
)

$ErrorActionPreference = 'Stop'

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class ConsoleCtrl {
    [DllImport("kernel32.dll", SetLastError = true)] public static extern bool FreeConsole();
    [DllImport("kernel32.dll", SetLastError = true)] public static extern bool AttachConsole(uint pid);
    [DllImport("kernel32.dll")] public static extern bool SetConsoleCtrlHandler(IntPtr handler, bool add);
    [DllImport("kernel32.dll")] public static extern bool GenerateConsoleCtrlEvent(uint ctrlEvent, uint groupId);
}
'@

function Test-Alive([int]$id) { return [bool](Get-Process -Id $id -ErrorAction SilentlyContinue) }

if (-not (Test-Alive $ProcessId)) { exit 0 }

# 1) graceful: attach to the target console and send CTRL_C_EVENT (this script ignores Ctrl+C itself)
try {
    [void][ConsoleCtrl]::FreeConsole()
    if ([ConsoleCtrl]::AttachConsole([uint32]$ProcessId)) {
        [void][ConsoleCtrl]::SetConsoleCtrlHandler([IntPtr]::Zero, $true)
        [void][ConsoleCtrl]::GenerateConsoleCtrlEvent(0, 0)
        [void][ConsoleCtrl]::FreeConsole()
    }
} catch {
    Write-Host "[WARN] Could not send graceful stop signal: $($_.Exception.Message)"
}

$deadline = (Get-Date).AddSeconds($WaitSec)
while ((Test-Alive $ProcessId) -and ((Get-Date) -lt $deadline)) { Start-Sleep -Milliseconds 500 }

# 2) force kill
if (Test-Alive $ProcessId) {
    Write-Host "[WARN] Did not stop within $WaitSec sec. Force killing."
    & taskkill /F /T /PID $ProcessId | Out-Null
    Start-Sleep -Seconds 1
}

if (Test-Alive $ProcessId) { exit 1 } else { exit 0 }
