const API_BASE = 'http://127.0.0.1:8000';
const WS_BASE = 'ws://127.0.0.1:8000/ws/serial';

let isConnected = false;
let websocket = null;

const sendHistory = [];
let historyIndex = -1;

const portSelect = document.getElementById('portSelect');
const baudrateInput = document.getElementById('baudrate');
const openBtn = document.getElementById('openBtn');
const closeBtn = document.getElementById('closeBtn');
const sendBtn = document.getElementById('sendBtn');
const sendData = document.getElementById('sendData');
const receiveData = document.getElementById('receiveData');
const statusDiv = document.getElementById('status');
const refreshPortsBtn = document.getElementById('refreshPorts');
const clearSendBtn = document.getElementById('clearSendBtn');
const clearReceiveBtn = document.getElementById('clearReceiveBtn');

async function loadPorts() {
    try {
        const response = await fetch(`${API_BASE}/api/ports`);
        const data = await response.json();
        
        portSelect.innerHTML = '<option value="">请选择串口</option>';
        data.ports.forEach(port => {
            const option = document.createElement('option');
            option.value = port.device;
            option.textContent = `${port.device} - ${port.description}`;
            portSelect.appendChild(option);
        });
    } catch (error) {
        console.error('加载串口失败:', error);
    }
}

function connectWebSocket() {
    websocket = new WebSocket(WS_BASE);
    
    websocket.onopen = () => {
        console.log('WebSocket已连接');
    };
    
    websocket.onmessage = (event) => {
        receiveData.value += event.data;
        receiveData.scrollTop = receiveData.scrollHeight;
    };
    
    websocket.onerror = (error) => {
        console.error('WebSocket错误:', error);
    };
    
    websocket.onclose = () => {
        console.log('WebSocket已断开');
    };
}

function disconnectWebSocket() {
    if (websocket) {
        websocket.close();
        websocket = null;
    }
}

async function openSerial() {
    const port = portSelect.value;
    const baudrate = parseInt(baudrateInput.value);
    
    if (!port) {
        alert('请选择串口');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/open`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ port, baudrate })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            isConnected = true;
            updateUI();
            connectWebSocket();
            statusDiv.textContent = `已连接: ${port} (波特率: ${baudrate})`;
            statusDiv.className = 'status connected';
        } else {
            alert(data.detail || '打开串口失败');
        }
    } catch (error) {
        console.error('打开串口失败:', error);
        alert('打开串口失败，请检查后端服务是否启动');
    }
}

async function closeSerial() {
    try {
        const response = await fetch(`${API_BASE}/api/close`, {
            method: 'POST'
        });
        
        if (response.ok) {
            isConnected = false;
            disconnectWebSocket();
            updateUI();
            statusDiv.textContent = '未连接';
            statusDiv.className = 'status disconnected';
        }
    } catch (error) {
        console.error('关闭串口失败:', error);
    }
}

async function sendSerialData() {
    const data = sendData.value;
    
    if (!data) {
        alert('请输入要发送的数据');
        return;
    }
    
    try {
        if (websocket && websocket.readyState === WebSocket.OPEN) {
            websocket.send(data);
        } else {
            await fetch(`${API_BASE}/api/write`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ data })
            });
        }
        
        if (sendHistory.length === 0 || sendHistory[sendHistory.length - 1] !== data) {
            sendHistory.push(data);
        }
        historyIndex = sendHistory.length;
        
    } catch (error) {
        console.error('发送数据失败:', error);
    }
}

function handleHistoryNavigation(event) {
    if (event.key === 'ArrowUp') {
        event.preventDefault();
        if (historyIndex > 0) {
            historyIndex--;
            sendData.value = sendHistory[historyIndex];
        }
    } else if (event.key === 'ArrowDown') {
        event.preventDefault();
        if (historyIndex < sendHistory.length - 1) {
            historyIndex++;
            sendData.value = sendHistory[historyIndex];
        } else if (historyIndex === sendHistory.length - 1) {
            historyIndex = sendHistory.length;
            sendData.value = '';
        }
    }
}

function updateUI() {
    openBtn.disabled = isConnected;
    closeBtn.disabled = !isConnected;
    sendBtn.disabled = !isConnected;
    portSelect.disabled = isConnected;
    baudrateInput.disabled = isConnected;
}

refreshPortsBtn.addEventListener('click', loadPorts);
openBtn.addEventListener('click', openSerial);
closeBtn.addEventListener('click', closeSerial);
sendBtn.addEventListener('click', sendSerialData);
clearSendBtn.addEventListener('click', () => { sendData.value = ''; });
clearReceiveBtn.addEventListener('click', () => { receiveData.value = ''; });

sendData.addEventListener('keydown', handleHistoryNavigation);
sendData.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendSerialData();
    }
});

setTimeout(loadPorts, 1000);
updateUI();
