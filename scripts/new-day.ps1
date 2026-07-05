# 新建每日开发日志
# 用法: .\scripts\new-day.ps1
# 功能: 在 logs/daily/ 下生成当天日志模板，并在 devlog.md 添加当日入口

param()

$date = Get-Date -Format "yyyy-MM-dd"
$dailyDir = Join-Path $PSScriptRoot "..\logs\daily"
$dailyFile = Join-Path $dailyDir "$date.md"
$devlogFile = Join-Path $PSScriptRoot "..\logs\devlog.md"

# 创建每日日志文件（如果不存在）
if (-not (Test-Path $dailyFile)) {
    $content = @"
# 开发日志 - $date

## 今日完成
-

## 今日待办
-

## 遇到的问题
-

## 备注
-
"@
    Set-Content -Path $dailyFile -Value $content -Encoding UTF8
    Write-Host "✅ 已创建每日日志: $dailyFile"
} else {
    Write-Host "ℹ️ 今日日志已存在: $dailyFile"
}

# 在 devlog.md 追加当日入口（如果不存在）
$entryLine = "### $date"
$devlogContent = Get-Content $devlogFile -Raw
if ($devlogContent -notmatch [regex]::Escape($entryLine)) {
    $newEntry = @"

### $date
- [查看详情](daily/$date.md)
"@
    Add-Content -Path $devlogFile -Value $newEntry -Encoding UTF8
    Write-Host "✅ 已更新主日志: $devlogFile"
} else {
    Write-Host "ℹ️ 主日志已有当日入口"
}
