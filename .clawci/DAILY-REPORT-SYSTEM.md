# 🤖 Agent 团队日报系统

**版本：** 1.0  
**创建日期：** 2026-03-08  
**维护者：** Aria (HR Agent)

---

## 📋 系统概述

Agent 团队日报系统用于自动收集和汇总 5 个 Agent (Ann, Atlas, Aria, Axel, Aurora) 的每日工作数据，生成结构化日报并通过飞书发送给用户。

### 核心功能

- ✅ 工作日志记录模板
- ✅ 日报自动生成
- ✅ 定时任务调度 (每日 22:00)
- ✅ 飞书消息发送
- ✅ 工作量统计与分析

---

## 📁 文件结构

```
ann-hr/
├── daily-report-config.yaml          # 日报配置文件
├── daily-report-template.md          # 日报模板
├── agent-work-log-template.md        # 工作日志模板
├── DAILY-REPORT-SYSTEM.md            # 系统文档 (本文件)
├── cron-setup.sh                     # 定时任务配置脚本
├── generate-daily-report.sh          # 日报生成脚本 (待实现)
├── work-logs/                        # 工作日志目录
│   └── aria-2026-03-08.md           # 示例日志
└── daily-report-2026-03-08.md        # 测试日报
```

---

## 🚀 快速开始

### 1. 配置定时任务

```bash
cd /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr
./cron-setup.sh
```

### 2. 各 Agent 创建工作日志

每个 Agent 在各自工作区创建 `work-logs/` 目录：

```bash
# Ann
mkdir -p /media/ck/PortableSSD/Jetson/openclaw-workspaces/main/work-logs

# Atlas
mkdir -p /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-test/work-logs

# Aria
mkdir -p /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr/work-logs

# Axel
mkdir -p /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-code/work-logs

# Aurora
mkdir -p /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-research/work-logs
```

### 3. 每日记录工作

各 Agent 使用 `agent-work-log-template.md` 模板记录当日工作，文件命名格式：`{agent}-{YYYY-MM-DD}.md`

---

## 📊 工作日志格式

每个 Agent 每日创建一个日志文件，记录格式如下：

```markdown
# {Agent Name} 工作日志

**日期：** 2026-03-08  
**Agent：** {Agent Code}  
**工作区：** {Workspace Path}

---

## 📋 今日任务记录

### 任务 1
- **任务名称：** 
- **开始时间：** HH:MM
- **结束时间：** HH:MM
- **耗时：** X 小时 X 分钟
- **状态：** ✅ 完成 / 🔄 进行中 / ⏸️ 暂停 / ❌ 取消
- **描述：** 
- **产出文件/成果：** 
  - 
```

---

## ⏰ 定时任务配置

### Cron 表达式

```
0 22 * * *
```

- **含义：** 每天 22:00 执行
- **时区：** Asia/Shanghai (GMT+8)

### 手动测试

```bash
# 测试日报生成
/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr/generate-daily-report.sh

# 查看日志
tail -f /media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr/cron.log
```

---

## 📤 飞书发送配置

### 前提条件

1. 飞书 Bot 已创建并配置
2. Bot 具有消息发送权限
3. 接收人用户 ID 已配置 (`ou_aeb4481eef6a2cc1bb3ad4297dc719dc`)

### 发送命令

```bash
openclaw message send \
  --target "ou_aeb4481eef6a2cc1bb3ad4297dc719dc" \
  --channel "feishu" \
  --message "$(cat daily-report-2026-03-08.md)"
```

---

## 📈 统计指标

### 团队指标

- 活跃 Agent 数
- 总任务数
- 完成任务数
- 完成率
- 总工时
- 总产出文件数

### Agent 个人指标

- 任务数
- 完成数
- 工时
- 状态 (正常/忙碌/异常)

---

## 🔧 配置文件说明

### daily-report-config.yaml

```yaml
report:
  send_time: "22:00"        # 发送时间
  timezone: "Asia/Shanghai" # 时区
  channel: "feishu"         # 发送渠道
  recipient: "老师"          # 接收人称呼
  recipient_user_id: "..."  # 接收人用户 ID

agents:
  - name: "Ann"             # Agent 名称
    code: "ann"             # Agent 代码
    workspace: "..."        # 工作区路径
    role: "..."             # 职责描述
```

---

## 🛠️ 待实现功能

- [ ] `generate-daily-report.sh` 脚本实现
  - [ ] 收集各 Agent 工作日志
  - [ ] 解析日志数据
  - [ ] 生成日报汇总
  - [ ] 飞书消息发送
- [ ] 错误处理与重试机制
- [ ] 日志归档 (超过 30 天的日志自动归档)
- [ ] 周报/月报生成功能
- [ ] Web 界面查看历史日报

---

## 📝 更新日志

### v1.0 (2026-03-08)
- ✅ 创建日报系统配置文件
- ✅ 设计工作日志模板
- ✅ 设计日报模板
- ✅ 创建定时任务配置脚本
- ✅ 生成第一份测试日报
- ⏳ 待实现自动化脚本

---

## 📞 联系与维护

- **维护者：** Aria
- **工作区：** `/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr`
- **问题反馈：** 通过飞书联系 Ann 或直接在任务系统提 issue

---

*最后更新：2026-03-08 11:30*
