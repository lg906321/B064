import redis
from .config import settings


class RedisClient:
    def __init__(self):
        self._client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
            decode_responses=True
        )
    
    def get_client(self):
        return self._client
    
    def get_user_materials(self, user_id: int):
        key = f"user_materials:{user_id}"
        return self._client.hgetall(key)
    
    def add_material(self, user_id: int, material: str, quantity: int):
        key = f"user_materials:{user_id}"
        return self._client.hincrby(key, material, quantity)
    
    def get_material(self, user_id: int, material: str):
        key = f"user_materials:{user_id}"
        value = self._client.hget(key, material)
        return int(value) if value else 0


redis_client = RedisClient()
