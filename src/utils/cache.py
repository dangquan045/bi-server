import redis
from src.utils.enviroment import REDIS_DB_HOST, REDIS_DB_PORT, REDIS_DB_DB, REDIS_DB_PASSWORD

mem_cache = redis.Redis(
    host=REDIS_DB_HOST,
    port=REDIS_DB_PORT,
    db=REDIS_DB_DB,
    password=REDIS_DB_PASSWORD,
    decode_responses=True,
    ssl=True
)

def set_cache_json(key, value):
    # DeprecationWarning: Redis.hmset() is deprecated. Use Redis.hset() instead.
    try:
        mem_cache.hset(key, mapping=value)
    except:
        print('set_cache_json error')
        mem_cache.hmset(key, value)

def get_cache_json(key):
    return mem_cache.hgetall(key) or {}

def set_cache_string(key, value, ttl=None):
    mem_cache.set(key, value, ex=ttl)


def get_cache_string(key):
    return mem_cache.get(key) or ''

def del_cache_key(key):
    del mem_cache[key]

def get_ttl(key):
    return mem_cache.ttl(key)
