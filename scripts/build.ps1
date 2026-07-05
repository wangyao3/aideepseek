# 打包脚本 - 将历史粘贴板打包为单个 exe
# 用法: .\scripts\build.ps1

$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

Write-Host "=== 开始打包历史粘贴板 ===" -ForegroundColor Cyan

# 清理旧的打包文件
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
    Write-Host "已清理 dist 目录"
}
if (Test-Path "*.spec") {
    Remove-Item -Force *.spec
}

# 使用 PyInstaller 打包
$PyInstaller = ".venv\Scripts\pyinstaller.exe"

$Args = @(
    "--onefile",
    "--windowed",
    "--name", "ClipboardHistory",
    "--add-data", "icon.png;.",
    "--hidden-import", "pystray",
    "--hidden-import", "keyboard",
    "--hidden-import", "PIL",
    "--hidden-import", "PIL._tkinter_finder",
    "--hidden-import", "pyperclip",
    "--hidden-import", "ttkbootstrap",
    "--hidden-import", "src.database",
    "--hidden-import", "src.image_store",
    "--hidden-import", "src.clipboard_listener",
    "--hidden-import", "src.config",
    "--hidden-import", "src.ui.main_window",
    "--hidden-import", "src.ui.card_frame",
    "--hidden-import", "src.ui.tray",
    "--hidden-import", "src.ui.settings_window",
    "--collect-all", "ttkbootstrap",
    "--noconfirm",
    "main.py"
)

Write-Host "正在打包，请耐心等待（约1-3分钟）..." -ForegroundColor Yellow
& $PyInstaller $Args

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "=== 打包成功! ===" -ForegroundColor Green
    Write-Host "输出文件: $ProjectDir\dist\ClipboardHistory.exe" -ForegroundColor Cyan
    Write-Host "文件大小: $((Get-Item "$ProjectDir\dist\ClipboardHistory.exe").Length / 1MB) MB"
} else {
    Write-Host "打包失败，错误码: $LASTEXITCODE" -ForegroundColor Red
}
