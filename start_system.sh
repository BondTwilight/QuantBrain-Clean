#!/bin/bash

echo ""
echo "========================================"
echo "   QuantBrain 自主进化量化系统"
echo "========================================"
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

echo "正在启动系统..."
echo ""

# 安装依赖（如果需要）
if [ ! -f "requirements.txt" ]; then
    echo "创建requirements.txt..."
    cat > requirements.txt << EOF
pandas>=1.5.0
numpy>=1.24.0
scikit-learn>=1.3.0
plotly>=5.15.0
EOF
fi

echo "检查依赖..."
pip3 install -r requirements.txt > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "警告: 依赖安装失败，尝试继续运行..."
fi

# 启动系统
echo ""
echo "启动 QuantBrain 自主进化量化系统..."
echo ""

python3 quantbrain_evolution_system.py

echo ""
echo "系统运行完成。"
echo ""