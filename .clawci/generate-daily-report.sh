#!/bin/bash
# Agent 团队日报生成脚本
# 由 cron 每日 22:00 自动调用

set -e

# 配置
WORKSPACE="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr"
CONFIG_FILE="$WORKSPACE/daily-report-config.yaml"
TEMPLATE_FILE="$WORKSPACE/daily-report-template.md"
LOG_FILE="$WORKSPACE/cron.log"
OUTPUT_DIR="$WORKSPACE/daily-reports"
DATE=$(date +%Y-%m-%d)
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Agent 工作区映射
declare -A AGENT_WORKSPACES=(
    ["ann"]="/media/ck/PortableSSD/Jetson/openclaw-workspaces/main"
    ["atlas"]="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-test"
    ["aria"]="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr"
    ["axel"]="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-code"
    ["aurora"]="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-research"
)

declare -A AGENT_NAMES=(
    ["ann"]="Ann"
    ["atlas"]="Atlas"
    ["aria"]="Aria"
    ["axel"]="Axel"
    ["aurora"]="Aurora"
)

declare -A AGENT_ROLES=(
    ["ann"]="主调度、用户交互"
    ["atlas"]="测试、实验"
    ["aria"]="HR、人事"
    ["axel"]="代码开发"
    ["aurora"]="研究分析"
)

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
    echo "$1"
}

# 创建输出目录
mkdir -p "$OUTPUT_DIR"

log "=== 开始生成日报 ($DATE) ==="

# 初始化统计
TOTAL_TASKS=0
TOTAL_COMPLETED=0
TOTAL_HOURS=0
TOTAL_MINUTES=0
TOTAL_FILES=0
ACTIVE_AGENTS=0

# 临时文件存储各 Agent 数据
TEMP_DIR=$(mktemp -d)
trap "rm -rf $TEMP_DIR" EXIT

# 收集各 Agent 工作日志
for agent_code in ann atlas aria axel aurora; do
    agent_name=${AGENT_NAMES[$agent_code]}
    agent_role=${AGENT_ROLES[$agent_code]}
    workspace=${AGENT_WORKSPACES[$agent_code]}
    log_file="$workspace/work-logs/${agent_code}-${DATE}.md"
    
    log "检查 Agent $agent_name: $log_file"
    
    if [ -f "$log_file" ]; then
        ACTIVE_AGENTS=$((ACTIVE_AGENTS + 1))
        
        # 解析日志文件 (简化版本，实际需更复杂的解析)
        task_count=$(grep -c "### 任务" "$log_file" 2>/dev/null || echo "0")
        completed_count=$(grep -c "✅ 完成" "$log_file" 2>/dev/null || echo "0")
        
        # 提取工时 (简化：假设格式为 "X 小时 Y 分钟")
        hours=$(grep "总工时" "$log_file" | grep -oP '\d+(?= 小时)' || echo "0")
        minutes=$(grep "总工时" "$log_file" | grep -oP '(?<=小时 )\d+(?= 分钟)' || echo "0")
        
        # 提取产出文件数
        files=$(grep "产出文件数" "$log_file" | grep -oP '\d+' || echo "0")
        
        # 累加统计
        TOTAL_TASKS=$((TOTAL_TASKS + task_count))
        TOTAL_COMPLETED=$((TOTAL_COMPLETED + completed_count))
        TOTAL_HOURS=$((TOTAL_HOURS + hours))
        TOTAL_MINUTES=$((TOTAL_MINUTES + minutes))
        TOTAL_FILES=$((TOTAL_FILES + files))
        
        # 保存 Agent 数据
        cat > "$TEMP_DIR/${agent_code}.data" << EOF
name=$agent_name
role=$agent_role
workspace=$workspace
tasks=$task_count
completed=$completed_count
hours=$hours
minutes=$minutes
files=$files
status=🟢 正常
EOF
        log "  ✓ $agent_name: $task_count 任务，$completed_count 完成，${hours}h${minutes}m"
    else
        # 无日志
        cat > "$TEMP_DIR/${agent_code}.data" << EOF
name=$agent_name
role=$agent_role
workspace=$workspace
tasks=-
completed=-
hours=-
minutes=-
files=-
status=⚪ 暂无日志
EOF
        log "  ✗ $agent_name: 暂无日志"
    fi
done

# 计算完成率
if [ $TOTAL_TASKS -gt 0 ]; then
    COMPLETION_RATE=$((TOTAL_COMPLETED * 100 / TOTAL_TASKS))
else
    COMPLETION_RATE=0
fi

# 处理分钟进位
if [ $TOTAL_MINUTES -ge 60 ]; then
    EXTRA_HOURS=$((TOTAL_MINUTES / 60))
    REMAINING_MINUTES=$((TOTAL_MINUTES % 60))
    TOTAL_HOURS=$((TOTAL_HOURS + EXTRA_HOURS))
    TOTAL_MINUTES=$REMAINING_MINUTES
fi

log "团队统计：$TOTAL_TASKS 任务，$TOTAL_COMPLETED 完成，${TOTAL_HOURS}h${TOTAL_MINUTES}m，$TOTAL_FILES 文件"

# 生成日报
OUTPUT_FILE="$OUTPUT_DIR/daily-report-${DATE}.md"
log "生成日报文件：$OUTPUT_FILE"

# 读取模板并替换占位符
cat > "$OUTPUT_FILE" << EOF
# 🤖 Agent 团队日报

**日期：** $DATE  
**生成时间：** $(date +%H:%M:%S)  
**报告周期：** $DATE 00:00 - 23:59

---

## 📈 团队总览

| 指标 | 数值 |
|------|------|
| 活跃 Agent 数 | $ACTIVE_AGENTS / 5 |
| 总任务数 | $TOTAL_TASKS |
| 完成任务数 | $TOTAL_COMPLETED |
| 完成率 | ${COMPLETION_RATE}% |
| 总工时 | $TOTAL_HOURS 小时 $TOTAL_MINUTES 分钟 |
| 总产出文件 | $TOTAL_FILES 个 |

---

## 👥 Agent 工作详情

EOF

# 添加各 Agent 详情
for agent_code in ann atlas aria axel aurora; do
    data_file="$TEMP_DIR/${agent_code}.data"
    if [ -f "$data_file" ]; then
        source "$data_file"
        
        cat >> "$OUTPUT_FILE" << EOF
### $name ($role)
**工作区：** \`$workspace\`

| 指标 | 数值 |
|------|------|
| 任务数 | $tasks |
| 完成数 | $completed |
| 工时 | ${hours}h ${minutes}m |
| 状态 | $status |

**主要工作：**
- 详见工作日志：\`work-logs/${agent_code}-${DATE}.md\`

**产出：**
- 详见工作日志

---

EOF
    fi
done

# 添加明日计划部分
cat >> "$OUTPUT_FILE" << EOF
## 📅 明日计划

各 Agent 根据各自任务规划明日工作，详见各工作区任务列表。

---

## ⚠️ 问题与风险

- 无

---

## 💡 备注

- 本报告由 Agent 团队日报系统自动生成
- 工作日志由各 Agent 自行记录

---

*本报告由 Agent 团队日报系统自动生成*  
*下次发送时间：明日 22:00*
EOF

log "日报生成完成：$OUTPUT_FILE"

# 发送飞书消息
log "发送飞书消息..."

# 读取日报内容
REPORT_CONTENT=$(cat "$OUTPUT_FILE")

# 使用 OpenClaw message 工具发送
# 注意：实际使用时需要正确的命令格式
openclaw message send \
  --target "ou_aeb4481eef6a2cc1bb3ad4297dc719dc" \
  --channel "feishu" \
  --message "$REPORT_CONTENT" 2>> "$LOG_FILE" || {
    log "⚠️  飞书发送失败，请检查配置"
}

log "=== 日报生成完成 ==="
log ""

# 输出结果
echo ""
echo "✅ 日报生成完成"
echo "📄 文件：$OUTPUT_FILE"
echo "📊 统计：$TOTAL_TASKS 任务，$TOTAL_COMPLETED 完成，${TOTAL_HOURS}h${TOTAL_MINUTES}m"
echo "👥 活跃 Agent: $ACTIVE_AGENTS / 5"
