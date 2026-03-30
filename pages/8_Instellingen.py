"""
Instellingen & Voorkeuren Page
Configure your EcoMind AI experience and preferences.
"""

import streamlit as st
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.storage import save_user_preferences_db_wrapper, get_user_preferences_db_wrapper, _get_guest_user_id
from utils.logger import setup_logging

st.set_page_config(
    page_title="Instellingen | EcoMind AI",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": None,
    },
)

apply_styles()
render_navbar()
logger = setup_logging(__name__)

with st.sidebar:
    st.divider()

st.markdown("## ⚙️ Instellingen")
st.caption("Pas het gedrag van EcoMind AI aan naar jouw voorkeur.")
st.divider()

# Get current preferences
user_id = _get_guest_user_id()
current_prefs = get_user_preferences_db_wrapper(user_id)

# ─── AI Gedrag ──────────────────────────────────────
st.markdown("### 🤖 AI Gedrag")
st.caption("Bepaal hoe creatief de AI standaard reageert in nieuwe chatsessies.")

default_temp = st.slider(
    "Standaard creativiteit",
    min_value=0.4,
    max_value=1.8,
    value=st.session_state.get("global_temperature", 0.82),
    step=0.05,
    help="Lager = voorspelbaar, Hoger = verrassend"
)
st.session_state["global_temperature"] = default_temp

st.caption("Deze instelling geldt voor nieuwe chatsessies.")

st.divider()

# ─── Meldingen ──────────────────────────────────────
st.markdown("### 🔔 Meldingen")

notifications = st.checkbox(
    "Ontvang tips voor verbetering",
    value=current_prefs.get('notifications', True),
    help="Krijg suggesties om je duurzaamheid te verbeteren"
)

data_sharing = st.checkbox(
    "Deel anonieme gebruiksstatistieken",
    value=current_prefs.get('data_sharing', False),
    help="Help de app verbeteren — geen persoonlijke data"
)

st.divider()

col_save, col_reset = st.columns([1, 1])

with col_save:
    if st.button("💾 Opslaan", use_container_width=True, type="primary"):
        preferences = {
            'notifications': notifications,
            'data_sharing': data_sharing,
            'global_temperature': default_temp,
        }
        try:
            save_user_preferences_db_wrapper(user_id, preferences)
            st.success("✅ Instellingen opgeslagen!")
        except Exception as e:
            logger.error(f"Error saving preferences: {e}")
            st.error("❌ Fout bij opslaan. Probeer het opnieuw.")

with col_reset:
    if st.button("🔄 Standaard herstellen", use_container_width=True):
        default_prefs = {
            'notifications': True,
            'data_sharing': False,
            'global_temperature': 0.82,
        }
        try:
            save_user_preferences_db_wrapper(user_id, default_prefs)
            st.session_state["global_temperature"] = 0.82
            st.success("✅ Standaard instellingen hersteld!")
            st.rerun()
        except Exception as e:
            logger.error(f"Error resetting preferences: {e}")
            st.error("❌ Fout bij herstellen. Probeer het opnieuw.")
