@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo [错误] 尚未初始化虚拟环境！请先双击运行 setup.bat 完成一键安装。
    pause
    exit /b 1
)
if not exist ".env" (
    echo [错误] 未找到 .env 配置文件！请先复制 .env.example 为 .env 并填入 DEEPSEEK_API_KEY。
    pause
    exit /b 1
)
"venv\Scripts\python.exe" -u run_voyager.py
pause
