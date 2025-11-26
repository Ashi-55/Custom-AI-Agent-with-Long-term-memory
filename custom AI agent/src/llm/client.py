from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
from typing import Any, Dict, List, Optional

from src.config.settings import settings


class LLMClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, default_model: Optional[str] = None):
        key = api_key or settings.llm_api_key
        url = base_url or settings.llm_base_url
        self.model = default_model or settings.llm_model
        if url:
            self.client = OpenAI(api_key=key, base_url=url)
        else:
            self.client = OpenAI(api_key=key)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def generate(self, messages: List[Dict[str, Any]], model: Optional[str] = None, tools: Optional[List[Dict[str, Any]]] = None) -> str:
        m = model or self.model
        r = self.client.chat.completions.create(model=m, messages=messages, tools=tools)
        return r.choices[0].message.content or ""

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def embed(self, texts: List[str], model: Optional[str] = None) -> List[List[float]]:
        em = model or settings.embedding_model
        res = self.client.embeddings.create(model=em, input=texts)
        return [d.embedding for d in res.data]
