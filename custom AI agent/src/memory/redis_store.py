from typing import Any, Dict, List, Optional

import redis

from src.config.settings import settings


class RedisProfileStore:
    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True)

    def upsert(self, user_id: str, prefs: Dict[str, Any]) -> None:
        self.client.hset(name=f"profile:{user_id}", mapping={k: str(v) for k, v in prefs.items()})

    def get(self, user_id: str) -> Dict[str, Any]:
        return self.client.hgetall(f"profile:{user_id}")


class RedisVectorLikeMemory:
    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True)

    def add(self, user_id: str, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None:
        for i, t in enumerate(texts):
            md = metadatas[i] if metadatas and i < len(metadatas) else {}
            self.client.lpush(f"memory:{user_id}", f"{md}|{t}")

    def search(self, user_id: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        items = self.client.lrange(f"memory:{user_id}", 0, top_k - 1)
        out: List[Dict[str, Any]] = []
        for it in items:
            sep = it.find("|")
            meta_raw = it[:sep]
            text = it[sep + 1 :]
            out.append({"text": text, "metadata": {"raw": meta_raw}})
        return out
