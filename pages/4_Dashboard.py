import streamlit as st
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.storage import delete_chat_message_db_wrapper, get_chat_history_db, get_impact_history_db_wrapper, get_action_plans_db_wrapper, _get_guest_user_id

st.set_page_config(
    page_title="Dashboard | EcoMind AI",
    page_icon="📈",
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

st.markdown("## 📈 Dashboard")
st.caption("Al je analyses en actieplannen op één plek. Zie je voortgang over tijd.")
st.divider()

user_id = _get_guest_user_id()
impact_hist = get_impact_history_db_wrapper(user_id)
plan_hist   = get_action_plans_db_wrapper(user_id)
chat_hist   = get_chat_history_db(user_id)

# ─── Metrics ─────────────────────────────────────────────
m1, m2, m3, m4 = st.columns(4)
m1.metric("📊 Impact analyses", len(impact_hist))
m2.metric("📋 Actieplannen", len(plan_hist))
m3.metric("💬 Chat berichten", len([m for m in chat_hist if m.get("role") == "user"]))
if impact_hist:
    gem = sum(i["score"] for i in impact_hist) / len(impact_hist)
    delta = None
    if len(impact_hist) >= 2:
        delta = round(impact_hist[-1]["score"] - impact_hist[-2]["score"], 1)
    m4.metric("🌿 Gem. eco score", f"{gem:.1f}/10", delta=f"{delta:+.1f}" if delta else None)
else:
    m4.metric("🌿 Gem. eco score", "—")

# ─── Tabs ─────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📊  Impact analyses", "📋  Actieplannen", "💡  Tips"])

# ════════════════════════════════════════════════════════
# TAB 1: Impact
# ════════════════════════════════════════════════════════
with tab1:
    if not impact_hist:
        st.info("Nog geen analyses. Ga naar **📊 Impact** om je eerste eco score te berekenen.")
        col_cta, _ = st.columns([1, 3])
        with col_cta:
            if st.button("📊 Doe Impact Analyse →", use_container_width=True):
                st.switch_page("pages/3_Impact.py")
    else:
        # Tijdlijn grafiek
        if len(impact_hist) > 1:
            try:
                import plotly.graph_objects as go

                scores  = [i["score"] for i in impact_hist]
                labels  = [f"#{idx+1} ({i.get('datum','?')})" for idx, i in enumerate(impact_hist)]
                kleuren = ["#16a34a" if s >= 7 else "#eab308" if s >= 5 else "#f59e0b" for s in scores]

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=labels, y=scores,
                    mode="lines+markers+text",
                    line=dict(color="#16a34a", width=3, shape="spline"),
                    marker=dict(size=12, color=kleuren,
                                line=dict(color="white", width=2.5)),
                    text=[str(s) for s in scores],
                    textposition="top center",
                    textfont=dict(size=13, color="#052e16", family="Inter"),
                    fill="tozeroy",
                    fillcolor="rgba(34,197,94,0.07)",
                    name="Eco score",
                ))
                fig.add_hline(y=7, line_dash="dot", line_color="#16a34a", line_width=1.5,
                              annotation_text="Duurzaamheidsdoel (7/10)",
                              annotation_font_color="#166534",
                              annotation_position="bottom right")
                fig.update_layout(
                    title=dict(text="Eco score over tijd", font=dict(size=16, family="Inter", color="#052e16")),
                    yaxis=dict(range=[0, 11], gridcolor="#f0fdf4", showgrid=True, zeroline=False,
                               title="Score", titlefont=dict(size=12)),
                    xaxis=dict(showgrid=False),
                    height=310, margin=dict(l=0, r=0, t=45, b=0),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter, sans-serif"),
                )
                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                st.caption("Installeer plotly voor grafieken: `pip install plotly`")

        # Categorie gemiddelden
        if impact_hist:
            try:
                import plotly.graph_objects as go
                cats = ["Transport", "Voeding", "Energie", "Afval"]
                emoji_map = {"Transport": "🚗", "Voeding": "🍽️", "Energie": "⚡", "Afval": "♻️"}
                gem_cats = []
                for c in cats:
                    vals = [i.get("categories", {}).get(c, 5) for i in impact_hist if "categories" in i]
                    gem_cats.append(round(sum(vals)/len(vals), 1) if vals else 5)

                kleuren_cat = ["#16a34a" if v >= 7 else "#eab308" if v >= 5 else "#f59e0b" for v in gem_cats]
                labels_cat  = [f"{emoji_map[c]} {c}" for c in cats]

                fig2 = go.Figure(go.Bar(
                    x=labels_cat, y=gem_cats,
                    marker=dict(color=kleuren_cat, line=dict(color="white", width=2)),
                    text=[f"<b>{v}/10</b>" for v in gem_cats],
                    textposition="outside",
                    textfont=dict(size=14),
                ))
                fig2.update_layout(
                    title=dict(text="Gemiddelde per categorie", font=dict(size=16, family="Inter", color="#052e16")),
                    yaxis=dict(range=[0, 12], gridcolor="#f0fdf4", showticklabels=False, zeroline=False),
                    xaxis=dict(showgrid=False, tickfont=dict(size=13)),
                    height=280, margin=dict(l=0, r=0, t=45, b=0),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter, sans-serif"),
                )
                st.plotly_chart(fig2, use_container_width=True)
            except ImportError:
                pass

        st.divider()
        st.markdown(f"**{len(impact_hist)} analyse(s) deze sessie**")

        for idx, item in enumerate(reversed(impact_hist), start=1):
            score = item["score"]
            emoji = "🟢" if score >= 8 else "🟡" if score >= 5 else "🔴"
            with st.expander(
                f"Analyse #{idx} — {emoji} {score}/10 — {item.get('datum','')} {item.get('tijd','')}",
                expanded=(idx == 1)
            ):
                col_l, col_r, col_delete = st.columns([3, 3, 1])
                with col_l:
                    st.write(f"🚗 **Transport:** {item['transport']}")
                    st.write(f"🍽️ **Voeding:** {item['voeding']}")
                with col_r:
                    st.write(f"⚡ **Energie:** {item['energie']}")
                    st.write(f"♻️ **Afval:** {item['afval']}")
                with col_delete:
                    if st.button("🗑️ Verwijder", key=f"delete_impact_{item.get('id','idx')}"):
                        from utils.storage import delete_impact_analysis_db_wrapper
                        delete_impact_analysis_db_wrapper(user_id, item['id'])
                        st.rerun()

                st.progress(score / 10)
                st.divider()
                st.markdown(item["uitleg"])

# ════════════════════════════════════════════════════════
# TAB 2: Actieplannen
# ════════════════════════════════════════════════════════
with tab2:
    if not plan_hist:
        st.info("Nog geen actieplannen. Ga naar **📋 Actieplan** om te starten.")
        col_cta, _ = st.columns([1, 3])
        with col_cta:
            if st.button("📋 Maak Actieplan →", use_container_width=True):
                st.switch_page("pages/2_Actieplan.py")
    else:
        st.write(f"**{len(plan_hist)} actieplan(nen) gegenereerd**")
        st.divider()
        for idx, item in enumerate(reversed(plan_hist), start=1):
            focus_str = ", ".join(item.get("focus", []))
            with st.expander(
                f"Plan #{idx} — {focus_str} — {item.get('datum','')} {item.get('tijd','')}",
                expanded=(idx == 1)
            ):
                col_l, col_r, col_delete = st.columns([3, 3, 1])
                with col_l:
                    st.write(f"👤 **Leeftijd:** {item['leeftijd']}")
                    st.write(f"🚗 **Transport:** {item['transport']}")
                    st.write(f"🍽️ **Voeding:** {item['voeding']}")
                with col_r:
                    st.write(f"⚡ **Energie:** {item['energie']}")
                    st.write(f"📍 **Locatie:** {item.get('locatie','?')}")
                    st.write(f"💡 **Motivatie:** {item.get('motivatie','?')}")
                with col_delete:
                    if st.button("🗑️ Verwijder", key=f"delete_plan_{item.get('id','idx')}"):
                        from utils.storage import delete_action_plan_db_wrapper
                        delete_action_plan_db_wrapper(user_id, item['id'])
                        st.rerun()
                st.divider()
                st.markdown(item["plan"])

# ════════════════════════════════════════════════════════
# TAB 3: Tips
# ════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 💡 Hoe haal je het meeste uit EcoMind AI?")
    t1, t2 = st.columns(2)
    with t1:
        with st.container(border=True):
            st.markdown("**🎯 Voor de Impact Analyse**")
            st.write("Doe meerdere analyses na veranderingen. Zo zie je in de tijdlijn exact wanneer jouw score steeg en door wat.")
        with st.container(border=True):
            st.markdown("**🔥 Probeer Eco Roast modus**")
            st.write("In de AI Chat → kies 'Eco Roast'. Eerlijk, grappig commentaar op je levensstijl. Soms effectiever dan saaie tips.")
    with t2:
        with st.container(border=True):
            st.markdown("**📋 Voor het Actieplan**")
            st.write("Vul het 'extra info' veld in met specifieke details over je situatie. Hoe meer context, hoe beter het plan.")
        with st.container(border=True):
            st.markdown("**⚡ Temperature instelling**")
            st.write("Zet temperature hoger (1.5+) voor creatievere antwoorden. Lager (0.4) voor meer precieze, feitelijke info.")