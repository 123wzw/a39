from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
import serial
import serial.tools.list_ports
from typing import Optional, List
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
import threading
import queue
import time
import asyncio
from contextlib import asynccontextmanager

data_queue: queue.Queue = queue.Queue()
serial_connection: Optional[serial.Serial] = None
read_thread: Optional[threading.Thread] = None
read_thread_running: bool = False
active_connections: List[WebSocket] = []

class SerialOpenRequest(BaseModel):
    port: str
    baudrate: int = 9600

class SerialWriteRequest(BaseModel):
    data: str

async def broadcast_worker():
    """后台异步任务，负责广播串口数据"""
    while True:
        try:
            data = data_queue.get(timeout=0.1)
            for ws in active_connections:
                try:
                    await ws.send_text(data)
                except:
                    pass
        except queue.Empty:
            await asyncio.sleep(0.01)
        except Exception as e:
            print(f"广播错误: {e}")
            await asyncio.sleep(0.1)

def serial_read_thread():
    """后台线程持续读取串口数据"""
    global serial_connection, read_thread_running
    buffer = bytearray()
    
    while read_thread_running and serial_connection and serial_connection.is_open:
        try:
            if serial_connection.in_waiting > 0:
                data = serial_connection.read(serial_connection.in_waiting)
                buffer.extend(data)
                
                try:
                    decoded = bytes(buffer).decode('utf-8', errors='replace')
                    data_queue.put(decoded)
                    buffer.clear()
                except:
                    pass
            
            time.sleep(0.005)
        except Exception as e:
            print(f"读取错误: {e}")
            time.sleep(0.01)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    task = asyncio.create_task(broadcast_worker())
    yield
    task.cancel()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/ports")
async def get_ports():
    ports = serial.tools.list_ports.comports()
    port_list = []
    for port in ports:
        port_list.append({
            "device": port.device,
            "name": port.name,
            "description": port.description
        })
    return {"ports": port_list}

@app.post("/api/open")
async def open_serial(request: SerialOpenRequest):
    global serial_connection, read_thread, read_thread_running
    
    if serial_connection and serial_connection.is_open:
        raise HTTPException(status_code=400, detail="串口已打开")
    
    try:
        serial_connection = serial.Serial(
            port=request.port,
            baudrate=request.baudrate,
            timeout=0
        )
        
        read_thread_running = True
        read_thread = threading.Thread(target=serial_read_thread, daemon=True)
        read_thread.start()
        
        return {"success": True, "message": f"已打开串口 {request.port}，波特率 {request.baudrate}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/close")
async def close_serial():
    global serial_connection, read_thread_running
    
    if not serial_connection or not serial_connection.is_open:
        raise HTTPException(status_code=400, detail="串口未打开")
    
    try:
        read_thread_running = False
        if read_thread:
            read_thread.join(timeout=1.0)
        
        serial_connection.close()
        serial_connection = None
        
        while not data_queue.empty():
            data_queue.get()
        
        return {"success": True, "message": "串口已关闭"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/write")
async def write_serial(request: SerialWriteRequest):
    global serial_connection
    
    if not serial_connection or not serial_connection.is_open:
        raise HTTPException(status_code=400, detail="串口未打开")
    
    try:
        serial_connection.write(request.data.encode('utf-8'))
        return {"success": True, "message": "数据已发送"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/read")
async def read_serial():
    global serial_connection
    
    if not serial_connection or not serial_connection.is_open:
        raise HTTPException(status_code=400, detail="串口未打开")
    
    try:
        all_data = []
        while not data_queue.empty():
            all_data.append(data_queue.get())
        
        return {"data": ''.join(all_data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/serial")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            try:
                if serial_connection and serial_connection.is_open:
                    serial_connection.write(data.encode('utf-8'))
            except:
                pass
    except WebSocketDisconnect:
        active_connections.remove(websocket)
    except Exception as e:
        if websocket in active_connections:
            active_connections.remove(websocket)

@app.get("/api/status")
async def get_status():
    global serial_connection
    return {
        "is_open": serial_connection.is_open if serial_connection else False,
        "port": serial_connection.port if serial_connection else None,
        "baudrate": serial_connection.baudrate if serial_connection else None
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
