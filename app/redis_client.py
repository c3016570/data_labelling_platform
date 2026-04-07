import redis, json
from config import get_config

cfg =get_config()

r = redis.Redis(
    host=cfg.REDIS_HOST,
    port=cfg.REDIS_PORT,
    db=cfg.REDIS_DB,
    decode_responses=True
)

def cache_task_status(task_id, data, ttl = None):
    ttl = ttl or cfg.CACHE_TASK_TTL
    r.setex(f"task:{task_id}", ttl, json.dumps(data))

def get_cached_task(task_id):
    raw = r.get(f"task:{task_id}")
    return json.loads(raw) if raw else None

