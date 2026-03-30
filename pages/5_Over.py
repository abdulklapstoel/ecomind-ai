import streamlit as st
from utils.styles import apply_styles
from utils.navbar import render_navbar

st.set_page_config(
    page_title="Over | EcoMind AI",
    page_icon="ℹ️",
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

with st.sidebar:
    st.divider()

st.markdown("## ℹ️ Over EcoMind AI")
st.caption("Het verhaal, de tech stack, en wat er nog komt.")
st.divider()

c1, c2 = st.columns([3, 2])

with c1:
    st.markdown("""
### 🌱 Wat is EcoMind AI?

EcoMind AI is een persoonlijke duurzaamheidscoach aangedreven door AI.
Het helpt je concreet en eerlijk om duurzamer te leven — niet met vage adviezen,
maar met een coach die luistert naar jóuw situatie.

**Wat kan je doen?**
- 💬 **AI Chat** — stel vragen, krijg eerlijke antwoorden over duurzaamheid
- 📋 **Actieplan** — ontvang een plan op maat van jouw profiel en situatie
- 📊 **Impact Analyse** — bereken je eco score met AI-uitleg en grafieken
- 📈 **Dashboard** — volg je voortgang en bekijk eerdere analyses

---

### 🤖 Hoe werkt de AI?

EcoMind AI gebruikt een geavanceerd taalmodel om te begrijpen wat jij nodig hebt.
Afhankelijk van wat je vraagt, past de AI zijn stijl aan:

- In **Chat** praat het zoals een coach — toegankelijk en persoonlijk
- In **Analyse** is het precies en feitelijk, met echte CO₂-cijfers
- In **Actieplan** is het concreet — met tijden, apps en specifieke stappen

**De AI spreekt elke taal** — schrijf in het Nederlands, Engels, of welke taal dan ook.
De AI detecteert automatisch je taal en antwoordt in dezelfde taal.

Je data wordt lokaal opgeslagen. De AI ziet alleen wat jij invult.

---

### 🔒 Privacy

- Geen account nodig om te starten
- Je analyses en chats blijven op dit apparaat
- Er worden geen persoonlijke gegevens gedeeld met derden
""")

with c2:
    with st.container(border=True):
        st.markdown("### 👤 Gemaakt door")
        st.markdown("""
**M.E**

Van *"ik snap niks van programmeren"*
naar een volledig werkende AI-webapp — als schoolproject.
        """)

    with st.container(border=True):
        st.markdown("### 🗺️ Wat komt er nog?")
        st.markdown("""
**✅ Nu beschikbaar**
- AI chat met geheugen
- Persoonlijk actieplan
- Impact analyse + grafieken
- Dashboard met tijdlijn
- PDF export

**🔜 Binnenkort**
- Online beschikbaar via de cloud
- GitHub open source

**🚀 Toekomst**
- Eigen account aanmaken
- Notificaties en herinneringen
- Mobiele app
        """)

st.divider()
st.caption("EcoMind AI • Professionele duurzaamheids coach • Powered by Groq + Llama 3.3 70B")