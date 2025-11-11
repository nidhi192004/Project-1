import os

GTFS_RT_URL = os.getenv('GTFS_RT_URL', '').strip()
USE_SIMULATOR = (GTFS_RT_URL == '')
FETCH_INTERVAL = int(os.getenv('FETCH_INTERVAL', '5'))
STALE_SECONDS = int(os.getenv('STALE_SECONDS', '60'))
USE_REDIS = os.getenv('USE_REDIS', 'false').lower() in ('1','true','yes')
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
