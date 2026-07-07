# 项目目录结构

```
aideepseek/
├── main.py                    # 程序入口
├── requirements.txt           # Python 依赖
├── AGENTS.md                  # 工作指引（AI 读取）
│
├── docs/                      # 项目文档
│   ├── requirements.md        # 需求文档
│   ├── tech-stack.md          # 技术方案
│   ├── design-spec.md         # UI 设计规范
│   ├── dev-steps.md           # 开发执行步骤
│   └── project-structure.md   # 项目结构说明（本文件）
│
├── src/                       # 源代码
│   ├── __init__.py
│   ├── database.py            # 数据访问层（SQLite CRUD）
│   ├── image_store.py         # 图片文件存储
│   ├── clipboard_listener.py  # 剪贴板监听
│   ├── config.py              # 配置管理
│   │
│   └── ui/                    # UI 层
│       ├── __init__.py
│       ├── main_window.py     # 主窗口
│       ├── card_frame.py      # 卡片组件
│       ├── settings_window.py # 设置窗口
│       ├── float_window.py    # 桌面悬停窗
│       └── tray.py            # 系统托盘
│
├── logs/                      # 开发日志
│   ├── devlog.md              # 主日志（汇总）
│   └── daily/                 # 每日详细日志
│       └── YYYY-MM-DD.md
│
├── scripts/                   # 辅助脚本
│   ├── new-day.ps1            # 新建每日日志
│   └── build.ps1              # 打包脚本
│
├── data/                      # 运行时数据（自动生成）
│   ├── clipboard.db           # SQLite 数据库
│   └── images/                # 保存的图片文件
│
└── dist/                      # 打包输出目录（自动生成）
    └── ClipboardHistory.exe
```
