@echo off
chcp 65001 >nul
echo ========================================
echo   Agnes Video GUI 打包脚本
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python！请确保 Python 已安装并添加到 PATH
    pause
    exit /b 1
)

REM 检查 PyInstaller
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 PyInstaller！请运行: pip install pyinstaller
    pause
    exit /b 1
)

REM 打包
echo [1/2] 开始打包...
pyinstaller ^
    --name "AgnesVideoGenerator" ^
    --windowed ^
    --onefile ^
    --clean ^
    --noconfirm ^
    main.py

if errorlevel 1 (
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [2/2] 打包完成！
echo.
echo ========================================
echo   输出文件: dist\AgnesVideoGenerator.exe
echo ========================================
echo.

REM 打开输出目录
explorer dist

pause
