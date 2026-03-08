#!/bin/bash
# Agent 团队日报系统 - 定时任务配置脚本
# 用于设置每日 22:00 自动发送日报

WORKSPACE="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr"
CRON_LOG="$WORKSPACE/cron.log"
DAILY_REPORT_SCRIPT="$WORKSPACE/generate-daily-report.sh"

echo "=== Agent 团队日报系统 - 定时任务配置 ==="
echo ""

# 检查 crontab 是否可用
if ! command -v crontab &> /dev/null; then
    echo "❌ crontab 命令不可用，请安装 cron 服务"
    exit 1
fi

# 创建日报生成脚本（如果不存在）
if [ ! -f "$DAILY_REPORT_SCRIPT" ]; then
    echo "📝 创建日报生成脚本..."
    cat > "$DAILY_REPORT_SCRIPT" << 'EOF'
#!/bin/bash
# 日报生成脚本 - 由 cron 调用

WORKSPACE="/media/ck/PortableSSD/Jetson/openclaw-workspaces/ann-hr"
DATE=$(date +%Y-%m-%d)
LOG_FILE="$WORKSPACE/cron.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始生成日报..." >> "$LOG_FILE"

# TODO: 实现日报生成逻辑
# 1. 收集各 Agent 工作日志
# 2. 生成日报汇总
# 3. 通过飞书发送

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 日报生成完成" >> "$LOG_FILE"
EOF
    chmod +x "$DAILY_REPORT_SCRIPT"
    echo "✅ 日报生成脚本已创建"
fi

# 查看当前 crontab
echo ""
echo "📋 当前 crontab 配置："
crontab -l 2>/dev/null || echo "(无配置)"

# 添加定时任务
echo ""
echo "⏰ 添加定时任务：每日 22:00 执行日报生成"
echo ""

# 备份当前 crontab
crontab -l > "$WORKSPACE/crontab.backup" 2>/dev/null

# 添加新的定时任务
(crontab -l 2>/dev/null | grep -v "generate-daily-report.sh"; echo "0 22 * * * $DAILY_REPORT_SCRIPT >> $CRON_LOG 2>&1") | crontab -

echo "✅ 定时任务已添加"
echo ""

# 验证配置
echo "📋 更新后的 crontab 配置："
crontab -l

echo ""
echo "=== 配置完成 ==="
echo ""
echo "测试命令：$DAILY_REPORT_SCRIPT"
echo "日志文件：$CRON_LOG"
echo "查看日志：tail -f $CRON_LOG"
echo ""
echo "⚠️  注意：需要确保 OpenClaw 和飞书 Bot 已正确配置"
