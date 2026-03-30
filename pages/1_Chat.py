import streamlit as st
from datetime import datetime
import logging

from utils.ai import ask_ai
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.storage import (
    _get_guest_user_id, create_chat_session, get_chat_sessions, load_chat_session,
    save_chat_session, delete_chat_session, get_chat_session_meta, update_chat_session_meta
)

# ─── Logger setup ─────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Chat | EcoMind AI",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": None,
    },)

apply_styles()
render_navbar()

user_id = _get_guest_user_id()

# ─── Helpers ──────────────────────────────────────────────────
def detect_language(text: str) -> str:
    nl_words = ["het", "een", "ik", "jij", "je", "zijn", "niet", "wel", "nu", "kan", "komt"]
    en_words = ["and", "the", "you", "your", "can", "will", "is", "are", "in", "for"]

    words = text.lower().split()
    score_nl = sum(word in words for word in nl_words)
    score_en = sum(word in words for word in en_words)

    if score_nl > score_en:
        return "nl"
    if score_en > score_nl:
        return "en"
    return st.session_state.get("language", "nl")


def generate_session_title(prompt: str) -> str:
    text = prompt.strip().replace("\n", " ")
    first = text[:60].strip()
    return first + "..." if len(text) > 60 else (first or "Nieuwe Chat")


def safe_rerun():
    try:
        st.rerun()
    except Exception as e:
        st.error("❌ Er ging iets mis bij het verversen.")
        logger.error(f"Rerun error: {str(e)}")


# ─── Session state init ───────────────────────────────────────
if "current_session" not in st.session_state:
    st.session_state.current_session = create_chat_session(user_id, "Nieuwe Chat", "nl")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "language" not in st.session_state:
    st.session_state.language = "nl"

if "mode" not in st.session_state:
    st.session_state.mode = "Chat"

if "temperature" not in st.session_state:
    st.session_state.temperature = st.session_state.get("global_temperature", 0.82)

if "session_title" not in st.session_state:
    meta = get_chat_session_meta(user_id, st.session_state.current_session)
    st.session_state.session_title = meta.get("title", "Nieuwe Chat")
    st.session_state.language = meta.get("language", "nl")


# ─── Sidebar ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💬 Chat sessies")

    if st.button("➕ Nieuwe chat", use_container_width=True):
        if st.session_state.messages:
            save_chat_session(user_id, st.session_state.current_session, st.session_state.messages)
            update_chat_session_meta(
                user_id,
                st.session_state.current_session,
                title=st.session_state.session_title,
                language=st.session_state.language
            )

        prev_lang = st.session_state.language
        st.session_state.current_session = create_chat_session(user_id, "Nieuwe Chat", prev_lang)
        st.session_state.messages = []
        st.session_state.session_title = "Nieuwe Chat"
        st.session_state.language = prev_lang
        st.session_state.mode = "Chat"
        safe_rerun()

    st.divider()

    sessions = get_chat_sessions(user_id)

    for sess in sessions:
        title = sess["title"]
        session_id = sess["session_id"]
        display_title = title[:21] + "..." if len(title) > 24 else title

        col1, col2 = st.columns([5, 1])

        with col1:
            if st.button(display_title, key=session_id, use_container_width=True):
                try:
                    st.session_state.current_session = session_id
                    st.session_state.messages = load_chat_session(user_id, session_id)
                    meta = get_chat_session_meta(user_id, session_id)
                    st.session_state.session_title = meta.get("title", "Nieuwe Chat")
                    st.session_state.language = meta.get("language", "nl")
                    safe_rerun()
                except Exception as e:
                    logger.error(str(e))
                    st.error("Fout bij laden sessie")

        with col2:
            if st.button("🗑️", key=f"del_{session_id}"):
                try:
                    delete_chat_session(user_id, session_id)
                    safe_rerun()
                except Exception as e:
                    logger.error(str(e))
                    st.error("Fout bij verwijderen")


    # Settings
    st.divider()
    st.markdown("#### ⚙️ Chat Instellingen")

    mode = st.selectbox(
        "Modus",
        ["Chat", "Analyse", "Actieplan", "Creatief"],
        index=["Chat", "Analyse", "Actieplan", "Creatief"].index(st.session_state.mode),
    )

    st.session_state.mode = mode


# ─── Top bar ──────────────────────────────────────────────────
col1, col2 = st.columns([6, 1])

with col1:
    st.markdown(f"## 💬 {st.session_state.session_title}")

with col2:
    if st.button("🗑️ Reset"):
        st.session_state.messages = []
        st.session_state.session_title = "Nieuwe Chat"
        save_chat_session(user_id, st.session_state.current_session, [])
        st.rerun()


# ─── Chat display ─────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("time"):
            st.caption(msg["time"])


# ─── Input ────────────────────────────────────────────────────
prompt = st.chat_input("Stel je vraag...")

if prompt:
    now = datetime.now().strftime("%H:%M")

    st.session_state.language = detect_language(prompt)

    if st.session_state.session_title == "Nieuwe Chat":
        st.session_state.session_title = generate_session_title(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "time": now
    })

    with st.spinner("EcoMind AI denkt na..."):
        try:
            reply = ask_ai(
                prompt,
                history=st.session_state.messages[:-1],
                mode=st.session_state.mode.lower(),
                temperature_override=st.session_state.temperature,
            )

            reply = str(reply) if reply else "⚠️ Geen antwoord ontvangen."

        except Exception as e:
            logger.error(f"AI error: {str(e)}")
            st.error("AI fout, probeer opnieuw.")
            st.stop()

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "time": now
    })

    try:
        save_chat_session(user_id, st.session_state.current_session, st.session_state.messages)
        update_chat_session_meta(
            user_id,
            st.session_state.current_session,
            title=st.session_state.session_title,
            language=st.session_state.language
        )
    except Exception as e:
        logger.error(f"Save error: {str(e)}")

    st.rerun()