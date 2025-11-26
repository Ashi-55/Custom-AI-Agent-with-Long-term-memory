from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class VectorMemoryStore(ABC):
    @abstractmethod
    def add(self, user_id: str, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None: ...

    @abstractmethod
    def search(self, user_id: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]: ...


class ProfileStore(ABC):
    @abstractmethod
    def upsert(self, user_id: str, prefs: Dict[str, Any]) -> None: ...

    @abstractmethod
    def get(self, user_id: str) -> Dict[str, Any]: ...
