@echo off
chcp 65001 > nul
echo.
echo ========================================
echo    QuantBrain 自主进化量化系统
echo ========================================
echo.

REM 检查Python环境
python --version > nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo 正在启动系统...
echo.

REM 安装依赖（如果需要）
if not exist "requirements.txt" (
    echo 创建requirements.txt...
    echo pandas>=1.5.0 > requirements.txt
    echo numpy>=1.24.0 >> requirements.txt
    echo scikit-learn>=1.3.0 >> requirements.txt
    echo plotly>=5.15.0 >> requirements.txt
)

echo 检查依赖...
pip install -r requirements.txt > nul 2>&1
if errorlevel 1 (
    echo 警告: 依赖安装失败，尝试继续运行...
)

REM 启动系统
echo.
echo 启动 QuantBrain 自主进化量化系统...
echo.

python quantbrain_evolution_system.py

echo.
echo 系统运行完成。
echo.
pause