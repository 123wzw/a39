# 串口调试助手

跨平台串口调试助手桌面应用，使用 Electron (前端) 和 Python (后端) 开发。

## 功能特性

- 自动检测系统可用串口
- 支持自定义波特率
- 串口打开/关闭控制
- 数据发送功能
- 实时数据接收显示
- 发送/接收数据清空功能

## 技术栈

### 后端
- Python 3.x
- FastAPI - Web 框架
- pyserial - 串口通信库
- uvicorn - ASGI 服务器

### 前端
- Electron - 桌面应用框架
- HTML/CSS/JavaScript - 界面开发

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 安装 Node.js 依赖

```bash
npm install
```

## 运行应用

### 方法一：直接运行（推荐）

```bash
npm start
```

### 方法二：分别运行后端和前端

1. 启动 Python 后端：
```bash
python backend/main.py
```

2. 在另一个终端启动 Electron：
```bash
npm start
```

## API 接口说明

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/ports | GET | 获取所有可用串口列表 |
| /api/open | POST | 打开串口（参数：port, baudrate） |
| /api/close | POST | 关闭串口 |
| /api/write | POST | 发送数据（参数：data） |
| /api/read | GET | 读取串口缓冲区数据 |
| /api/status | GET | 获取当前串口状态 |

## 项目结构

```
a39/
├── backend/
│   └── main.py          # Python 后端代码
├── package.json         # Node.js 配置文件
├── requirements.txt     # Python 依赖列表
├── main.js              # Electron 主进程
├── index.html           # 应用界面
├── renderer.js          # 前端逻辑
└── README.md            # 说明文档
```

## 使用说明

1. 启动应用后，系统会自动检测可用串口
2. 从下拉菜单选择串口
3. 设置波特率（默认 9600）
4. 点击"打开串口"按钮连接
5. 在发送区域输入要发送的数据，点击"发送"
6. 接收到的数据会实时显示在接收区域
7. 使用清空按钮可以清空发送或接收区域的内容
8. 点击"关闭串口"断开连接

## 注意事项

- 确保已安装 Python 3.x 和 Node.js
- 打开串口前确保该串口未被其他程序占用
- 部分虚拟串口可能需要额外驱动支持
