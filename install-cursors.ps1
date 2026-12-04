param(
    [int]$Size = -1,
    [switch]$Interactive
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$schemeName = "GugugagaCursors"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$installDir = Join-Path $env:LOCALAPPDATA "Microsoft\Windows\Cursors\GugugagaCursors"

New-Item -ItemType Directory -Force -Path $installDir | Out-Null

$curFiles = Get-ChildItem -Path $scriptRoot -Filter "*.cur"
if ($curFiles.Count -eq 0) {
    throw "未在当前目录找到 .cur 文件: $scriptRoot"
}
Copy-Item -Path (Join-Path $scriptRoot "*.cur") -Destination $installDir -Force

$cursorMap = [ordered]@{
    "Arrow"       = "normal_select.cur"
    "Help"        = "help_select.cur"
    "AppStarting" = "working_in_background.cur"
    "Wait"        = "busy.cur"
    "Crosshair"   = "precision_select.cur"
    "IBeam"       = "text_select.cur"
    "NWPen"       = "handwriting.cur"
    "No"          = "unavailable.cur"
    "SizeNS"      = "vertical_resize.cur"
    "SizeWE"      = "horizontal_resize.cur"
    "SizeNWSE"    = "diagonal_resize_nwse.cur"
    "SizeNESW"    = "diagonal_resize_nesw.cur"
    "SizeAll"     = "move.cur"
    "UpArrow"     = "alternate_select.cur"
    "Hand"        = "link_select.cur"
    "Pin"         = "location_select.cur"
    "Person"      = "person_select.cur"
}

if ($Interactive -and $Size -lt 0) {
    Write-Host ""
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host "  咕咕嘎嘎 AI 小孩鼠标光标套装 - 安装向导" -ForegroundColor Cyan
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "请选择光标基准大小（推荐选 2 或 3，后续也可在系统设置里随时调）："
    Write-Host "  [1] 小号（32px，Windows 默认大小）"
    Write-Host "  [2] 中号（48px，推荐，清晰不挡视线）"
    Write-Host "  [3] 大号（64px，2K/4K 屏推荐，人物最清楚）"
    Write-Host "  [4] 超大（96px，萌娃细节拉满）"
    Write-Host "  [0] 保持当前系统光标大小不变"
    Write-Host ""
    $choice = Read-Host "输入数字并回车（直接回车默认选 2 = 48px）"
    switch ($choice.Trim()) {
        "1" { $Size = 32 }
        "3" { $Size = 64 }
        "4" { $Size = 96 }
        "0" { $Size = 0 }
        default { $Size = 48 }
    }
}

$cursorKey = "HKCU:\Control Panel\Cursors"
Set-ItemProperty -Path $cursorKey -Name "(default)" -Value $schemeName
Set-ItemProperty -Path $cursorKey -Name "Scheme Source" -Value 1 -Type DWord

foreach ($entry in $cursorMap.GetEnumerator()) {
    $fullPath = Join-Path $installDir $entry.Value
    Set-ItemProperty -Path $cursorKey -Name $entry.Key -Value $fullPath
}

$schemeKey = Join-Path $cursorKey "Schemes"
New-Item -Path $schemeKey -Force | Out-Null
$schemeValue = ($cursorMap.Values | ForEach-Object { Join-Path $installDir $_ }) -join ","
Set-ItemProperty -Path $schemeKey -Name $schemeName -Value $schemeValue

if ($Size -gt 0) {
    Set-ItemProperty -Path $cursorKey -Name "CursorBaseSize" -Value $Size -Type DWord
}

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class CursorRefresh {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@

# SPI_SETCURSORS = 0x0057, SPIF_UPDATEINIFILE | SPIF_SENDCHANGE = 0x03
[CursorRefresh]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03) | Out-Null

Write-Host ""
Write-Host "安装完成！已应用光标方案：$schemeName" -ForegroundColor Green
Write-Host "安装目录：$installDir"
if ($Size -gt 0) {
    Write-Host "当前基准大小：${Size}px（如需微调，可按 Win+R 输入 ms-settings:easeofaccess-mousepointer）"
}
Write-Host "如需恢复默认：双击同目录下的「恢复默认光标.bat」即可。"
