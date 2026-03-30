import json
import os
import uuid
import streamlit as st
from datetime import datetime
from .db import (
    save_user_preferences_db, get_user_preferences_db,
    add_chat_message_db, get_chat_history_db, delete_chat_message_db,
    save_impact_analysis_db, get_impact_history_db, delete_impact_analysis_db,
    save_action_plan_db, get_action_plans_db, delete_action_plan_db
)

# Legacy JSON fallback paths
PREFERENCES_FILE = "user_preferences.json"
CHAT_HISTORY_FILE = "chat_history.json"

def _get_guest_user_id():
    """
    Get a unique guest user ID per session.
    Each visitor gets their own unique ID to prevent data mixing.
    """
    if "guest_user_id" not in st.session_state:
        # Generate a unique ID for this session
        st.session_state.guest_user_id = f"guest_{uuid.uuid4().hex[:12]}"
    return st.session_state.guest_user_id

# User Preferences Functions
def save_user_preferences(preferences, user_id=None):
    """Save user preferences (wrapper for backward compatibility)."""
    if user_id is None:
        user_id = _get_guest_user_id()

    try:
        save_user_preferences_db(user_id, preferences)
        return True, None
    except Exception as e:
        # Fallback to JSON
        try:
            with open(PREFERENCES_FILE, 'w', encoding='utf-8') as f:
                json.dump(preferences, f, ensure_ascii=False, indent=2)
            return True, None
        except Exception as fallback_error:
            error_msg = f"Failed to save preferences: {str(e)}, fallback also failed: {str(fallback_error)}"
            return False, error_msg

def get_user_preferences(user_id=None):
    """Get user preferences (wrapper for backward compatibility)."""
    if user_id is None:
        user_id = _get_guest_user_id()

    try:
        return get_user_preferences_db(user_id), None
    except Exception:
        # Fallback to JSON
        try:
            if os.path.exists(PREFERENCES_FILE):
                with open(PREFERENCES_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f), None
        except Exception:
            pass
        return {}, "Could not load preferences"

# Chat History Functions
def add_chat_message(role, content, user_id=None):
    """Add a chat message (wrapper for backward compatibility)."""
    if user_id is None:
        user_id = _get_guest_user_id()

    try:
        add_chat_message_db(user_id, role, content)
        return True, None
    except Exception as e:
        # Fallback to JSON
        try:
            history = get_chat_history()
            history.append({"role": role, "content": content, "timestamp": datetime.now().isoformat()})
            with open(CHAT_HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
            return True, None
        except Exception as fallback_error:
            error_msg = f"Failed to save message: {str(e)}, fallback also failed: {str(fallback_error)}"
            return False, error_msg

def get_chat_history(user_id=None):
    """Get chat history (wrapper for backward compatibility)."""
    if user_id is None:
        user_id = _get_guest_user_id()

    try:
        messages = get_chat_history_db(user_id)
        # Convert to legacy format
        return [{"role": msg["role"], "content": msg["content"]} for msg in messages], None
    except Exception:
        # Fallback to JSON
        try:
            if os.path.exists(CHAT_HISTORY_FILE):
                with open(CHAT_HISTORY_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f), None
        except Exception:
            pass
        return [], "Could not load chat history"

def delete_chat_message(message_index, user_id=None):
    """Delete a chat message (wrapper for backward compatibility)."""
    if user_id is None:
        user_id = _get_guest_user_id()

    try:
        delete_chat_message_db(user_id, message_index)
    except Exception:
        # Fallback to JSON
        try:
            history = get_chat_history()
            if 0 <= message_index < len(history):
                history.pop(message_index)
                with open(CHAT_HISTORY_FILE, 'w', encoding='utf-8') as f:
                    json.dump(history, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

# DB-specific wrapper functions for direct use
def save_user_preferences_db_wrapper(user_id, preferences):
    """Direct DB wrapper for saving user preferences."""
    return save_user_preferences_db(user_id, preferences)

def get_user_preferences_db_wrapper(user_id):
    """Direct DB wrapper for getting user preferences."""
    return get_user_preferences_db(user_id)

def add_chat_message_db_wrapper(user_id, role, content):
    """Direct DB wrapper for adding chat messages."""
    return add_chat_message_db(user_id, role, content)

def get_chat_history_db_wrapper(user_id=None):
    """Direct DB wrapper for getting chat history."""
    return get_chat_history_db(user_id)

def delete_chat_message_db_wrapper(user_id, message_index):
    """Direct DB wrapper for deleting chat messages."""
    return delete_chat_message_db(user_id, message_index)

def save_impact_analysis_db_wrapper(user_id, analysis_data):
    """Direct DB wrapper for saving impact analyses."""
    return save_impact_analysis_db(user_id, analysis_data)

def get_impact_history_db_wrapper(user_id):
    """Direct DB wrapper for getting impact history."""
    return get_impact_history_db(user_id)

def delete_impact_analysis_db_wrapper(user_id, analysis_id):
    """Direct DB wrapper for deleting an impact analysis."""
    return delete_impact_analysis_db(user_id, analysis_id)


def save_action_plan_db_wrapper(user_id, plan_data):
    """Direct DB wrapper for saving action plans."""
    return save_action_plan_db(user_id, plan_data)


def delete_action_plan_db_wrapper(user_id, plan_id):
    """Direct DB wrapper for deleting an action plan."""
    return delete_action_plan_db(user_id, plan_id)

def get_action_plans_db_wrapper(user_id):
    """Direct DB wrapper for getting action plans."""
    return get_action_plans_db(user_id)

# Chat Session Functions (ChatGPT-style)
def create_chat_session(user_id, title="Nieuwe Chat", language="nl"):
    """Create a new chat session and return session_id."""
    import uuid
    session_id = str(uuid.uuid4())
    try:
        from .db import create_chat_session_db
        create_chat_session_db(user_id, session_id, title, language)
        return session_id
    except Exception:
        return session_id  # Fallback

def get_chat_sessions(user_id):
    """Get all chat sessions for a user."""
    try:
        from .db import get_chat_sessions_db
        data = get_chat_sessions_db(user_id)
        # Each row: (session_id, title, language, created_at, updated_at)
        return [
            {
                "session_id": row[0],
                "title": row[1],
                "language": row[2] or "nl",
                "created_at": row[3],
                "updated_at": row[4],
            }
            for row in data
        ]
    except Exception:
        return []


def load_chat_session(user_id, session_id):
    """Load messages for a specific session."""
    try:
        from .db import get_chat_session_messages_db
        messages = get_chat_session_messages_db(user_id, session_id)
        return [{"role": msg[0], "content": msg[1], "time": msg[2]} for msg in messages]
    except Exception:
        return []


def get_chat_session_meta(user_id, session_id):
    """Get session metadata (title, language)."""
    try:
        from .db import get_chat_session_meta_db
        return get_chat_session_meta_db(user_id, session_id)
    except Exception:
        return {"title": "Nieuwe Chat", "language": "nl"}


def update_chat_session_meta(user_id, session_id, title=None, language=None):
    """Update session title/language."""
    try:
        from .db import update_chat_session_meta_db
        update_chat_session_meta_db(user_id, session_id, title=title, language=language)
    except Exception:
        pass

def save_chat_session(user_id, session_id, messages, title=None):
    """Save messages to a session."""
    try:
        from .db import save_chat_session_db
        save_chat_session_db(user_id, session_id, messages, title)
    except Exception:
        pass

def delete_chat_session(user_id, session_id):
    """Delete a chat session."""
    try:
        from .db import delete_chat_session_db
        delete_chat_session_db(user_id, session_id)
    except Exception:
        pass
