import logging
import redis
import os
from contextlib import contextmanager
from contextvars import ContextVar
from src.utils.define import APP_NAME_IN_SHORT

redis_url = os.environ.get("REDIS_CACHE_URL")
REDIS_CLIENT = ContextVar('redis_client')


@contextmanager
def connect_redis():
    temp_redis: redis.StrictRedis = redis.StrictRedis.from_url(
        redis_url, decode_responses=True, client_name=APP_NAME_IN_SHORT)
    context = REDIS_CLIENT.set(temp_redis)

    try:
        yield temp_redis
    except Exception as e:
        logging.error(f"Redis exception: {e}")
    finally:
        temp_redis.close()
        REDIS_CLIENT.reset(context)
