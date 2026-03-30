"""
Personalized Action Plan Page
Generate customized daily/weekly sustainability action plans tailored to user profile.
"""

import streamlit as st
from utils.ai import ask_ai
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.storage import save_action_plan_db_wrapper, _get_guest_user_id
from utils.constants import (
    TRANSPORT_OPTIONS, VOEDING_OPTIONS, ENERGIE_OPTIONS, BUDGET_OPTIONS,
    WONING_OPTIONS, LOCATIE_OPTIONS, TIJD_OPTIONS, FOCUS_AREAS, MOTIVATIE_OPTIONS,
    AGE_MIN, AGE_MAX
)
from utils.validation import validate_focus_areas, validate_textarea_input
from utils.logger import setup_logging
from datetime import datetime

st.set_page_config(
    page_title="Actieplan | EcoMind AI",
    page_icon="📋",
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

# Read AI temperature from global settings (set in Instellingen page)
temp = st.session_state.get("global_temperature", 1.05)
st.markdown("## 📋 Persoonlijk Actieplan")
st.caption("Vul je profiel in — ontvang een plan dat echt bij jou past. Niet generisch, maar jouw situatie.")
st.divider()

# ─── FORM ───────────────────────────────────────────
with st.form("actieplan_form"):
    st.markdown("#### 👤 Jouw profiel")
    c1, c2 = st.columns(2)

    with c1:
        leeftijd = st.number_input("Leeftijd", min_value=AGE_MIN, max_value=AGE_MAX, value=17, step=1)
        transport = st.selectbox("Hoe verplaats je je meestal?", TRANSPORT_OPTIONS)
        voeding = st.selectbox("Wat eet je meestal?", VOEDING_OPTIONS)
        budget = st.selectbox("Budget voor duurzaamheid?", BUDGET_OPTIONS)

    with c2:
        energie = st.selectbox("Energieverbruik thuis?", ENERGIE_OPTIONS)
        woning = st.selectbox("Woonsituatie?", WONING_OPTIONS)
        locatie = st.selectbox("Waar woon je?", LOCATIE_OPTIONS)
        tijdsduur = st.selectbox("Hoeveel tijd kan je steken in duurzaamheid?", TIJD_OPTIONS)

    st.markdown("#### 🎯 Focus & motivatie")
    focus = st.multiselect(
        "Op welke gebieden wil je verbeteren? (kies 1–4)",
        FOCUS_AREAS,
        default=["Transport", "Voeding"],
    )

    motivatie = st.selectbox("Wat drijft jou het meest?", MOTIVATIE_OPTIONS)

    extra = st.text_area(
        "Vertel iets extra over jezelf (optioneel)",
        placeholder="bv. Ik heb geen rijbewijs, ik kook elke dag zelf, ik heb een moestuin...",
        height=75,
    )

    submitted = st.form_submit_button("🌿 Genereer mijn actieplan", use_container_width=True)

if submitted:
    # Validation
    is_valid, error_msg = validate_focus_areas(focus)
    if not is_valid:
        st.warning(error_msg)
        st.stop()
    
    is_valid_extra, error_extra = validate_textarea_input(extra, "Extra informatie")
    if not is_valid_extra:
        st.warning(error_extra)
        st.stop()
    
    logger.info(f"Action plan generated | age={leeftijd} | focus={focus}")

    focus_str = ", ".join(focus)
    extra_str = f"\n- Extra info: {extra.strip()}" if extra.strip() else ""

    prompt = f"""
Maak een hyperspecifiek persoonlijk duurzaamheidsactieplan voor:

PROFIEL:
- Leeftijd: {leeftijd} jaar
- Transport: {transport}
- Voeding: {voeding}
- Energie thuis: {energie}
- Woonsituatie: {woning}
- Woonomgeving: {locatie}
- Budget: {budget}
- Beschikbare tijd: {tijdsduur}
- Focusgebieden: {focus_str}
- Motivatie: {motivatie}{extra_str}

VERPLICHTE STRUCTUUR:
### 📅 Dagelijks
3 concrete acties met tijdstippen, namen van apps of producten

### 📆 Wekelijks
2 challenges, met dag van de week en duur

### ⚡ Doe dit vandaag nog
1 directe actie die binnen 10 minuten kan

### 🎯 Jouw #1 doel (30 dagen)
1 specifiek, meetbaar doel + hoe je het bijhoudt

Sluit af met een persoonlijke motiverende zin op basis van hun profiel.
Geen vage tips. Gebruik specifieke tijden, bedragen, apps, winkels.
"""

    with st.spinner("EcoMind AI maakt jouw persoonlijk plan..."):
        try:
            plan = ask_ai(prompt=prompt, mode="actieplan", temperature_override=temp)
        except Exception as e:
            st.error("❌ Er ging iets mis bij het genereren van het plan. Probeer het opnieuw.")
            logger.error(f"Plan generation error: {str(e)}")
            st.stop()

    st.success("✅ Jouw actieplan is klaar!")
    st.divider()
    st.markdown(plan)
    st.divider()

    # Save to database
    user_id = _get_guest_user_id()
    plan_data = {
        "leeftijd": leeftijd,
        "transport": transport,
        "voeding": voeding,
        "energie": energie,
        "woning": woning,
        "locatie": locatie,
        "focus": focus,
        "motivatie": motivatie,
        "plan": plan,
        "tijd": datetime.now().strftime("%H:%M"),
        "datum": datetime.now().strftime("%d/%m/%Y"),
    }
    save_action_plan_db_wrapper(user_id, plan_data)

    st.info("📈 Actieplan opgeslagen in je Dashboard.")
    col_d, _ = st.columns([1, 3])
    with col_d:
        if st.button("📈 Bekijk Dashboard →", use_container_width=True):
            st.switch_page("pages/4_Dashboard.py")