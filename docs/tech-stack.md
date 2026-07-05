# 技术方案文档

## 1. 开发环境
| 项目 | 规格 |
|------|------|
| 操作系统 | Windows 10/11 |
| 语言 | Python 3.10+ |
| 包管理 | pip + venv 虚拟环境 |
| 版本控制 | Git |

## 2. 技术选型

### 2.1 GUI 框架: Tkinter + ttkbootstrap
- **Tkinter**: Python 标准库，无需额外安装，打包体积小
- **ttkbootstrap**: 基于 Tkinter 的主题美化库，支持现代化扁平主题
- 主题选择：`litera` 或自定义淡蓝色主题

### 2.2 数据库: SQLite3
- Python 内置 `sqlite3` 模块
- 数据表设计：
  - `clipboard_items` 表
    - `id` INTEGER PRIMARY KEY AUTOINCREMENT
    - `content_type` TEXT ('text' | 'image')
    - `content_text` TEXT (文字内容，可为空)
    - `image_path` TEXT (图片文件路径，可为空)
    - `is_pinned` INTEGER DEFAULT 0 (置顶标记)
    - `created_at` DATETIME (创建时间)
    - `updated_at` DATETIME (更新时间)

### 2.3 剪贴板操作
| 库 | 用途 |
|----|------|
| `pyperclip` | 监听文本剪贴板变化 |
| `Pillow (PIL)` | 处理图片抓取与缩略图 |
| `windll.user32` | Windows API 监听剪贴板更新通知（可选） |

### 2.4 系统集成
| 功能 | 方案 |
|------|------|
| 系统托盘 | `pystray` + `PIL` 生成托盘图标 |
| 全局快捷键 | `keyboard` 库注册 Ctrl+Shift+V |
| 开机自启 | Windows 注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` |

### 2.5 打包: PyInstaller
- 命令：`pyinstaller --onefile --windowed --icon=icon.ico main.py`
- 输出：单个 `ClipboardHistory.exe`

## 3. 项目依赖
```
ttkbootstrap>=1.10.0
pyperclip>=1.8.2
Pillow>=10.0.0
pystray>=0.19.0
keyboard>=0.13.5
```

## 4. 架构分层
```
┌─────────────────────────────────────┐
│            UI 层 (Tkinter)           │
│  主窗口 / 卡片列表 / 搜索 / 设置      │
├─────────────────────────────────────┤
│          业务逻辑层 (Service)         │
│  剪贴板监听 / 数据管理 / 定时清理     │
├─────────────────────────────────────┤
│          数据访问层 (Repository)      │
│  SQLite CRUD / 图片文件 IO           │
└─────────────────────────────────────┘
```
