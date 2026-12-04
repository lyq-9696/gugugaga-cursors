$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$cursorKey = "HKCU:\Control Panel\Cursors"
Set-ItemProperty -Path $cursorKey -Name "(default)" -Value ""
Set-ItemProperty -Path $cursorKey -Name "Scheme Source" -Value 0 -Type DWord
Set-ItemProperty -Path $cursorKey -Name "CursorBaseSize" -Value 32 -Type DWord

$roles = @(
    "Arrow", "Help", "AppStarting", "Wait", "Crosshair", "IBeam", "NWPen",
    "No", "SizeNS", "SizeWE", "SizeNWSE", "SizeNESW", "SizeAll",
    "UpArrow", "Hand", "Pin", "Person"
)
foreach ($role in $roles) {
    Set-ItemProperty -Path $cursorKey -Name $role -Value ""
}

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class CursorRestore {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@

[CursorRestore]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03) | Out-Null
Write-Host "已恢复 Windows 默认鼠标指针与默认大小（32px）！" -ForegroundColor Green
