@echo off
chcp 65001 >nul
echo ========================================
echo   知识采集定时任务设置
echo ========================================
echo.

REM 设置Python路径
set PYTHON_PATH=C:\Users\wangl\anaconda3\python.exe

REM 检查Python
if not exist "%PYTHON_PATH%" (
    set PYTHON_PATH=python
)

echo [1/3] 创建每小时采集任务...
schtasks /create /tn "KnowledgeCollector-Hourly" /tr "\"%PYTHON_PATH%\" \"%~dp0scheduler.py\" --once" /sc hourly /mo 1 /f 2>nul
echo      已创建: 每小时采集小红书

echo [2/3] 创建每日摘要任务...
schtasks /create /tn "KnowledgeCollector-Daily" /tr "\"%PYTHON_PATH%\" \"%~dp0scheduler.py\" --once" /sc daily /st 09:00 /f 2>nul
echo      已创建: 每天09:00生成摘要

echo [3/3] 创建立即运行任务...
schtasks /create /tn "KnowledgeCollector-Now" /tr "\"%PYTHON_PATH%\" \"%~dp0scheduler.py\" --once" /sc once /st 14:00 /f 2>nul
echo      已创建: 立即运行一次

echo.
echo ========================================
echo 设置完成！
echo ========================================
echo.
echo 任务列表:
schtasks /query /tn "KnowledgeCollector" 2>nul || echo   - KnowledgeCollector-Hourly
schtasks /query /tn "KnowledgeCollector-Daily" 2>nul || echo   - KnowledgeCollector-Daily

echo.
echo 运行以下命令立即采集:
echo   %PYTHON_PATH% scheduler.py --once

pause
