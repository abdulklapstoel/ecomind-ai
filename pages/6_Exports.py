"""
Export & Download Page
Download your action plans and impact reports as PDF documents.
"""

import streamlit as st
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.pdf_export import create_action_plan_pdf, create_impact_report_pdf
from utils.storage import get_action_plans_db_wrapper, get_impact_history_db_wrapper, _get_guest_user_id
from utils.logger import setup_logging

st.set_page_config(
    page_title="Exports | EcoMind AI",
    page_icon="📥",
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

# ─── HEADER ──────────────────────────────────────────
st.markdown("## 📥 Download je bestanden")
st.caption("Exporteer je actieplannen en analyses als PDF — om af te printen, te delen, of offline te lezen.")
st.divider()

# ─── ACTION PLANS ────────────────────────────────────
st.markdown("### 📋 Actieplannen")

user_id = _get_guest_user_id()
actieplan_list = get_action_plans_db_wrapper(user_id) or []

if isinstance(actieplan_list, list) and actieplan_list:
    for idx, plan in enumerate(reversed(actieplan_list)):
        datum = plan.get("datum", "Onbekend")
        focus = ", ".join(plan.get("focus", ["Onbekend"])) if isinstance(plan.get("focus"), list) else str(plan.get("focus"))

        col1, col2, col3 = st.columns([2, 2, 1.5])

        with col1:
            st.write(f"**{datum}** — Focus: {focus}")

        with col2:
            st.caption(f"Leeftijd: {plan.get('leeftijd', '?')} • {plan.get('locatie', 'Onbekend')}")

        with col3:
            try:
                pdf_bytes = create_action_plan_pdf(
                    plan_text=plan.get("plan", ""),
                    user_name="Jij",
                    age=plan.get("leeftijd", 0),
                    focus_areas=plan.get("focus", []),
                    timestamp=f"{datum} {plan.get('tijd', '')}"
                )
                st.download_button(
                    label="📥 PDF",
                    data=pdf_bytes,
                    file_name=f"actieplan_{datum.replace('/', '-')}.pdf",
                    mime="application/pdf",
                    key=f"action_plan_{idx}",
                    use_container_width=True,
                )
                logger.info(f"Action plan PDF prepared for download | date={datum}")
            except Exception as e:
                logger.error(f"Error generating PDF: {e}")
                st.error("❌ Fout bij PDF generatie")
else:
    st.info("💡 Je hebt nog geen actieplannen gegenereerd. Ga naar de 'Actieplan' pagina om te starten.")

st.divider()

# ─── IMPACT ANALYSES ────────────────────────────────
st.markdown("### 📊 Impact Analyses")

impact_list = get_impact_history_db_wrapper(user_id) or []

if isinstance(impact_list, list) and impact_list:
    
    for idx, analysis in enumerate(reversed(impact_list)):
        datum = analysis.get("datum", "Onbekend")
        score = analysis.get("score", "?")
        transport = analysis.get("transport", "Onbekend")
        
        col1, col2, col3 = st.columns([2, 2, 1.5])
        
        with col1:
            st.write(f"**{datum}** — Score: **{score}/10**")
        
        with col2:
            st.caption(f"Transport: {transport}")
        
        with col3:
            try:
                pdf_bytes = create_impact_report_pdf(
                    score=score,
                    categories=analysis.get("categories", {}),
                    analysis=analysis.get("uitleg", ""),
                    details={
                        "transport": analysis.get("transport", ""),
                        "voeding": analysis.get("voeding", ""),
                        "energie": analysis.get("energie", ""),
                        "afval": analysis.get("afval", ""),
                    },
                    timestamp=f"{datum} {analysis.get('tijd', '')}"
                )
                st.download_button(
                    label="📥 PDF",
                    data=pdf_bytes,
                    file_name=f"analyse_{datum.replace('/', '-')}.pdf",
                    mime="application/pdf",
                    key=f"impact_{idx}",
                    use_container_width=True,
                )
                logger.info(f"Impact report PDF prepared for download | date={datum} | score={score}")
            except Exception as e:
                logger.error(f"Error generating impact PDF: {e}")
                st.error("❌ Fout bij PDF generatie")
else:
    st.info("💡 Je hebt nog geen analyses uitgevoerd. Ga naar de 'Impact' pagina om je eco score te berekenen.")

st.divider()

# ─── INFO ───────────────────────────────────────────
st.markdown("### 💡 Over Downloads")
st.caption("""
- **PDF's zijn offline beschikbaar** — Download groeit niet meer
- **Delen via email** — Print of forward naar vrienden
- **Privé** — Downloads worden niet opgeslagen op onze servers
- **Altijd beschikbaar** — Zolang je session actief is
""")
