param(
    [switch]$NoFrontend
)

$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectDir

Write-Host "=== 开始打包历史粘贴板 ===" -ForegroundColor Cyan

# 清理旧的打包文件
if (Test-Path "dist\ClipboardHistory") {
    Remove-Item -Recurse -Force "dist\ClipboardHistory"
}
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
}

# 1. 构建前端
if (-not $NoFrontend) {
    Write-Host ">>> 步骤1: 构建前端 (Vue.js + Naive UI)..." -ForegroundColor Yellow
    Set-Location "$ProjectDir\frontend"
    $env:Path = "C:\Program Files\nodejs;$env:Path"
    
    # 检查 node 是否可用
    $nodeVer = cmd.exe /c "node --version" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "错误: 未找到 Node.js，请先安装 Node.js" -ForegroundColor Red
        exit 1
    }
    Write-Host "  Node.js $nodeVer" -ForegroundColor Gray
    
    cmd.exe /c "npm install" 2>&1 | Out-Null
    cmd.exe /c "npx vite build" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "前端构建失败!" -ForegroundColor Red
        exit 1
    }
    Write-Host "  前端构建完成" -ForegroundColor Green
    Set-Location $ProjectDir
} else {
    Write-Host ">>> 步骤1: 跳过前端构建" -ForegroundColor Yellow
}

# 2. 打包 Python 后端
Write-Host ">>> 步骤2: 打包 Python 后端 (PyInstaller)..." -ForegroundColor Yellow

$PyInstaller = if (Test-Path ".venv\Scripts\pyinstaller.exe") {
    ".venv\Scripts\pyinstaller.exe"
} else {
    "pyinstaller"
}

$Args = @(
    "--onefile",
    "--windowed",
    "--name", "ClipboardHistory",
    "--add-data", "icon.png;.",
    "--add-data", "frontend\dist;frontend\dist",
    "--hidden-import", "pystray",
    "--hidden-import", "keyboard",
    "--hidden-import", "PIL",
    "--hidden-import", "PIL._tkinter_finder",
    "--hidden-import", "pyperclip",
    "--hidden-import", "uvicorn",
    "--hidden-import", "uvicorn.logging",
    "--hidden-import", "uvicorn.loops",
    "--hidden-import", "uvicorn.loops.auto",
    "--hidden-import", "uvicorn.protocols",
    "--hidden-import", "uvicorn.protocols.http",
    "--hidden-import", "uvicorn.protocols.http.auto",
    "--hidden-import", "uvicorn.protocols.websockets",
    "--hidden-import", "uvicorn.protocols.websockets.auto",
    "--hidden-import", "fastapi",
    "--hidden-import", "starlette",
    "--hidden-import", "starlette.staticfiles",
    "--hidden-import", "pydantic",
    "--hidden-import", "src.database",
    "--hidden-import", "src.image_store",
    "--hidden-import", "src.clipboard_listener",
    "--hidden-import", "src.config",
    "--hidden-import", "src.api_server",
    "--hidden-import", "src.ui.tray",
    "--collect-all", "uvicorn",
    "--collect-all", "fastapi",
    "--collect-all", "starlette",
    "--noconfirm",
    "main.py"
)

Write-Host "  正在打包，请耐心等待（约1-3分钟）..." -ForegroundColor Yellow
& $PyInstaller $Args

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "=== 打包成功! ===" -ForegroundColor Green
    $exePath = "$ProjectDir\dist\ClipboardHistory.exe"
    Write-Host "  输出文件: $exePath" -ForegroundColor Cyan
    Write-Host "  文件大小: $((Get-Item $exePath).Length / 1MB) MB"
} else {
    Write-Host "  打包失败，错误码: $LASTEXITCODE" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "提示: exe 需要管理员权限才能注册全局快捷键 Ctrl+Shift+V" -ForegroundColor Gray
