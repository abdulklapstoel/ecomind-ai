import streamlit as st


def render_navbar():
    """
    Render navigation in sidebar. 
    Let Streamlit's native collapse/expand buttons handle sidebar visibility.
    """
    with st.sidebar:
        st.markdown("""
        <div class="nav-brand" style="display:flex; align-items:center; gap:8px;">
            <img src="https://i.postimg.cc/768FrCwm/thomas-more.png" alt="Logo" width="48" height="48" style="border-radius:8px; object-fit:cover; box-shadow: 0 2px 4px rgba(0,0,0,0.14);" />
            <div>
                <div class="nav-brand-title">EcoMind AI</div>
                <div class="nav-brand-sub">Jouw duurzaamheids AI coach</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # Navigation links - using st.page_link for proper navigation
        st.page_link("app.py",               label="🏠  Home")
        st.page_link("pages/1_Chat.py",      label="💬  AI Chat")
        st.page_link("pages/2_Actieplan.py", label="📋  Actieplan")
        st.page_link("pages/3_Impact.py",    label="📊  Impact")
        st.page_link("pages/4_Dashboard.py", label="📈  Dashboard")
        st.page_link("pages/6_Exports.py",   label="📥  Exports")
        
        st.divider()
        st.markdown("##### Meer", help="Extra functies")
        st.page_link("pages/7_Voortgang.py", label="📊  Voortgang")
        st.page_link("pages/8_Instellingen.py", label="⚙️   Instellingen")
        st.page_link("pages/5_Over.py",      label="ℹ️   Over")

        st.divider()

