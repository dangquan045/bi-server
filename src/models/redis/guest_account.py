from datetime import timedelta
import logging
from pydantic import BaseModel, Field
from typing import List, Optional
import redis
from src.models.redis.redis import REDIS_CLIENT
import ast


class GuestAccount(BaseModel):
    __prefix__ = "guest"

    device_id: str = Field()
    user_id: str = Field()
    learning_purpose: Optional[List[str]] = Field(default=[])

    @classmethod
    def get_redis_client(cls) -> redis.StrictRedis:
        try:
            redis_client = REDIS_CLIENT.get()
            if not redis_client:
                raise Exception("redis client not ready")

            return redis_client
        except Exception as e:
            logging.error(f"get_redis_client: {e}")
            raise Exception(
                'Redis client not ready. Please initiate context with connect_redis first')

    @classmethod
    def get_store_key(cls, device_id: str):
        return f"{cls.__prefix__}:{device_id}"

    @classmethod
    def get(cls, device_id: str):
        redis_client = cls.get_redis_client()
        key = cls.get_store_key(device_id)

        if not redis_client.exists(key):
            return None

        values = redis_client.hgetall(key)
        return cls(
            device_id=device_id,
            user_id=values.get('user_id'),
            learning_purpose=ast.literal_eval(values.get('learning_purpose', '[]'))
        )

    def exists(self):
        redis_client = self.get_redis_client()
        key = self.get_store_key(self.device_id)
        return redis_client.exists(key) > 0

    def create(self):
        redis_client = self.get_redis_client()
        key = self.get_store_key(self.device_id)

        if self.exists():
            raise Exception(f"{self.key} has been taken")

        pipe = redis_client.pipeline(transaction=True)
        pipe.hmset(key, {'user_id': self.user_id, 'learning_purpose': str(self.learning_purpose)})
        pipe.expire(key, timedelta(days=30))
        pipe.execute()

    def update(self):
        redis_client = self.get_redis_client()
        key = self.get_store_key(self.device_id)
        pipe = redis_client.pipeline(transaction=True)
        pipe.hmset(key, {'user_id': self.user_id, 'learning_purpose': str(self.learning_purpose)})
        pipe.execute()

    def delete(self):
        redis_client = self.get_redis_client()
        key = self.get_store_key(self.device_id)
        redis_client.delete(key)
