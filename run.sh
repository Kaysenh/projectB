#!/bin/bash
# A 股机构持仓统计分析工具 - 启动脚本

echo "================================"
echo "A 股机构持仓统计分析工具"
echo "================================"
echo ""

# 切换到项目目录
cd "$(dirname "$0")"

# 检查并创建虚拟环境
if [ ! -d "venv" ]; then
    echo "正在创建虚拟环境..."
    python3 -m venv venv
    echo "✅ 虚拟环境创建完成"
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo ""
echo "正在安装依赖包..."
pip install --quiet akshare pandas openpyxl numpy

# 运行主程序
echo ""
echo "开始执行..."
python main.py

# 保存退出状态
EXIT_CODE=$?

# 反激活虚拟环境
deactivate

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo "按任意键退出..."
    read -n 1
else
    echo ""
    echo "❌ 程序执行失败，请查看上方错误信息"
    exit $EXIT_CODE
fi
