"""
Voortgang & Statistieken Page
Track your sustainability progress over time with detailed analytics.
"""

import streamlit as st
from utils.styles import apply_styles
from utils.navbar import render_navbar
from utils.storage import get_impact_history_db_wrapper, get_action_plans_db_wrapper, _get_guest_user_id
from utils.logger import setup_logging
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Voortgang | EcoMind AI",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": None,
    },)

apply_styles()
render_navbar()
logger = setup_logging(__name__)

with st.sidebar:
    st.divider()

st.markdown("## 📈 Jouw Duurzaamheids Voortgang")
st.caption("Bekijk je verbetering over tijd — van analyses tot actieplannen.")
st.divider()

# Get user data
user_id = _get_guest_user_id()
impact_history = get_impact_history_db_wrapper(user_id)
action_plans = get_action_plans_db_wrapper(user_id)

# ─── OVERVIEW METRICS ──────────────────────────────────────
if impact_history:
    # Calculate metrics
    total_analyses = len(impact_history)
    avg_score = sum(item['score'] for item in impact_history) / total_analyses
    best_score = max(item['score'] for item in impact_history)
    latest_score = impact_history[0]['score'] if impact_history else 0

    # Calculate improvement (if more than one analysis)
    improvement = 0
    if total_analyses > 1:
        first_score = impact_history[-1]['score']
        improvement = latest_score - first_score

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📊 Analyses", total_analyses)
    with col2:
        st.metric("🌱 Gemiddelde Score", f"{avg_score:.1f}/10")
    with col3:
        st.metric("🏆 Beste Score", f"{best_score}/10")
    with col4:
        delta = f"{improvement:+.1f}" if improvement != 0 else None
        st.metric("📈 Verbetering", f"{latest_score}/10", delta=delta)

    st.divider()

    # ─── PROGRESS CHART ──────────────────────────────────────
    st.markdown("### 📊 Score Ontwikkeling")

    if len(impact_history) > 1:
        try:
            import plotly.graph_objects as go

            # Prepare data
            dates = []
            scores = []
            for item in reversed(impact_history):  # Oldest to newest
                date_str = f"{item['datum']} {item.get('tijd', '00:00')}"
                try:
                    # Try to parse date
                    date_obj = datetime.strptime(date_str, "%d/%m/%Y %H:%M")
                    dates.append(date_obj)
                    scores.append(item['score'])
                except:
                    continue

            if dates and scores:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=dates, y=scores,
                    mode='lines+markers',
                    line=dict(color='#16a34a', width=3),
                    marker=dict(size=8, color='#16a34a'),
                    name='Eco Score'
                ))

                fig.add_hline(y=7, line_dash="dot", line_color="#16a34a",
                             annotation_text="Duurzaamheidsdoel",
                             annotation_position="bottom right")

                fig.update_layout(
                    title="Jouw Eco Score Over Tijd",
                    xaxis_title="Datum",
                    yaxis_title="Score (/10)",
                    yaxis_range=[0, 11],
                    height=400,
                    showlegend=False
                )

                st.plotly_chart(fig, use_container_width=True)
        except ImportError:
            st.warning("⚠️ Installeer plotly voor voortgangsgrafieken: `pip install plotly`")
    else:
        st.info("💡 Doe meerdere analyses om je voortgang te zien!")

    # ─── CATEGORY BREAKDOWN ──────────────────────────────────
    st.markdown("### 📋 Categorie Verbetering")

    if impact_history:
        # Get latest analysis for category scores
        latest = impact_history[0]
        categories = latest.get('cat', {})

        if categories:
            cat_names = ['Transport', 'Voeding', 'Energie', 'Afval']
            cat_scores = [categories.get(cat, 5) for cat in cat_names]

            try:
                import plotly.graph_objects as go

                fig = go.Figure(go.Bar(
                    x=cat_names,
                    y=cat_scores,
                    marker_color=['#16a34a' if s >= 7 else '#eab308' if s >= 5 else '#f59e0b' for s in cat_scores],
                    text=[f"{s}/10" for s in cat_scores],
                    textposition='auto',
                ))

                fig.update_layout(
                    title="Laatste Analyse - Per Categorie",
                    yaxis_range=[0, 11],
                    height=300
                )

                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                # Fallback to simple display
                for cat, score in zip(cat_names, cat_scores):
                    emoji = "🟢" if score >= 8 else "🟡" if score >= 5 else "🔴"
                    st.write(f"{emoji} **{cat}:** {score}/10")

else:
    st.info("💡 Je hebt nog geen impact analyses gedaan. Ga naar de 'Impact Analyse' pagina om te beginnen!")

# ─── ACTION PLANS SUMMARY ──────────────────────────────────
st.divider()
st.markdown("### 📋 Actieplannen Overzicht")

if action_plans:
    total_plans = len(action_plans)

    # Group by focus areas
    focus_counts = {}
    for plan in action_plans:
        for focus in plan.get('focus', []):
            focus_counts[focus] = focus_counts.get(focus, 0) + 1

    col1, col2 = st.columns(2)

    with col1:
        st.metric("📋 Totaal Plannen", total_plans)

    with col2:
        most_common = max(focus_counts.items(), key=lambda x: x[1]) if focus_counts else ("Geen", 0)
        st.metric("🎯 Meest Voorkomende Focus", f"{most_common[0]} ({most_common[1]})")

    if focus_counts:
        st.markdown("#### Focus Gebieden")
        for focus, count in sorted(focus_counts.items(), key=lambda x: x[1], reverse=True):
            st.write(f"• **{focus}:** {count} plan(nen)")

else:
    st.info("💡 Je hebt nog geen actieplannen gemaakt. Ga naar de 'Actieplan' pagina!")

# ─── GOALS & MILESTONES ────────────────────────────────────
st.divider()
st.markdown("### 🎯 Doelen & Mijlpalen")

if impact_history:
    current_score = impact_history[0]['score']

    # Define goals
    goals = [
        (5, "Basis duurzaamheid bereikt"),
        (7, "Goede duurzaamheid - boven gemiddelde"),
        (8, "Uitstekende duurzaamheid"),
        (9, "Bijna perfect - voorbeeld voor anderen"),
        (10, "Perfecte duurzaamheid - inspiratiebron")
    ]

    next_goal = None
    for threshold, description in goals:
        if current_score < threshold:
            next_goal = (threshold, description)
            break

    if next_goal:
        threshold, description = next_goal
        points_needed = threshold - current_score

        st.success(f"🎯 **Volgende Doel:** {description} ({threshold}/10)")
        st.write(f"Je bent nog **{points_needed:.1f} punten** verwijderd van dit doel!")

        # Progress bar
        progress = current_score / threshold
        st.progress(progress)

        st.info("💡 **Tips om je doel te bereiken:**")
        st.write("• Doe regelmatig nieuwe impact analyses")
        st.write("• Volg je actieplannen op")
        st.write("• Focus op je zwakste categorieën")
    else:
        st.success("🎉 **Gefeliciteerd!** Je hebt alle doelen bereikt!")
        st.balloons()

else:
    st.info("💡 Stel doelen door je eerste impact analyse te doen!")

st.divider()
st.caption("📈 Jouw voortgang wordt automatisch bijgewerkt bij elke nieuwe analyse of actieplan.")
