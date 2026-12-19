
import streamlit as st
import pandas as pd
import joblib
import os
import base64
from datetime import datetime
from db import init_mysql_db, save_prediction_to_mysql, load_predictions_from_mysql

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="InsuraAI | Insurance Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

MODEL_PATH = "insurance_model.pkl"
METRICS_PATH = "model_metrics.csv"

# ---------------- LOAD MODEL & METRICS ----------------
@st.cache_resource
def load_model():
    if not os.path.exists(MODEL_PATH):
        return None
    return joblib.load(MODEL_PATH)

@st.cache_data
def load_best_model_info():
    if os.path.exists(METRICS_PATH):
        df = pd.read_csv(METRICS_PATH)
        if not df.empty and "R2 Score" in df.columns:
            best_row = df.loc[df["R2 Score"].idxmax()]
            return str(best_row["Model"]), f"R² {best_row['R2 Score'] * 100:.1f}%"
    return "Gradient Boosting", "R² 87.9%"

model = load_model()
best_model_name, best_model_score = load_best_model_info()

mysql_connected = init_mysql_db()

# ---------------- SESSION HISTORY ----------------
if "history" not in st.session_state:
    st.session_state.history = load_predictions_from_mysql() if mysql_connected else []

# ---------------- PREMIUM CSS ----------------
def get_bg_base64(path="bg.jpg"):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

bg_b64 = get_bg_base64()
bg_css = (
    f'linear-gradient(rgba(2, 8, 20, 0.32), rgba(2, 8, 20, 0.45)), url("data:image/jpeg;base64,{bg_b64}") center/cover no-repeat fixed'
    if bg_b64
    else 'linear-gradient(135deg, #020814, #061529 50%, #030c1a)'
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

:root {
    --cyan: #38d9f5;
    --teal: #36e0c0;
    --violet: #8b5cf6;
    --white: #edf8ff;
    --muted: #9bb4c9;
}

.stApp {
    background: __BG_CSS__;
    background-attachment: fixed;
    font-family: 'Outfit', sans-serif;
}

/* Subtle futuristic grid */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        linear-gradient(rgba(56, 217, 245, 0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(56, 217, 245, 0.04) 1px, transparent 1px);
    background-size: 44px 44px;
    mask-image: linear-gradient(to bottom, black, transparent 90%);
}

/* Floating glowing particles */
.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        radial-gradient(2px 2px at 12% 24%, rgba(255,255,255,0.75), transparent),
        radial-gradient(2.5px 2.5px at 28% 68%, rgba(56,217,245,0.85), transparent),
        radial-gradient(1.5px 1.5px at 45% 18%, rgba(255,255,255,0.65), transparent),
        radial-gradient(3px 3px at 62% 78%, rgba(54,224,192,0.75), transparent),
        radial-gradient(2px 2px at 78% 32%, rgba(139,92,246,0.8), transparent),
        radial-gradient(2px 2px at 88% 62%, rgba(56,217,245,0.7), transparent),
        radial-gradient(1.5px 1.5px at 35% 88%, rgba(255,255,255,0.6), transparent),
        radial-gradient(2.5px 2.5px at 72% 12%, rgba(56,217,245,0.8), transparent);
    background-size: 100% 100%;
    animation: particleFloat 12s ease-in-out infinite alternate;
    opacity: 0.75;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
    padding-top: 2rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background: rgba(4, 14, 28, 0.78);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border-right: 1px solid rgba(56, 217, 245, 0.22);
    box-shadow: 4px 0 30px rgba(0, 0, 0, 0.35);
}

[data-testid="stSidebar"] * {
    color: #eaf7ff;
}

h1, h2, h3, p, label {
    font-family: 'Outfit', sans-serif !important;
}

h1 {
    color: #f2fbff !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #dff6ff !important;
}

p, label, .stMarkdown {
    color: #c1d5e5;
}

.hero {
    position: relative;
    overflow: hidden;
    padding: 40px;
    border-radius: 26px;
    background: linear-gradient(135deg,
        rgba(14, 48, 82, 0.65),
        rgba(18, 28, 58, 0.72));
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(56, 217, 245, 0.38);
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4),
                0 0 35px rgba(56, 217, 245, 0.12),
                inset 0 1px 0 rgba(255, 255, 255, 0.15);
    margin-bottom: 28px;
    animation: fadeInUp 0.75s cubic-bezier(0.16, 1, 0.3, 1);
}

.hero::after {
    content: "";
    position: absolute;
    top: -50%;
    left: -60%;
    width: 45%;
    height: 200%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.08), transparent);
    transform: rotate(25deg);
    animation: shimmerSweep 6s ease-in-out infinite;
    pointer-events: none;
}

.hero-tag {
    color: #43e2e9;
    font-size: 13px;
    letter-spacing: 3px;
    font-weight: 700;
    text-shadow: 0 0 12px rgba(67, 226, 233, 0.5);
}

.hero-title {
    font-size: 44px;
    font-weight: 800;
    background: linear-gradient(90deg, #ffffff, #a5f3fc, #c4b5fd);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.15;
    margin: 12px 0;
}

.hero-desc {
    color: #c2daec;
    font-size: 16px;
    line-height: 1.7;
}

.metric-card {
    position: relative;
    padding: 24px;
    min-height: 140px;
    border-radius: 20px;
    background: linear-gradient(145deg,
        rgba(16, 46, 76, 0.58),
        rgba(9, 24, 46, 0.72));
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(56, 217, 245, 0.24);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.28),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
    transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
    animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}

.metric-card:hover {
    transform: translateY(-8px) scale(1.015);
    border-color: rgba(56, 217, 245, 0.8);
    box-shadow: 0 20px 42px rgba(0, 200, 240, 0.22),
                0 0 24px rgba(139, 92, 246, 0.18),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.metric-label {
    font-size: 13px;
    color: #9db9cf;
    margin-bottom: 10px;
    letter-spacing: 0.4px;
}

.metric-value {
    color: #ffffff;
    font-size: 30px;
    font-weight: 800;
    text-shadow: 0 0 18px rgba(56, 217, 245, 0.25);
}

.metric-icon {
    display: inline-block;
    font-size: 26px;
    margin-bottom: 8px;
    animation: floatIcon 3.5s ease-in-out infinite;
}

.result-card {
    padding: 36px;
    border-radius: 24px;
    text-align: center;
    background: linear-gradient(135deg,
        rgba(0, 145, 180, 0.32),
        rgba(18, 36, 72, 0.78));
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(54, 224, 192, 0.6);
    box-shadow: 0 0 45px rgba(0, 210, 200, 0.18),
                inset 0 1px 0 rgba(255, 255, 255, 0.18);
    animation: fadeInUp 0.65s cubic-bezier(0.16, 1, 0.3, 1), pulseGlow 3.5s ease-in-out infinite;
}

.result-label {
    color: #9feee5;
    letter-spacing: 2.5px;
    font-size: 13px;
    font-weight: 700;
}

.result-value {
    color: #ffffff;
    font-size: 48px;
    font-weight: 800;
    margin: 12px 0;
    text-shadow: 0 0 25px rgba(54, 224, 192, 0.45);
}

.section-title {
    color: #ffffff;
    font-size: 23px;
    font-weight: 700;
    margin: 24px 0 14px 0;
    letter-spacing: 0.3px;
}

.stButton > button {
    background: linear-gradient(90deg, #00d9ff, #3b82f6, #8b35ff);
    background-size: 200% auto;
    color: #ffffff !important;
    font-weight: 800;
    border: none;
    border-radius: 13px;
    padding: 12px 24px;
    box-shadow: 0 6px 24px rgba(0, 217, 255, 0.35), 0 0 18px rgba(139, 53, 255, 0.25);
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.stButton > button:hover {
    background-position: right center;
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 10px 30px rgba(56, 217, 245, 0.45);
}

.stTextInput input, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background: rgba(8, 25, 45, 0.78) !important;
    backdrop-filter: blur(10px);
    color: white !important;
    border: 1px solid rgba(56, 217, 245, 0.22) !important;
    border-radius: 11px !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
}

.stTextInput input:focus, .stNumberInput input:focus {
    border-color: rgba(56, 217, 245, 0.8) !important;
    box-shadow: 0 0 16px rgba(56, 217, 245, 0.3) !important;
}

div[data-testid="stMetric"] {
    background: rgba(15, 44, 72, 0.6);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(56, 217, 245, 0.22);
    padding: 18px;
    border-radius: 16px;
    transition: transform 0.3s ease, border-color 0.3s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: rgba(56, 217, 245, 0.55);
}

hr {
    border-color: rgba(100, 180, 220, 0.18);
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(18px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes auroraShift {
    0% { background-position: 0% 50%; }
    100% { background-position: 100% 50%; }
}

@keyframes particleFloat {
    0% { transform: translateY(0px) translateX(0px); }
    100% { transform: translateY(-16px) translateX(8px); }
}

@keyframes shimmerSweep {
    0% { left: -60%; }
    50%, 100% { left: 130%; }
}

@keyframes floatIcon {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 35px rgba(0, 210, 200, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.18); }
    50% { box-shadow: 0 0 55px rgba(56, 217, 245, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.25); }
}

footer {visibility: hidden;}
#MainMenu {visibility: hidden;}
</style>
""".replace("__BG_CSS__", bg_css), unsafe_allow_html=True)

# ---------------- CUSTOM 3D SVG ASSETS ----------------
SHIELD_LOGO_SVG = """
<svg width="56" height="56" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="filter:drop-shadow(0 0 12px rgba(0,217,255,0.65));">
  <defs>
    <linearGradient id="shieldGrad" x1="8" y1="6" x2="56" y2="58" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38d9f5"/>
      <stop offset="50%" stop-color="#087bff"/>
      <stop offset="100%" stop-color="#8b35ff"/>
    </linearGradient>
    <linearGradient id="glassInner" x1="16" y1="12" x2="48" y2="52" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="rgba(255,255,255,0.35)"/>
      <stop offset="100%" stop-color="rgba(56,217,245,0.08)"/>
    </linearGradient>
  </defs>
  <path d="M32 5L10 14V30C10 44.5 19.4 55.8 32 59C44.6 55.8 54 44.5 54 30V14L32 5Z" fill="url(#shieldGrad)" fill-opacity="0.28" stroke="url(#shieldGrad)" stroke-width="2.5"/>
  <path d="M32 10L15 17V30C15 41.5 22.3 50.6 32 53.5C41.7 50.6 49 41.5 49 30V17L32 10Z" fill="url(#glassInner)" stroke="rgba(165,243,252,0.5)" stroke-width="1"/>
  <rect x="28.5" y="21" width="7" height="20" rx="2" fill="#e0f7ff"/>
  <rect x="22" y="27.5" width="20" height="7" rx="2" fill="#e0f7ff"/>
</svg>
"""

ECG_HEART_SVG = """
<div style="text-align:center; margin-top:12px; padding:12px; border-radius:16px;
            background:rgba(8,28,54,0.55); border:1px solid rgba(0,217,255,0.22);">
  <svg width="100%" height="52" viewBox="0 0 200 52" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M0 28 H55 L65 14 L75 42 L85 8 L95 46 L105 28 H200"
          stroke="#00d9ff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"
          style="filter:drop-shadow(0 0 6px #00d9ff);"/>
  </svg>
  <div style="font-size:11px; color:#7dd3fc; letter-spacing:1.2px; margin-top:2px;">HOLOGRAPHIC AI CORE</div>
</div>
"""

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown(
        f'<div style="display:flex; align-items:center; gap:12px; padding:6px 0;">{SHIELD_LOGO_SVG.strip()}'
        '<div><div style="font-size:22px; font-weight:800; color:#ffffff; line-height:1.1;">Insura<span style="color:#00d9ff;">AI</span></div>'
        '<div style="font-size:10px; letter-spacing:1.5px; color:#93c5fd; font-weight:600;">INSURANCE INTELLIGENCE PLATFORM</div></div></div>',
        unsafe_allow_html=True
    )
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Cost Prediction",
            "Prediction History",
            "Model Performance",
            "About Project"
        ]
    )

    st.divider()
    st.caption("AI-POWERED INSURANCE ANALYTICS")
    st.caption("🐍 Built with Python & Machine Learning")
    st.markdown(ECG_HEART_SVG, unsafe_allow_html=True)

# ---------------- REUSABLE HERO ----------------
def hero(tag, title, description):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-tag">{tag}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-desc">{description}</div>
    </div>
    """, unsafe_allow_html=True)

def metric_card(icon, label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    # Top status bar
    st.markdown("""
    <div style="display:flex; justify-content:flex-end; align-items:center; margin-bottom:14px;">
        <div style="display:inline-flex; align-items:center; gap:8px; padding:6px 14px; border-radius:999px;
                    background:rgba(16,185,129,0.14); border:1px solid rgba(16,185,129,0.45);
                    color:#6ee7b7; font-size:13px; font-weight:600;">
            <span style="width:8px; height:8px; border-radius:50%; background:#10b981;
                         box-shadow:0 0 10px #10b981; display:inline-block;"></span>
            System Online
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Hero Banner matching mockup
    hero_ecg = (
        '<svg width="240" height="34" viewBox="0 0 240 34" fill="none" xmlns="http://www.w3.org/2000/svg" style="margin-top:14px;">'
        '<path d="M0 18 H68 L78 8 L88 28 L98 4 L108 31 L118 18 H240" stroke="#00d9ff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 0 6px #00d9ff);"/>'
        '</svg>'
    )
    hero_3d_shield = (
        '<svg width="190" height="175" viewBox="0 0 200 185" fill="none" xmlns="http://www.w3.org/2000/svg" style="filter:drop-shadow(0 0 18px rgba(0,217,255,0.45)); animation:floatIcon 4s ease-in-out infinite;">'
        '<defs>'
        '<linearGradient id="hShield" x1="55" y1="15" x2="145" y2="140" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#38d9f5"/><stop offset="55%" stop-color="#087bff"/><stop offset="100%" stop-color="#8b35ff"/>'
        '</linearGradient>'
        '<radialGradient id="hPlat" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#00d9ff" stop-opacity="0.55"/><stop offset="100%" stop-color="#087bff" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
        '<ellipse cx="100" cy="156" rx="74" ry="18" fill="url(#hPlat)" stroke="#00d9ff" stroke-opacity="0.6" stroke-width="1.5"/>'
        '<ellipse cx="100" cy="156" rx="52" ry="11" fill="none" stroke="#38d9f5" stroke-opacity="0.45" stroke-width="1"/>'
        '<path d="M100 18L52 38V74C52 108 72.5 135 100 144C127.5 135 148 108 148 74V38L100 18Z" fill="url(#hShield)" fill-opacity="0.28" stroke="url(#hShield)" stroke-width="3"/>'
        '<path d="M100 28L62 44V74C62 102 78.5 124.5 100 132.5C121.5 124.5 138 102 138 74V44L100 28Z" fill="rgba(255,255,255,0.12)" stroke="rgba(165,243,252,0.6)" stroke-width="1.2"/>'
        '<rect x="92" y="54" width="16" height="46" rx="4" fill="#e0f7ff"/>'
        '<rect x="77" y="69" width="46" height="16" rx="4" fill="#e0f7ff"/>'
        '<path d="M44 52 C28 72, 34 114, 62 126 C88 138, 134 128, 152 100" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round" fill="none"/>'
        '<circle cx="44" cy="48" r="5" fill="#38d9f5"/><circle cx="154" cy="96" r="7" fill="#087bff" stroke="#a5f3fc" stroke-width="2"/>'
        '<circle cx="28" cy="70" r="2.5" fill="#ffffff"/><circle cx="172" cy="52" r="2.5" fill="#38d9f5"/><circle cx="164" cy="128" r="2" fill="#8b35ff"/>'
        '</svg>'
    )
    st.markdown(
        '<div class="hero" style="display:flex; justify-content:space-between; align-items:center; gap:24px; flex-wrap:wrap;">'
        '<div style="flex:1; min-width:280px;">'
        '<div class="hero-tag">SMART COST ESTIMATION</div>'
        '<div class="hero-title">Medical Insurance <span style="color:#38d9f5; -webkit-text-fill-color:#38d9f5;">Prediction</span></div>'
        '<div class="hero-desc">Enter the customer details below to estimate medical insurance charges.</div>'
        f'{hero_ecg}'
        '</div>'
        f'<div style="display:flex; align-items:center; justify-content:center; min-width:190px;">{hero_3d_shield}</div>'
        '</div>',
        unsafe_allow_html=True
    )

    total_predictions = len(st.session_state.history)
    if total_predictions > 0:
        avg_pred = sum(item.get("Predicted Cost ($)", 0) for item in st.session_state.history) / total_predictions
    else:
        avg_pred = 0.0

    # 4 KPI Cards (horizontal layout with mini bar-chart accent)
    mini_bars = (
        '<div style="display:flex; align-items:flex-end; gap:3px; height:32px;">'
        '<span style="width:4px; height:10px; background:#087bff; border-radius:2px;"></span>'
        '<span style="width:4px; height:16px; background:#00d9ff; border-radius:2px;"></span>'
        '<span style="width:4px; height:22px; background:#38d9f5; border-radius:2px;"></span>'
        '<span style="width:4px; height:30px; background:#8b5cf6; border-radius:2px;"></span>'
        '</div>'
    )
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="metric-card" style="display:flex; align-items:center; justify-content:space-between; min-height:115px; padding:18px 20px;">
            <div>
                <div class="metric-icon" style="margin-bottom:4px;">🗄️</div>
                <div class="metric-label" style="margin-bottom:4px;">Dataset Records</div>
                <div class="metric-value" style="font-size:26px;">1,338</div>
                <div style="color:#34d399; font-size:12px; font-weight:600; margin-top:4px;">↗ +12%</div>
            </div>
            {mini_bars}
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="metric-card" style="display:flex; align-items:center; justify-content:space-between; min-height:115px; padding:18px 20px;">
            <div>
                <div class="metric-icon" style="margin-bottom:4px;">👥</div>
                <div class="metric-label" style="margin-bottom:4px;">Total Predictions</div>
                <div class="metric-value" style="font-size:26px;">{total_predictions}</div>
                <div style="color:#a78bfa; font-size:12px; font-weight:600; margin-top:4px;">⚡ Session</div>
            </div>
            {mini_bars}
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="metric-card" style="display:flex; align-items:center; justify-content:space-between; min-height:115px; padding:18px 20px;">
            <div>
                <div class="metric-icon" style="margin-bottom:4px;">⚡</div>
                <div class="metric-label" style="margin-bottom:4px;">Avg Prediction</div>
                <div class="metric-value" style="font-size:26px;">${avg_pred:,.2f}</div>
                <div style="color:#38d9f5; font-size:12px; font-weight:600; margin-top:4px;">USD Estimate</div>
            </div>
            {mini_bars}
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="metric-card" style="display:flex; align-items:center; justify-content:space-between; min-height:115px; padding:18px 20px; border-color:rgba(251,191,36,0.48);">
            <div>
                <div class="metric-icon" style="margin-bottom:4px;">🏆</div>
                <div class="metric-label" style="margin-bottom:4px;">Best Model</div>
                <div class="metric-value" style="font-size:19px;">{best_model_name}</div>
                <div style="color:#fbbf24; font-size:12px; font-weight:600; margin-top:4px;">★ {best_model_score}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # Main 2-Column Layout: Prediction Form (Left) + Quick Insights & Recent Activity (Right)
    left_col, right_col = st.columns([1.45, 1], gap="large")

    with left_col:
        st.markdown("""
        <div class="metric-card" style="min-height:auto; margin-bottom:14px; padding:20px 24px;">
            <div style="font-size:20px; font-weight:700; color:#ffffff;">✨ Prediction Form</div>
            <div style="font-size:13px; color:#9db9cf; margin-top:4px;">Enter customer information to estimate your insurance cost.</div>
        </div>
        """, unsafe_allow_html=True)

        f1, f2 = st.columns(2)
        with f1:
            d_age = st.number_input("Age", min_value=18, max_value=100, value=30, key="dash_age")
            d_sex = st.selectbox("Gender", ["male", "female"], key="dash_sex")
            d_bmi = st.number_input("Body Mass Index (BMI)", min_value=10.0, max_value=60.0, value=25.0, step=0.1, key="dash_bmi")
        with f2:
            d_children = st.number_input("Number of Children", min_value=0, max_value=10, value=0, key="dash_children")
            d_smoker = st.selectbox("Smoking Status", ["no", "yes"], key="dash_smoker")
            d_region = st.selectbox("Region", ["southeast", "southwest", "northeast", "northwest"], key="dash_region")

        if st.button("🚀 Predict Insurance Cost →", use_container_width=True, key="dash_predict_btn"):
            if model is None:
                st.error("insurance_model.pkl not found.")
            else:
                input_df = pd.DataFrame([{
                    "age": d_age,
                    "sex": d_sex,
                    "bmi": d_bmi,
                    "children": d_children,
                    "smoker": d_smoker,
                    "region": d_region
                }])
                pred = float(model.predict(input_df)[0])
                record = {
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Age": d_age,
                    "Gender": d_sex,
                    "BMI": d_bmi,
                    "Children": d_children,
                    "Smoker": d_smoker,
                    "Region": d_region,
                    "Predicted Cost ($)": round(pred, 2)
                }
                st.session_state.history.append(record)
                save_prediction_to_mysql(record)
                st.markdown(f"""
                <div class="result-card" style="margin-top:16px; padding:24px;">
                    <div class="result-label">ESTIMATED INSURANCE COST</div>
                    <div class="result-value">${pred:,.2f}</div>
                    <div style="color:#bae6fd; font-size:13px;">Saved to Prediction History</div>
                </div>
                """, unsafe_allow_html=True)

    with right_col:
        # Quick Insights Card
        st.markdown("""
        <div class="metric-card" style="min-height:auto; margin-bottom:18px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
                <div style="font-size:17px; font-weight:700; color:#ffffff;">💡 Quick Insights</div>
                <span style="font-size:12px; color:#38d9f5; padding:4px 10px; border-radius:999px;
                             border:1px solid rgba(56,217,245,0.35); background:rgba(56,217,245,0.08);">Analytics</span>
            </div>
            <div style="display:flex; align-items:center; gap:20px; margin-bottom:16px;">
                <div style="width:84px; height:84px; border-radius:50%;
                            background:conic-gradient(#ec4899 0% 20.5%, #38d9f5 20.5% 100%);
                            display:flex; align-items:center; justify-content:center;
                            box-shadow:0 0 20px rgba(56,217,245,0.25);">
                    <div style="width:48px; height:48px; border-radius:50%; background:#0a1e36;"></div>
                </div>
                <div style="font-size:14px; line-height:1.9;">
                    <div><span style="color:#ec4899;">■</span> Smokers <strong style="color:#fff; margin-left:8px;">20.5%</strong></div>
                    <div><span style="color:#38d9f5;">■</span> Non-Smokers <strong style="color:#fff; margin-left:8px;">79.5%</strong></div>
                </div>
            </div>
            <div style="padding:12px 14px; border-radius:12px; background:rgba(16,185,129,0.12);
                        border:1px solid rgba(16,185,129,0.3); font-size:13px; color:#a7f3d0;">
                🛡️ Non-smokers generally have lower insurance costs.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Recent Activity Card
        if st.session_state.history:
            latest = st.session_state.history[-1]
            recent_html = (
                '<div style="display:flex; justify-content:space-between; align-items:center;">'
                '<div><div style="color:#6ee7b7; font-size:13px; font-weight:600;">● Prediction made</div>'
                f'<div style="color:#ffffff; font-size:15px; font-weight:700; margin-top:4px;">Insurance Cost: ${latest["Predicted Cost ($)"]:,.2f}</div></div>'
                f'<div style="color:#9db9cf; font-size:12px;">{latest["Timestamp"].split(" ")[1]}</div></div>'
            )
        else:
            recent_html = '<div style="color:#9db9cf; font-size:13px;">No predictions made yet in this session.</div>'

        st.markdown(f"""
        <div class="metric-card" style="min-height:auto;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                <div style="font-size:17px; font-weight:700; color:#ffffff;">🕒 Recent Activity</div>
                <span style="font-size:12px; color:#38d9f5;">Live</span>
            </div>
            {recent_html}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center; color:#7fa3c0; font-size:13px; margin-top:28px; padding-top:14px;
                border-top:1px solid rgba(56,217,245,0.15);">
        InsuraAI • Machine Learning Project • 2026
    </div>
    """, unsafe_allow_html=True)

# ---------------- COST PREDICTION ----------------
elif page == "Cost Prediction":

    hero(
        "SMART COST ESTIMATION",
        "Medical Insurance Prediction",
        "Enter the customer details below to estimate medical insurance charges."
    )

    if model is None:
        st.error("insurance_model.pkl not found. Add the model file to your project folder.")
        st.stop()

    st.markdown('<div class="section-title">Personal Information</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("Age", min_value=18, max_value=100, value=30)
        sex = st.selectbox("Gender", ["male", "female"])
        bmi = st.number_input(
            "Body Mass Index (BMI)",
            min_value=10.0,
            max_value=60.0,
            value=25.0,
            step=0.1
        )

    with col2:
        children = st.number_input(
            "Number of Children",
            min_value=0,
            max_value=10,
            value=0
        )
        smoker = st.selectbox("Smoking Status", ["no", "yes"])
        region = st.selectbox(
            "Region",
            ["southeast", "southwest", "northeast", "northwest"]
        )

    st.markdown("---")

    predict_button = st.button(
        "⚡ Predict Insurance Cost",
        use_container_width=True
    )

    if predict_button:

        input_data = pd.DataFrame([{
            "age": age,
            "sex": sex,
            "bmi": bmi,
            "children": children,
            "smoker": smoker,
            "region": region
        }])

        try:
            prediction = float(model.predict(input_data)[0])

            st.session_state.history.append({
                "Date & Time": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "Age": age,
                "Gender": sex,
                "BMI": bmi,
                "Children": children,
                "Smoker": smoker,
                "Region": region,
                "Predicted Cost (USD)": round(prediction, 2)
            })

            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">ESTIMATED INSURANCE CHARGES</div>
                <div class="result-value">${prediction:,.2f}</div>
                <div style="color:#b8d2e5;">
                    AI-generated estimate based on the entered information
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.success("Prediction generated successfully.")

            st.caption(
                "This is a machine learning estimate, not a guaranteed "
                "premium or an official insurance quote."
            )

        except Exception as e:
            st.error(f"Prediction failed: {e}")

# ---------------- HISTORY ----------------
elif page == "Prediction History":

    hero(
        "YOUR RECENT ACTIVITY",
        "Prediction History",
        "Review the predictions generated during this application session."
    )

    if st.session_state.history:

        history_df = pd.DataFrame(st.session_state.history)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Prediction History",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="insurance_prediction_history.csv",
            mime="text/csv"
        )

        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()

    else:
        st.info("No predictions yet. Go to Cost Prediction to generate your first result.")

    st.warning(
        "History is stored only in the current Streamlit session. "
        "It is not permanent database storage."
    )

# ---------------- MODEL PERFORMANCE ----------------
elif page == "Model Performance":

    hero(
        "MODEL EVALUATION",
        "Performance Analytics",
        "Review the evaluation metrics of the machine learning models."
    )

    if os.path.exists(METRICS_PATH):

        metrics_df = pd.read_csv(METRICS_PATH)

        st.markdown("### Model Comparison")
        st.dataframe(
            metrics_df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### R² Score Comparison")

        r2_columns = [
            col for col in metrics_df.columns
            if "r2" in col.lower()
        ]

        model_columns = [
            col for col in metrics_df.columns
            if "model" in col.lower() or "algorithm" in col.lower()
        ]

        if r2_columns and model_columns:
            chart_df = metrics_df.set_index(model_columns[0])[
                r2_columns[0]
            ]
            st.bar_chart(chart_df)

        mae_cols = [c for c in metrics_df.columns if "mae" in c.lower()]
        rmse_cols = [c for c in metrics_df.columns if "rmse" in c.lower()]
        if model_columns and (mae_cols or rmse_cols):
            m_col1, m_col2 = st.columns(2)
            if mae_cols:
                with m_col1:
                    st.markdown("### MAE Comparison (Lower is Better)")
                    st.bar_chart(metrics_df.set_index(model_columns[0])[mae_cols[0]])
            if rmse_cols:
                with m_col2:
                    st.markdown("### RMSE Comparison (Lower is Better)")
                    st.bar_chart(metrics_df.set_index(model_columns[0])[rmse_cols[0]])

        if model is not None and hasattr(model, "steps"):
            estimator = model.steps[-1][1]
            if hasattr(estimator, "feature_importances_"):
                st.markdown("### 🔍 Feature Importance")
                try:
                    preproc = model.steps[0][1]
                    feat_names = (
                        preproc.get_feature_names_out()
                        if hasattr(preproc, "get_feature_names_out")
                        else [f"Feature {i}" for i in range(len(estimator.feature_importances_))]
                    )
                    imp_df = pd.DataFrame({
                        "Feature": [str(f).split("__")[-1] for f in feat_names],
                        "Importance": estimator.feature_importances_
                    }).sort_values("Importance", ascending=False).set_index("Feature")
                    st.bar_chart(imp_df)
                except Exception:
                    pass

        st.caption(
            "For MAE and RMSE, lower values generally indicate better predictions. "
            "For R², higher values generally indicate a better fit."
        )

    else:
        st.warning(
            "model_metrics.csv not found. Export your Colab model comparison "
            "results and place the CSV beside app.py."
        )

# ---------------- ABOUT ----------------
elif page == "About Project":

    hero(
        "PROJECT OVERVIEW",
        "About InsuraAI",
        "A machine learning application designed to estimate medical insurance "
        "charges from customer demographic and lifestyle information."
    )

    st.markdown("### 🎯 Project Objective")
    st.write(
        "To build a regression-based machine learning system that estimates "
        "medical insurance charges using customer information."
    )

    st.markdown("### 📂 Dataset Information")

    st.write("Dataset: Medical Cost Personal Dataset")
    st.write("Source: Kaggle — Miri Choi")
    st.write("Total Records: 1,338")
    st.write("Input Features: 6")
    st.write("Target Variable: charges")

    st.markdown("### 🧠 Machine Learning Algorithms")

    algorithms = [
        "Linear Regression",
        "Decision Tree Regressor",
        "Random Forest Regressor",
        "Gradient Boosting Regressor"
    ]

    for algorithm in algorithms:
        st.write("• " + algorithm)

    st.markdown("### 🛠️ Technologies Used")

    st.write(
        "Python • Pandas • NumPy • Scikit-learn • Joblib • Streamlit"
    )

    st.markdown("### ⚠️ Important Disclaimer")

    st.write(
        "This project is an educational machine learning application. "
        "It uses a US insurance dataset and predicts estimated charges in USD. "
        "It should not be used as an official insurance pricing or medical decision system."
    )

# ---------------- FOOTER ----------------
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#7898b1;font-size:12px;'>"
    "INSURAAI • MACHINE LEARNING PROJECT • BUILT WITH STREAMLIT"
    "</div>",
    unsafe_allow_html=True
)
