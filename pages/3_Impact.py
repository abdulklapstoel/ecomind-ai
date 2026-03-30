import streamlit as st
from utils.ai import ask_ai
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.storage import save_impact_analysis_db_wrapper, _get_guest_user_id
from datetime import datetime
import logging

# ─── Logger ─────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── Config ─────────────────────────────────────
st.set_page_config(
    page_title="Impact | EcoMind AI",
    page_icon="📊",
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

# ─── Header ─────────────────────────────────────
st.markdown("## 📊 Impact Analyse")
st.caption("Bereken je eco score op 4 gebieden.")
st.divider()

# ─── Score functions ─────────────────────────────
def calculate_score(transport, voeding, energie, afval):
    score = 10
    score -= {"Fiets / Te voet": 0, "Openbaar vervoer": 2,
              "Auto (carpool)": 3, "Auto (alleen)": 5}.get(transport, 3)
    score -= {"Vegetarisch / Vegan": 0, "Weinig vlees": 1,
              "Gemiddeld": 3, "Veel vlees": 5}.get(voeding, 2)
    score -= {"Laag / Groene stroom": 0, "Gemiddeld": 2, "Hoog": 4}.get(energie, 2)
    score -= {"Goed (sorteert alles)": 0, "Gemiddeld": 1, "Slecht": 3}.get(afval, 1)
    return max(1, min(10, score))


def category_scores(transport, voeding, energie, afval):
    return {
        "Transport": 10 - {"Fiets / Te voet": 0, "Openbaar vervoer": 2,
                           "Auto (carpool)": 3, "Auto (alleen)": 5}.get(transport, 3),
        "Voeding": 10 - {"Vegetarisch / Vegan": 0, "Weinig vlees": 1,
                         "Gemiddeld": 3, "Veel vlees": 5}.get(voeding, 2),
        "Energie": 10 - {"Laag / Groene stroom": 0, "Gemiddeld": 2, "Hoog": 4}.get(energie, 2),
        "Afval": 10 - {"Goed (sorteert alles)": 0, "Gemiddeld": 1, "Slecht": 3}.get(afval, 1),
    }


# ─── Form ───────────────────────────────────────
with st.form("impact_form"):
    c1, c2 = st.columns(2)

    with c1:
        transport = st.selectbox("🚗 Transport",
            ["Fiets / Te voet", "Openbaar vervoer", "Auto (carpool)", "Auto (alleen)"])
        voeding = st.selectbox("🍽️ Voeding",
            ["Vegetarisch / Vegan", "Weinig vlees", "Gemiddeld", "Veel vlees"])

    with c2:
        energie = st.selectbox("⚡ Energie",
            ["Laag / Groene stroom", "Gemiddeld", "Hoog"])
        afval = st.selectbox("♻️ Afval",
            ["Goed (sorteert alles)", "Gemiddeld", "Slecht"])

    submitted = st.form_submit_button("🌿 Analyseer mijn impact", use_container_width=True)


# ─── Results ────────────────────────────────────
if submitted:
    score = calculate_score(transport, voeding, energie, afval)
    cat = category_scores(transport, voeding, energie, afval)

    st.success(f"Eco score: {score}/10")

    # ─── AI ─────────────────────────────────────
    prompt = f"""
Analyseer deze levensstijl:
Transport {cat['Transport']}/10
Voeding {cat['Voeding']}/10
Energie {cat['Energie']}/10
Afval {cat['Afval']}/10
Totale score {score}/10

Geef concrete CO2 en besparing tips.
"""

    with st.spinner("AI analyse..."):
        try:
            uitleg = ask_ai(prompt, mode="analyse")
            uitleg = str(uitleg) if uitleg else "Geen analyse ontvangen."
        except Exception as e:
            logger.error(str(e))
            st.error("AI fout")
            st.stop()

    st.markdown(uitleg)

    # ─── Save ───────────────────────────────────
    try:
        user_id = _get_guest_user_id()
        save_impact_analysis_db_wrapper(user_id, {
            "score": score,
            "categories": cat,
            "uitleg": uitleg,
            "tijd": datetime.now().strftime("%H:%M"),
        })
    except Exception as e:
        logger.error(f"Save error: {str(e)}")

    # ─── Navigation FIXED ───────────────────────
    if st.button("📈 Dashboard"):
        st.switch_page("pages/4_Dashboard.py")