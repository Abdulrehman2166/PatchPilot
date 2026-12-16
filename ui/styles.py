"""Shared visual theme and CSS."""

from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply PatchPilot's premium indigo, cyan and violet visual system."""
    st.set_page_config(
        page_title="PatchPilot",
        page_icon="🛠️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500&display=swap');
        :root {
            --ink:#eef7ff; --muted:#9fb0c7; --cyan:#57d7ff; --teal:#3ee6c4;
            --violet:#8b7cff; --panel:rgba(13,25,48,.82); --line:rgba(148,176,220,.14);
        }
        html, body, [class*="css"] { font-family:'Manrope',sans-serif !important; }
        .stApp {
            background:
                radial-gradient(circle at 82% 8%, rgba(123,92,255,.16), transparent 24rem),
                radial-gradient(circle at 12% 75%, rgba(40,201,216,.10), transparent 28rem),
                linear-gradient(145deg,#07101f 0%,#0a1428 56%,#09172b 100%);
            color:var(--ink);
        }
        .block-container { max-width:1180px; padding-top:2rem; padding-bottom:4rem; }
        [data-testid="stSidebar"] {
            background:linear-gradient(180deg,rgba(10,20,42,.98),rgba(7,15,32,.98));
            border-right:1px solid var(--line);
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span { color:#aebbd0; }
        [data-testid="stSidebar"] a {
            border-radius:10px; margin:3px 0; transition:.18s ease;
        }
        [data-testid="stSidebar"] a:hover { background:rgba(87,215,255,.09); }
        [data-testid="stMetric"] {
            background:linear-gradient(145deg,rgba(18,35,66,.92),rgba(12,26,49,.92));
            border:1px solid var(--line); border-radius:16px; padding:18px;
            box-shadow:0 18px 38px rgba(2,8,23,.28);
        }
        [data-testid="stMetricLabel"] { color:#9fb0c7 !important; }
        [data-testid="stMetricValue"] { color:#f7fbff !important; }
        h1,h2,h3 { color:#f3f8ff; letter-spacing:-.035em; }
        h1 { font-size:2.45rem; font-weight:800; }
        h2 { font-size:1.55rem; }
        h3 { font-size:1.12rem; }
        p,li,caption { color:#b1bfd2; }
        .stTextInput>div>div,.stTextArea>div>div,.stSelectbox>div>div,
        .stDateInput>div>div,.stNumberInput>div>div {
            background:rgba(11,24,46,.92) !important;
            border:1px solid var(--line) !important; border-radius:12px;
        }
        .stTextInput input,.stTextArea textarea { color:#edf6ff !important; }
        .stTabs [data-baseweb="tab-list"] { gap:8px; border-bottom:1px solid var(--line); }
        .stTabs [data-baseweb="tab"] {
            border-radius:10px 10px 0 0; padding:10px 16px; color:#9fb0c7;
        }
        .stTabs [aria-selected="true"] { background:rgba(87,215,255,.08); color:#70dcff; }
        .stButton>button {
            border-radius:11px; border:1px solid rgba(87,215,255,.24);
            background:rgba(16,33,61,.88); color:#dceaff; min-height:42px;
            transition:.18s ease; box-shadow:none;
        }
        .stButton>button:hover { border-color:#57d7ff; color:#ffffff; transform:translateY(-1px); }
        .stButton>button[kind="primary"] {
            background:linear-gradient(135deg,#56cdf1,#43d7c1); color:#071426;
            border:none; font-weight:800; box-shadow:0 10px 28px rgba(67,215,193,.16);
        }
        [data-testid="stDataFrame"] {
            background:rgba(11,24,46,.74); border:1px solid var(--line); border-radius:14px; overflow:hidden;
        }
        [data-testid="stExpander"] {
            background:rgba(13,27,51,.72); border:1px solid var(--line); border-radius:14px;
        }
        [data-testid="stStatus"] {
            background:rgba(12,28,53,.9); border:1px solid var(--line); border-radius:16px;
        }
        [data-testid="stChatMessage"] {
            background:rgba(13,27,51,.72); border:1px solid var(--line); border-radius:16px;
        }
        [data-testid="stChatInput"] textarea {
            background:rgba(10,21,42,.96) !important; border:1px solid rgba(87,215,255,.22) !important;
            border-radius:16px !important;
        }
        .patchpilot-card {
            position:relative; overflow:hidden;
            background:linear-gradient(145deg,rgba(17,34,64,.92),rgba(10,23,45,.92));
            border:1px solid var(--line); border-radius:18px; padding:24px;
            margin:8px 0; box-shadow:0 20px 45px rgba(2,8,23,.24);
        }
        .patchpilot-card::before {
            content:""; position:absolute; inset:0 0 auto 0; height:2px;
            background:linear-gradient(90deg,transparent,var(--cyan),var(--violet),transparent);
            opacity:.55;
        }
        .hero {
            position:relative; overflow:hidden; padding:70px 30px 58px; text-align:center;
            border:1px solid var(--line); border-radius:26px; margin:8px 0 26px;
            background:
                radial-gradient(circle at 15% 15%,rgba(87,215,255,.10),transparent 18rem),
                radial-gradient(circle at 85% 85%,rgba(139,124,255,.14),transparent 18rem),
                linear-gradient(145deg,rgba(14,31,58,.96),rgba(8,21,41,.94));
            box-shadow:0 28px 70px rgba(2,8,23,.34);
        }
        .hero::after {
            content:""; position:absolute; width:260px; height:260px; right:-150px; top:-170px;
            border-radius:50%; border:1px solid rgba(87,215,255,.18);
            box-shadow:0 0 80px rgba(87,215,255,.08);
        }
        .hero-eyebrow {
            display:inline-block; padding:7px 12px; border:1px solid rgba(87,215,255,.18);
            border-radius:999px; background:rgba(87,215,255,.06); color:#73dcf8;
            font-size:.78rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase;
        }
        .hero-title {
            font-size:clamp(3.2rem,7vw,5.8rem); line-height:.98; font-weight:800;
            margin:18px 0 16px; letter-spacing:-.075em;
            background:linear-gradient(135deg,#f6fbff 20%,#64ddf5 58%,#a69aff 90%);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        }
        .hero-subtitle { max-width:760px; margin:0 auto 28px; color:#b0bfd3;
                         font-size:1.12rem; line-height:1.75; }
        .section-kicker { color:#66d8ed; font-size:.75rem; font-weight:800;
                          letter-spacing:.14em; text-transform:uppercase; margin-bottom:8px; }
        .feature-icon {
            width:44px; height:44px; display:grid; place-items:center; border-radius:13px;
            background:linear-gradient(145deg,rgba(87,215,255,.16),rgba(139,124,255,.12));
            border:1px solid rgba(87,215,255,.18); font-size:1.25rem; margin-bottom:14px;
        }
        .step-number { color:#57d7ff; font-family:'JetBrains Mono',monospace;
                       font-size:.74rem; font-weight:700; letter-spacing:.12em; }
        .auth-shell { max-width:820px; margin:20px auto; }
        .auth-copy {
            padding:34px; min-height:540px; border-radius:20px 0 0 20px;
            background:linear-gradient(145deg,#12284b,#0c1d38);
            border:1px solid var(--line);
        }
        .auth-panel {
            padding:28px; min-height:540px; border-radius:0 20px 20px 0;
            background:rgba(8,18,36,.96); border:1px solid var(--line);
        }
        .demo-chip {
            display:inline-block; margin:5px 5px 5px 0; padding:8px 11px;
            border-radius:10px; border:1px solid var(--line); background:rgba(87,215,255,.05);
            color:#b8c8dd; font-size:.82rem;
        }
        .code-window {
            border:1px solid var(--line); border-radius:16px; overflow:hidden;
            background:#080f1d; box-shadow:0 18px 44px rgba(2,8,23,.32);
        }
        .code-window-bar { height:38px; display:flex; align-items:center; gap:7px;
                           padding:0 14px; background:#101c31; border-bottom:1px solid var(--line); }
        .code-dot { width:8px;height:8px;border-radius:50%; }
        .badge-pass,.badge-fail,.badge-pending {
            display:inline-block; padding:5px 10px; border-radius:999px; font-size:.78rem; font-weight:800;
        }
        .badge-pass { background:rgba(62,230,196,.12); color:#61ebc8; }
        .badge-fail { background:rgba(255,112,133,.12); color:#ff9baa; }
        .badge-pending { background:rgba(255,190,92,.12); color:#ffd188; }
        hr { border-color:var(--line) !important; }
        .streamlit-expanderHeader { color:#d9e6f7 !important; }
        code { font-family:'JetBrains Mono',monospace !important; }
        @media (max-width:760px) {
            .block-container { padding-left:1rem; padding-right:1rem; }
            .hero { padding:48px 18px 42px; }
            .hero-title { font-size:3.25rem; }
            .auth-copy,.auth-panel { border-radius:18px; min-height:auto; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
