import os, time, aiohttp, asyncio
from . import simulator
from .config import GTFS_RT_URL, USE_SIMULATOR

try:
    from google.transit import gtfs_realtime_pb2 as gtfs_realtime_pb2
    HAS_GTFS_BINDINGS = True
except Exception:
    HAS_GTFS_BINDINGS = False

async def get_vehicle_positions():
    if USE_SIMULATOR or not GTFS_RT_URL:
        return simulator.step()

    if not HAS_GTFS_BINDINGS:
        return simulator.step()

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(GTFS_RT_URL, timeout=10) as resp:
                if resp.status != 200:
                    return simulator.step()
                data = await resp.read()
                feed = gtfs_realtime_pb2.FeedMessage()
                feed.ParseFromString(data)
                vehicles = []
                for entity in feed.entity:
                    if entity.HasField('vehicle'):
                        v = entity.vehicle
                        vid = str(v.vehicle.id) if v.vehicle.id else (str(v.trip.trip_id) if v.trip.trip_id else 'unknown')
                        position = v.position
                        lat = position.latitude if position and position.latitude else 0.0
                        lon = position.longitude if position and position.longitude else 0.0
                        ts = int(v.timestamp) if v.timestamp else int(time.time())
                        speed = position.speed if position and hasattr(position, 'speed') and position.speed is not None else 0.0
                        vehicles.append({'id': vid, 'lat': lat, 'lon': lon, 'timestamp': ts, 'speed': speed})
                if vehicles:
                    return vehicles
                else:
                    return simulator.step()
    except Exception:
        return simulator.step()
