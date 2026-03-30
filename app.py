import streamlit as st
from utils.db import init_db
from utils.styles import apply_styles
from utils.navbar import render_navbar

# Initialize database on app startup
init_db()

st.set_page_config(
    page_title="EcoMind AI",
    page_icon="🌱",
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

st.markdown("""
<div class="hero-title">Ontdek je <span>ecologische</span><br>voetafdruk</div>
<div class="hero-sub">Gepersonaliseerde actieplannen en AI-advies op maat van jouw leven — niet vaag, maar concreet.</div>
""", unsafe_allow_html=True)

if st.button("Start je eerste analyse →", use_container_width=True, type="primary"):
    st.switch_page("pages/3_Impact.py")
