import uuid
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.utils.embedding_functions import EmbeddingFunction

from src.config.settings import settings


class _LLMEmbedder(EmbeddingFunction):
    def __init__(self, embedder):
        self.embedder = embedder

    def __call__(self, texts: List[str]) -> List[List[float]]:
        return self.embedder(texts)


class ChromaVectorMemory:
    def __init__(self, embedder):
        self.client = chromadb.PersistentClient(path=settings.chroma_dir)
        self.collection = self.client.get_or_create_collection(name="memories", embedding_function=_LLMEmbedder(embedder))

    def add(self, user_id: str, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None:
        ids = [str(uuid.uuid4()) for _ in texts]
        mds = metadatas or [{} for _ in texts]
        for md in mds:
            md["user_id"] = user_id
        self.collection.add(ids=ids, documents=texts, metadatas=mds)

    def search(self, user_id: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        res = self.collection.query(query_texts=[query], n_results=top_k, where={"user_id": user_id})
        out: List[Dict[str, Any]] = []
        for i in range(len(res.get("documents", [[]])[0])):
            out.append({
                "text": res["documents"][0][i],
                "metadata": res["metadatas"][0][i],
                "distance": res["distances"][0][i] if "distances" in res else None,
            })
        return out
