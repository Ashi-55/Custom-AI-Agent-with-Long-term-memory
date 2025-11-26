import os
import streamlit as st

from src.config.settings import settings
from src.llm.client import LLMClient
from src.memory.chroma_store import ChromaVectorMemory
from src.memory.redis_store import RedisProfileStore, RedisVectorLikeMemory
from src.agent.conversation import ConversationAgent
from src.utils.audio import WhisperTranscriber


def _init_state():
    if "user_id" not in st.session_state:
        st.session_state["user_id"] = settings.user_id_default
    if "chat" not in st.session_state:
        st.session_state["chat"] = []


def _make_agent():
    llm = LLMClient(
        api_key=st.session_state.get("llm_api_key") or settings.llm_api_key,
        base_url=st.session_state.get("llm_base_url") or settings.llm_base_url,
        default_model=st.session_state.get("llm_model") or settings.llm_model,
    )
    backend = st.session_state.get("memory_backend") or settings.memory_backend
    if backend == "chroma":
        mem = ChromaVectorMemory(embedder=llm.embed)
    else:
        mem = RedisVectorLikeMemory()
    profile = RedisProfileStore()
    return ConversationAgent(llm=llm, memory_store=mem, profile_store=profile)


st.set_page_config(page_title="Custom AI Agent", page_icon="🤖", layout="wide")
_init_state()
agent = _make_agent()

with st.sidebar:
    st.header("Settings")
    st.text_input("User ID", key="user_id")
    st.selectbox("Memory Backend", options=["chroma", "redis"], index=0 if settings.memory_backend == "chroma" else 1, key="memory_backend")
    st.text_input("Model", value=settings.llm_model, key="llm_model")
    st.text_input("Base URL", value=settings.llm_base_url or "", key="llm_base_url")
    st.text_input("API Key", type="password", value=settings.llm_api_key, key="llm_api_key")
    st.checkbox("Voice Input (Whisper)", value=settings.whisper_enabled, key="whisper_enabled")
    st.text_input("Whisper Model", value=settings.whisper_model, key="whisper_model")
    if st.button("Save Preferences"):
        agent.update_preferences(st.session_state["user_id"], {
            "model": st.session_state["llm_model"],
            "voice": st.session_state.get("whisper_enabled", False),
        })

st.title("Conversational AI Agent")

col1, col2 = st.columns([2, 1])
with col1:
    user_text = st.text_area("Message")
    audio_text = None
    if st.session_state.get("whisper_enabled"):
        up = st.file_uploader("Audio", type=["wav", "mp3", "m4a"])
        if up is not None:
            tmp_path = os.path.join(".tmp", up.name)
            os.makedirs(".tmp", exist_ok=True)
            with open(tmp_path, "wb") as f:
                f.write(up.read())
            transcriber = WhisperTranscriber(model_size=st.session_state.get("whisper_model", "small"))
            audio_text = transcriber.transcribe(tmp_path)
            st.info(f"Transcription: {audio_text}")
    if st.button("Send"):
        text_input = audio_text or user_text
        if text_input:
            st.session_state["chat"].append({"role": "user", "content": text_input})
            agent = _make_agent()
            reply = agent.handle_text(st.session_state["user_id"], text_input)
            st.session_state["chat"].append({"role": "assistant", "content": reply})

with col2:
    st.subheader("Chat")
    for m in st.session_state["chat"]:
        st.markdown(f"**{m['role'].capitalize()}:** {m['content']}")
