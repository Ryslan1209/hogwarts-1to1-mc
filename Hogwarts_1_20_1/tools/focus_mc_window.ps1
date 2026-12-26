param([int]$TargetPid = 0)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinFocus {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
}
"@
$proc = if ($TargetPid -gt 0) { Get-Process -Id $TargetPid -ErrorAction SilentlyContinue } else { Get-Process java,javaw -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -match 'Minecraft' } | Select-Object -First 1 }
if ($proc -and $proc.MainWindowHandle -ne [IntPtr]::Zero) {
    [WinFocus]::ShowWindow($proc.MainWindowHandle, 9) | Out-Null
    [WinFocus]::SetForegroundWindow($proc.MainWindowHandle) | Out-Null
    Write-Output "Focused window: $($proc.MainWindowTitle) (PID $($proc.Id))"
} else {
    Write-Output "No Minecraft window found."
}
