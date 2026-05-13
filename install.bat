@echo off
echo 正在安装 Python 依赖...
pip install -r requirements.txt

echo.
echo 正在安装 Node.js 依赖...
npm install

echo.
echo 安装完成！运行 npm start 启动应用
pause
