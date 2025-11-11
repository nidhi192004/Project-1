import math, time, random

CENTER_LAT = 21.1458
CENTER_LON = 79.0882

buses_state = {}
NUM_BUSES = 10

def _make_circle_path(center_lat, center_lon, radius_km=2.0, points=60, phase=0.0):
    path = []
    for i in range(points):
        angle = 2 * math.pi * (i / points) + phase
        dlat = (radius_km / 111.0) * math.sin(angle)
        dlon = (radius_km / (111.0 * math.cos(math.radians(center_lat)))) * math.cos(angle)
        path.append((center_lat + dlat, center_lon + dlon))
    return path

def init():
    global buses_state
    for i in range(1, NUM_BUSES+1):
        phase = (i / NUM_BUSES) * 2 * math.pi
        path = _make_circle_path(CENTER_LAT + (i*0.002), CENTER_LON + (i*0.002), radius_km=1.5 + (i%3)*0.4, points=80, phase=phase)
        buses_state[f'BUS_{i}'] = {
            'id': f'BUS_{i}',
            'path': path,
            'idx': random.randint(0, len(path)-1),
            'last_ts': int(time.time()),
            'stale': (i % 7 == 0),
            'stopped_cycles': 0,
        }

init()

def step():
    global buses_state
    now = int(time.time())
    vehicles = []
    for bid, b in buses_state.items():
        if b.get('stale', False) and random.random() < 0.6:
            ts = b['last_ts'] - random.randint(30,120)
            lat, lon = b['path'][b['idx']]
            speed = 0.0
            b['stopped_cycles'] += 1
        else:
            b['idx'] = (b['idx'] + 1) % len(b['path'])
            lat, lon = b['path'][b['idx']]
            ts = now
            prev = b['path'][b['idx'] - 1]
            ddeg = ((lat - prev[0])**2 + (lon - prev[1])**2)**0.5
            dist_km = ddeg * 111.0
            speed = (dist_km * 1000) / max(1, 3)
            if random.random() < 0.03:
                b['stopped_cycles'] = 1
                speed = 0.0
            else:
                if speed < 0.5:
                    b['stopped_cycles'] += 1
                else:
                    b['stopped_cycles'] = 0
            b['last_ts'] = ts

        vehicles.append({
            'id': b['id'],
            'lat': lat,
            'lon': lon,
            'timestamp': ts,
            'speed': speed
        })
    return vehicles
