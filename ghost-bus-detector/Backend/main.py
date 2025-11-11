from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio, time, os
from .gtfs_fetcher import get_vehicle_positions
from .anomaly_detector import detect
from .websocket_manager import connect, broadcast
from .config import FETCH_INTERVAL

app = FastAPI(title='Ghost Bus Detector API')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

_cache = {'healthy': [], 'ghost': [], 'last_updated': 0}

@app.get('/api/buses')
async def api_buses():
    return _cache

@app.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket):
    await connect(websocket)

async def background_loop():
    while True:
        vehicles = await get_vehicle_positions()
        healthy, ghost = detect(vehicles)
        _cache['healthy'] = healthy
        _cache['ghost'] = ghost
        _cache['last_updated'] = int(time.time())
        try:
            await broadcast({'healthy': healthy, 'ghost': ghost, 'last_updated': _cache['last_updated']})
        except Exception:
            pass
        await asyncio.sleep(FETCH_INTERVAL)

@app.on_event('startup')
async def startup_event():
    asyncio.create_task(background_loop())

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('app.main:app', host='0.0.0.0', port=int(os.getenv('PORT', '8000')), reload=True)
