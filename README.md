# Custom AI Agent (Long-Term Memory, Optional Voice)

A production-ready, modular conversational AI agent built in Python. It supports persistent long-term memory across sessions (ChromaDB or Redis), recalls user preferences and past context, and offers optional voice input using Whisper. The frontend uses Streamlit and the LLM client is OpenAI-compatible.

## Features
- OpenAI-compatible LLM client (chat + embeddings)
- Persistent memory via ChromaDB or Redis
- Per-user preferences and context recall
- Optional voice input using Faster-Whisper
- Streamlit UI with runtime configuration
- Secure setup via `.env` (no secrets committed)
- Modular architecture designed for future tools/integrations

## Quick Start
1. Ensure Python 3.10+ is installed.
2. Create and activate a virtual environment:
   - Windows PowerShell:
     - `python -m venv .venv`
     - `./.venv/Scripts/Activate.ps1`
3. Install dependencies:
   - `pip install -r requirements.txt`
4. Configure environment:
   - Copy `.env.example` to `.env` and fill in values (see Configuration).
5. Run the UI:
   - `streamlit run src/ui/app.py`
6. In the sidebar, set your `API Key`, `Base URL`, `Model`, and choose memory backend (`chroma` or `redis`).
7. Start chatting. Optionally upload audio (`wav/mp3/m4a`) if voice is enabled.

## Configuration
Set these variables in `.env` (copy from `.env.example`):
- `LLM_API_KEY`: Your OpenAI or compatible provider API key.
- `LLM_BASE_URL`: Optional base URL for an OpenAI-compatible API.
- `LLM_MODEL`: Chat model (e.g., `gpt-4o-mini`).
- `EMBEDDING_MODEL`: Embedding model (e.g., `text-embedding-3-small`).
- `MEMORY_BACKEND`: `chroma` or `redis`.
- `CHROMA_DIR`: Persistent directory for ChromaDB (e.g., `.chroma`).
- `REDIS_URL`: Redis connection URL (e.g., `redis://localhost:6379/0`).
- `WHISPER_ENABLED`: `true` to enable audio input (requires Faster-Whisper + FFmpeg).
- `WHISPER_MODEL`: Whisper model size (e.g., `small`).
- `USER_ID`: Default user id.

Runtime overrides: the Streamlit sidebar can override `API Key`, `Base URL`, `Model`, memory backend, and voice toggle.

## Architecture
- `src/config/settings.py`: Loads `.env` into strongly-typed settings.
- `src/llm/client.py`: OpenAI-compatible client for chat and embeddings.
- `src/memory/base.py`: Interfaces for vector memory and user profiles.
- `src/memory/chroma_store.py`: Persistent vector store using ChromaDB with per-user metadata.
- `src/memory/redis_store.py`: Redis-backed profile store and simple list-based memory.
- `src/agent/memory_manager.py`: Extracts salient facts/preferences and persists them.
- `src/agent/conversation.py`: Retrieval-augmented conversation, updates memory post-reply.
- `src/utils/audio.py`: Faster-Whisper transcription wrapper.
- `src/ui/app.py`: Streamlit-based UI for text and optional voice chat.

### Data Flow
- Build messages with preferences and retrieved memories.
- Generate assistant reply via LLM.
- Extract concise facts/preferences from the exchange.
- Persist extracted items to the selected memory backend.

## Memory Backends
- **ChromaDB**: Vector similarity search with stored embeddings. Set `MEMORY_BACKEND=chroma` and `CHROMA_DIR`.
- **Redis**: Lightweight profile store (`HSET`) and recent memory list for basic recall. Set `MEMORY_BACKEND=redis` and provide `REDIS_URL`.

## Voice Input (Optional)
- Enable with `WHISPER_ENABLED=true` and select `WHISPER_MODEL` (e.g., `small`).
- Install FFmpeg:
  - Windows: `choco install ffmpeg` or download from ffmpeg.org and add to PATH.
- Upload audio (`wav/mp3/m4a`) in the UI; it is transcribed and used as the message.

## Production Notes
- Do not commit secrets. Use `.env` and environment injection in deployment.
- Configure persistent storage volumes for ChromaDB (`CHROMA_DIR`).
- Use a managed Redis service for reliability when `MEMORY_BACKEND=redis`.
- Consider rate limiting and retries (already implemented via `tenacity`).
- Add observability (structured logs, request tracing) and error reporting as needed.

## Extending the Agent
- New tools: extend `ConversationAgent` to include tool schemas and pass `tools` to `LLMClient.generate`.
- New memory backend: implement `VectorMemoryStore` and wire into `_make_agent` in `src/ui/app.py`.
- Custom UI: extend Streamlit panels or replace with FastAPI + React while reusing the core modules.

## Troubleshooting
- Missing GPU for Whisper: Faster-Whisper falls back to CPU; choose smaller models.
- ChromaDB path issues: ensure `CHROMA_DIR` exists and is writable.
- Redis connection errors: confirm `REDIS_URL` and that the server is reachable.
- LLM errors: verify `LLM_API_KEY`, `LLM_BASE_URL`, and model names.
- Streamlit port conflicts: run with `streamlit run src/ui/app.py --server.port 8502`.

## Commands
- Create venv: `python -m venv .venv`
- Activate venv (Windows): `./.venv/Scripts/Activate.ps1`
- Install deps: `pip install -r requirements.txt`
- Run UI: `streamlit run src/ui/app.py`

## Project Structure
```
custom AI agent/
├─ requirements.txt
├─ .env.example
├─ src/
│  ├─ config/
│  │  └─ settings.py
│  ├─ llm/
│  │  └─ client.py
│  ├─ memory/
│  │  ├─ base.py
│  │  ├─ chroma_store.py
│  │  └─ redis_store.py
│  ├─ agent/
│  │  ├─ memory_manager.py
│  │  └─ conversation.py
│  ├─ utils/
│  │  ├─ audio.py
│  │  └─ logging.py
│  └─ ui/
│     └─ app.py
```

## License
Set your preferred license (e.g., MIT) and add `LICENSE` at the repository root.
