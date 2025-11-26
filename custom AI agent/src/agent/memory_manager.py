from typing import List

from src.llm.client import LLMClient
from src.memory.base import VectorMemoryStore


class MemoryManager:
    def __init__(self, store: VectorMemoryStore, llm: LLMClient):
        self.store = store
        self.llm = llm

    def extract(self, user_text: str, assistant_text: str) -> List[str]:
        prompt = [
            {"role": "system", "content": "Extract concise facts or preferences worth remembering as a list."},
            {"role": "user", "content": f"User: {user_text}\nAssistant: {assistant_text}"},
        ]
        out = self.llm.generate(messages=prompt)
        lines = [l.strip("- ") for l in out.splitlines() if l.strip()]
        return lines[:5]

    def store(self, user_id: str, items: List[str]) -> None:
        if not items:
            return
        self.store.add(user_id=user_id, texts=items, metadatas=[{"type": "fact"} for _ in items])
