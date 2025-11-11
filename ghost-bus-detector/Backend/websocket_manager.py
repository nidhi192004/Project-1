import asyncio, json
from fastapi import WebSocket

_clients = set()

async def connect(websocket: WebSocket):
    await websocket.accept()
    _clients.add(websocket)
    try:
        while True:
            await asyncio.sleep(3600)
    except Exception:
        pass
    finally:
        _clients.discard(websocket)

async def broadcast(payload):
    data = json.dumps(payload)
    to_remove = []
    for ws in list(_clients):
        try:
            await ws.send_text(data)
        except Exception:
            to_remove.append(ws)
    for ws in to_remove:
        _clients.discard(ws)
        
