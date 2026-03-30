import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ═══════════════════════════════════════════════
   RESET & BASE
═══════════════════════════════════════════════ */
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* ═══════════════════════════════════════════════
   HIDE STREAMLIT CLUTTER
═══════════════════════════════════════════════ */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
[data-testid="stDeployButton"] { display: none; }

/* Verberg dubbele navigatie bovenaan */
[data-testid="stSidebarNavItems"] { display: none !important; }
section[data-testid="stSidebarNav"] { display: none !important; }
/* Ook verberg eventuele aanvullende sidebar controls die op refresh verschijnen */
[data-testid*="stSidebarNav"],
section[data-testid*="stSidebarNav"],
nav[data-testid*="stSidebarNav"],
[data-testid="stSidebarNavItemsContainer"] { display: none !important; }

/* ═══════════════════════════════════════════════
   SIDEBAR COLLAPSE/EXPAND BUTTONS
═══════════════════════════════════════════════ */
/* Open button (when sidebar is closed) */
[data-testid="collapsedControl"] {
    display: none !important;
    visibility: hidden !important;
    opacity: 0 !important;
}

/* Close button (when sidebar is open) */
[data-testid="stSidebarCollapseButton"] {
    display: none !important;
    visibility: hidden !important;
    opacity: 0 !important;
}
[data-testid="stSidebarCollapseButton"] button {
    background: #f0fdf4 !important;
    border: 1.5px solid #bbf7d0 !important;
    border-radius: 9px !important;
    color: #166534 !important;
    transition: all 0.25s cubic-bezier(0.4,0,0.2,1) !important;
    padding: 6px 8px !important;
    cursor: pointer !important;
}
[data-testid="stSidebarCollapseButton"] button:hover {
    background: #bbf7d0 !important;
    border-color: #16a34a !important;
    color: #052e16 !important;
    box-shadow: 0 4px 12px rgba(22,163,74,0.2) !important;
}
[data-testid="stSidebarCollapseButton"] svg {
    color: #166534 !important;
    fill: #166534 !important;
    width: 18px !important;
    height: 18px !important;
    stroke: #166534 !important;
}

/* ═══════════════════════════════════════════════
   SIDEBAR — Professioneel donkergroen
═══════════════════════════════════════════════ */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #052e16 0%, #166534 60%, #052e16 100%) !important;
    border-right: 1px solid #bbf7d0 !important;
}
[data-testid="stSidebar"] > div:first-child {
    background: transparent !important;
    padding-top: 0 !important;
}

/* Sidebar tekst */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #f0fdf4 !important;
}

/* Sidebar links */
[data-testid="stSidebar"] a {
    color: #bbf7d0 !important;
    text-decoration: none !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    padding: 6px 10px !important;
    border-radius: 8px !important;
    transition: all 0.18s ease !important;
    display: block !important;
}
[data-testid="stSidebar"] a:hover {
    color: #f0fdf4 !important;
    background: rgba(187,247,208,0.15) !important;
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:has([aria-current="page"]),
[data-testid="stSidebar"] a[aria-current="page"] {
    background: rgba(187,247,208,0.2) !important;
    color: #16a34a !important;
    font-weight: 600 !important;
}

/* Sidebar slider */
[data-testid="stSidebar"] [data-testid="stSlider"] label { color: #bbf7d0 !important; }
[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stTickBar"] { color: #16a34a !important; }
[data-testid="stSidebar"] .stSlider > div > div > div { background: #166534 !important; }
[data-testid="stSidebar"] .stSlider > div > div > div > div { background: #16a34a !important; }

/* Sidebar toggle */
[data-testid="stSidebar"] [data-testid="stToggle"] label { color: #bbf7d0 !important; }

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    border: none !important;
    border-top: 1px solid rgba(187,247,208,0.15) !important;
    margin: 12px 0 !important;
}

/* ═══════════════════════════════════════════════
   MAIN CONTENT
═══════════════════════════════════════════════ */
.main .block-container {
    padding: 1.75rem 3rem 4rem !important;
    max-width: 1200px !important;
}

/* ═══════════════════════════════════════════════
   TYPOGRAPHY
═══════════════════════════════════════════════ */
h1, h2, h3 { color: #052e16 !important; font-weight: 800 !important; }
h1 { font-size: 2rem !important; letter-spacing: -0.03em !important; }
h2 { font-size: 1.55rem !important; letter-spacing: -0.02em !important; }
h3 { font-size: 1.15rem !important; }
p { color: #334155 !important; line-height: 1.7 !important; }

small, .stCaption { color: #6b7280 !important; font-size: 13px !important; }

/* ═══════════════════════════════════════════════
   BUTTONS
═══════════════════════════════════════════════ */
.stButton > button {
    background: #16a34a !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 0.5rem 1.25rem !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    letter-spacing: -0.01em !important;
}
.stButton > button:hover {
    background: #15803d !important;
    color: white !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(22,163,74,0.28) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
    box-shadow: none !important;
}

/* Primary / form submit */
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #16a34a 0%, #15803d 100%) !important;
    color: white !important;
    border: none !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em !important;
    box-shadow: 0 4px 15px rgba(22,163,74,0.35) !important;
}
[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(135deg, #15803d 0%, #166534 100%) !important;
    color: white !important;
    box-shadow: 0 8px 25px rgba(22,163,74,0.45) !important;
}

/* ═══════════════════════════════════════════════
   DANGER BUTTONS
═══════════════════════════════════════════════ */
.btn-danger > button {
    background: transparent !important;
    color: #991b1b !important;
    border: 1px solid #fecaca !important;
}
.btn-danger > button:hover {
    background: #fef2f2 !important;
    border-color: #f87171 !important;
}
.stSelectbox [data-baseweb="select"] > div,
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea > div > div > textarea {
    border: 1.5px solid #bbf7d0 !important;
    border-radius: 9px !important;
    background: #f0fdf4 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    color: #111827 !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #16a34a !important;
    box-shadow: 0 0 0 3px rgba(22,163,74,0.12) !important;
    outline: none !important;
}

/* ═══════════════════════════════════════════════
   METRIC CARDS
═══════════════════════════════════════════════ */
[data-testid="stMetric"] {
    background: #f0fdf4 !important;
    border: 1px solid #bbf7d0 !important;
    border-radius: 14px !important;
    padding: 1.1rem 1.3rem !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
    transition: box-shadow 0.2s ease !important;
}
[data-testid="stMetric"]:hover {
    box-shadow: 0 6px 20px rgba(22,163,74,0.12) !important;
}
[data-testid="stMetricValue"] {
    color: #166534 !important;
    font-size: 1.65rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.04em !important;
}
[data-testid="stMetricLabel"] {
    color: #6b7280 !important;
    font-size: 11.5px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
}

/* ═══════════════════════════════════════════════
   CONTAINERS / CARDS
═══════════════════════════════════════════════ */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px !important;
    border: 1px solid #e9fdf2 !important;
    background: white !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.04) !important;
    transition: all 0.25s cubic-bezier(0.4,0,0.2,1) !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 0 8px 30px rgba(22,163,74,0.14) !important;
    transform: translateY(-3px) !important;
    border-color: #bbf7d0 !important;
}

/* ═══════════════════════════════════════════════
   PROGRESS BAR
═══════════════════════════════════════════════ */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #22c55e, #4ade80) !important;
    border-radius: 6px !important;
}
.stProgress > div > div {
    background: #f0fdf4 !important;
    border-radius: 6px !important;
}

/* ═══════════════════════════════════════════════
   TABS
═══════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    gap: 0 !important;
    background: #f0fdf4 !important;
    border-radius: 12px !important;
    padding: 4px !important;
    border: none !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 9px !important;
    padding: 0.5rem 1.35rem !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    color: #6b7280 !important;
    background: transparent !important;
    border: none !important;
    transition: all 0.2s ease !important;
}
.stTabs [aria-selected="true"] {
    background: white !important;
    color: #15803d !important;
    font-weight: 700 !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08) !important;
}

/* ═══════════════════════════════════════════════
   EXPANDER
═══════════════════════════════════════════════ */
details {
    border: 1px solid #d1fae5 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    margin-bottom: 8px !important;
    background: white !important;
}
details summary {
    background: #f0fdf4 !important;
    padding: 0.8rem 1rem !important;
    font-weight: 600 !important;
    color: #166534 !important;
    cursor: pointer !important;
    font-size: 14px !important;
}
details[open] summary { border-bottom: 1px solid #d1fae5 !important; }

/* ═══════════════════════════════════════════════
   ALERTS
═══════════════════════════════════════════════ */
.stAlert {
    border-radius: 12px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
}
[data-testid="stAlert"][kind="info"] {
    background: #eff6ff !important;
    border: 1px solid #bfdbfe !important;
    color: #1e40af !important;
}
[data-testid="stAlert"][kind="success"] {
    background: #f0fdf4 !important;
    border: 1px solid #bbf7d0 !important;
    color: #166534 !important;
}
[data-testid="stAlert"][kind="warning"] {
    background: #fffbeb !important;
    border: 1px solid #fde68a !important;
    color: #92400e !important;
}
[data-testid="stAlert"][kind="error"] {
    background: #fef2f2 !important;
    border: 1px solid #fecaca !important;
    color: #991b1b !important;
}

/* ═══════════════════════════════════════════════
   CHAT
═══════════════════════════════════════════════ */
[data-testid="stChatInput"] > div {
    border: 2px solid #d1fae5 !important;
    border-radius: 16px !important;
    background: white !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}
[data-testid="stChatInput"] > div:focus-within {
    border-color: #22c55e !important;
    box-shadow: 0 0 0 4px rgba(34,197,94,0.1) !important;
}
[data-testid="stChatInput"] textarea {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px !important;
}

/* User chat bubble */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: #f0fdf4 !important;
    border-radius: 16px !important;
    border: 1px solid #d1fae5 !important;
    padding: 1rem !important;
    margin: 6px 0 !important;
}

/* Assistant chat bubble */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    background: white !important;
    border-radius: 16px !important;
    border: 1px solid #e5e7eb !important;
    padding: 1rem !important;
    margin: 6px 0 !important;
    box-shadow: 0 2px 10px rgba(0,0,0,0.04) !important;
}

/* ═══════════════════════════════════════════════
   DIVIDER
═══════════════════════════════════════════════ */
hr {
    border: none !important;
    border-top: 1px solid #e9fdf2 !important;
    margin: 1.5rem 0 !important;
}

/* ═══════════════════════════════════════════════
   MULTISELECT TAGS
═══════════════════════════════════════════════ */
[data-baseweb="tag"] {
    background: #dcfce7 !important;
    border-radius: 6px !important;
    border: 1px solid #86efac !important;
}
[data-baseweb="tag"] span { color: #166534 !important; font-weight: 600 !important; }

/* ═══════════════════════════════════════════════
   CUSTOM HTML CLASSES
═══════════════════════════════════════════════ */

/* Navbar brand */
.nav-brand {
    padding: 2rem 1rem 1.5rem;
    border-bottom: 1px solid rgba(74,222,128,0.15);
    margin-bottom: 0.75rem;
}
.nav-brand-title {
    font-size: 14px;
    font-weight: 800;
    color: white;
    letter-spacing: -0.03em;
}
.nav-brand-sub {
    font-size: 9px;
    color: #6ee7b7;
    margin-top: 3px;
    font-weight: 500;
}

/* Hero section */
.hero-title {
    font-size: clamp(2.2rem, 4vw, 3.2rem);
    font-weight: 900;
    color: #052e16;
    line-height: 1.1;
    letter-spacing: -0.04em;
    margin-bottom: 1rem;
}
.hero-title span { color: #d97706; }
.hero-sub {
    font-size: 1.1rem;
    color: #374151;
    line-height: 1.65;
    margin-bottom: 2rem;
    max-width: 560px;
    font-weight: 400;
}

/* Section heading */
.section-heading {
    font-size: 1.35rem;
    font-weight: 800;
    color: #052e16;
    letter-spacing: -0.03em;
    margin-bottom: 0.25rem;
}
.section-sub {
    font-size: 14px;
    color: #6b7280;
    margin-bottom: 1.25rem;
}

/* Timestamp */
.timestamp {
    font-size: 11px;
    color: #9ca3af;
    margin-top: 5px;
    font-weight: 500;
}

/* Score badge */
.score-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 18px;
    border-radius: 50px;
    font-size: 18px;
    font-weight: 800;
    margin: 0.5rem 0;
}
.score-great { background: #f0fdf4; color: #166534; border: 2px solid #bbf7d0; }
.score-good  { background: #fffbeb; color: #92400e; border: 2px solid #fbbf24; }
.score-low   { background: #fef2f2; color: #991b1b; border: 2px solid #fecaca; }

/* Sidebar nav label */
.sidebar-nav-label {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #4ade80 !important;
    padding: 0 10px;
    margin: 8px 0 4px;
    display: block;
}
</style>
"""

def apply_styles():
    st.markdown(CSS, unsafe_allow_html=True)