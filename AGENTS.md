# AGENTS.md — 项目工作指引

## 项目概述
- 项目名称：Windows 历史粘贴板 (Clipboard History Manager)
- 项目路径：`H:\worksoft\vibecoding\ai\aideepseek`
- 用户：不懂代码的小白，需要耐心引导确认

## 文档索引
| 文档 | 路径 | 内容 |
|------|------|------|
| 需求文档 | `docs/requirements.md` | 功能需求、UI需求、技术约束 |
| 技术方案 | `docs/tech-stack.md` | 技术选型、依赖、架构分层 |
| 设计规范 | `docs/design-spec.md` | 配色、布局、卡片设计、交互规范 |
| 开发步骤 | `docs/dev-steps.md` | 分阶段开发计划、验收标准 |
| 项目结构 | `docs/project-structure.md` | 目录结构说明 |

## 工作规范

### 1. 开发节奏
- **阶段式推进**：严格按照 `docs/dev-steps.md` 的阶段顺序执行
- **每步确认**：每个 Step 完成后，先验证功能正常，再向用户报告进展，得到确认后才进入下一步
- **不做超前开发**：当前 Step 未完成前，不写下一步的代码

### 2. 日志记录
- **每日开始**：运行 `.\scripts\new-day.ps1` 创建当日日志
- **每日结束**：更新 `logs/devlog.md` 和 `logs/daily/YYYY-MM-DD.md`，记录：
  - 今日完成事项
  - 遇到的问题
  - 明日的待办事项

### 3. 代码规范
- 代码注释使用中文，简洁明了
- 函数和变量命名使用英文，snake_case
- 每个模块文件不超过 300 行
- 关键路径添加异常处理

### 4. 与用户沟通规范
- 用中文沟通，避免术语
- 每步开发前先解释"要做什么"
- 完成后展示结果，询问确认
- 出现错误时先说明原因，再修复

### 5. 日常命令
```powershell
# 启动开发
cd H:\worksoft\vibecoding\ai\aideepseek
.\scripts\new-day.ps1          # 新建每日日志

# 运行程序
python main.py

# 打包
.\scripts\build.ps1
```

### 6. 重要提醒
- ❗不要在未确认的情况下删除或重写已完成的代码
- ❗每次修改前确保已读取相关文件的当前内容
- ❗不要修改用户未要求的配置（如 Git 配置、注册表等）
