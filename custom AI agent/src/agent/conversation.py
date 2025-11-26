from typing import Any, Dict, List

from src.config.settings import settings
from src.llm.client import LLMClient
from src.memory.base import ProfileStore, VectorMemoryStore
from src.agent.memory_manager import MemoryManager


class ConversationAgent:
    def __init__(self, llm: LLMClient, memory_store: VectorMemoryStore, profile_store: ProfileStore):
        self.llm = llm
        self.memory_store = memory_store
        self.profile_store = profile_store
        self.memory_manager = MemoryManager(memory_store, llm)

    def build_messages(self, user_id: str, user_text: str) -> List[Dict[str, Any]]:
        prefs = self.profile_store.get(user_id)
        mems = self.memory_store.search(user_id=user_id, query=user_text, top_k=5)
        context_parts = []
        if prefs:
            context_parts.append(f"Preferences: {prefs}")
        if mems:
            context_parts.append("Memories: " + "; ".join(m["text"] for m in mems))
        system = "You are a helpful assistant. Use preferences and memories when relevant."
        if context_parts:
            system += " " + " ".join(context_parts)
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user_text},
        ]

    def handle_text(self, user_id: str, text: str) -> str:
        msgs = self.build_messages(user_id, text)
        reply = self.llm.generate(messages=msgs)
        items = self.memory_manager.extract(user_text=text, assistant_text=reply)
        self.memory_manager.store(user_id=user_id, items=items)
        return reply

    def update_preferences(self, user_id: str, prefs: Dict[str, Any]) -> None:
        self.profile_store.upsert(user_id, prefs)
