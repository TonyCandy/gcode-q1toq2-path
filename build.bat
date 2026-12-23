@echo off
chcp 65001 >nul
echo ========================================
echo   北机子bath转南机子 - 打包程序
echo ========================================
echo.

echo [1/2] 安装 PyInstaller...
pip install pyinstaller -q

echo.
echo [2/2] 开始打包...
pyinstaller --onefile --windowed --name "北机子bath转南机子" --icon=app.ico --add-data "app.ico;." --clean gui_main.py

echo.
echo ========================================
echo 打包完成！
echo 输出位置: dist\北机子bath转南机子.exe
echo ========================================
pause
