import json
import os
import re
import streamlit as st
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

load_dotenv()
default_api_key = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", None)

st.set_page_config(
    page_title="DocuMind AI | Intelligent Study Workspace",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CUSTOM GLOSSY GLASSMORPHISM & ANIMATED BUTTONS CSS
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Animated Aurora Dark Gradient Background */
    .stApp {
        background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.22) 0%, transparent 45%),
                    radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.20) 0%, transparent 45%),
                    radial-gradient(circle at 50% 90%, rgba(168, 85, 247, 0.18) 0%, transparent 50%),
                    linear-gradient(135deg, #070b19 0%, #0d1326 50%, #080d1c 100%);
        background-size: 200% 200%;
        animation: auroraShift 14s ease infinite;
        color: #f1f5f9;
    }

    @keyframes auroraShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Glossy Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(13, 19, 38, 0.72) !important;
        backdrop-filter: blur(20px) !important;
        -webkit-backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Hero Title & Glowing Badge */
    .hero-wrapper {
        text-align: center;
        padding: 1.4rem 1rem 0.8rem 1rem;
        margin-bottom: 1.2rem;
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 16px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #6ee7b7;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.4px;
        margin-bottom: 12px;
        box-shadow: 0 0 20px rgba(16, 185, 129, 0.15);
    }
    .pulse-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #10b981;
        box-shadow: 0 0 8px #10b981;
        animation: pulseGlow 1.8s infinite;
    }
    @keyframes pulseGlow {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.45); opacity: 0.55; }
    }

    .hero-title {
        font-size: 2.75rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 45%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.15;
    }
    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-top: 8px;
    }

    /* Frosted Glass Card Container */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-top: 1px solid rgba(255, 255, 255, 0.22);
        border-radius: 18px;
        padding: 1.35rem 1.5rem;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.35);
        margin-bottom: 1.1rem;
        transition: transform 0.25s ease, border-color 0.25s ease;
    }
    .glass-card:hover {
        border-color: rgba(99, 102, 241, 0.42);
    }

    /* Metric Stat Pills */
    .stat-row {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        margin: 10px 0 4px 0;
    }
    .stat-pill {
        background: rgba(99, 102, 241, 0.14);
        border: 1px solid rgba(129, 140, 248, 0.3);
        border-radius: 12px;
        padding: 6px 14px;
        font-size: 0.85rem;
        color: #c7d2fe;
        font-weight: 600;
    }

    /* Glossy Textarea & Inputs */
    .stTextArea textarea, .stTextInput input {
        background: rgba(15, 23, 42, 0.65) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 12px !important;
        color: #f8fafc !important;
        transition: all 0.25s ease !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25) !important;
    }

    /* UNIQUE GLOSSY SHIMMER & LIFT BUTTONS */
    div.stButton > button, div.stDownloadButton > button {
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important;
        background-size: 200% auto !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 0.98rem !important;
        letter-spacing: 0.3px;
        padding: 0.68rem 1.6rem !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.28) !important;
        box-shadow: 0 8px 25px rgba(79, 70, 229, 0.45), inset 0 1px 1px rgba(255, 255, 255, 0.4) !important;
        transition: all 0.32s cubic-bezier(0.22, 1, 0.36, 1) !important;
        width: 100%;
    }

    /* Light-sweep gloss glare across button */
    div.stButton > button::before, div.stDownloadButton > button::before {
        content: "";
        position: absolute;
        top: 0;
        left: -100%;
        width: 65%;
        height: 100%;
        background: linear-gradient(
            120deg,
            transparent,
            rgba(255, 255, 255, 0.45),
            transparent
        );
        transform: skewX(-25deg);
        transition: left 0.65s ease;
    }

    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-position: right center !important;
        transform: translateY(-3px) scale(1.01) !important;
        box-shadow: 0 14px 32px rgba(14, 165, 233, 0.55), inset 0 1px 2px rgba(255, 255, 255, 0.6) !important;
        border-color: rgba(255, 255, 255, 0.55) !important;
    }

    div.stButton > button:hover::before, div.stDownloadButton > button:hover::before {
        left: 140%;
    }

    div.stButton > button:active, div.stDownloadButton > button:active {
        transform: translateY(0px) scale(0.98) !important;
    }

    /* Glossy Tabs Styling */
    button[data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.04) !important;
        border-radius: 12px 12px 0 0 !important;
        color: #cbd5e1 !important;
        font-weight: 600 !important;
        padding: 10px 18px !important;
        transition: all 0.2s ease !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: rgba(99, 102, 241, 0.22) !important;
        color: #ffffff !important;
        border-bottom: 2px solid #38bdf8 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# SIDEBAR: SETTINGS, QUOTA SHIELD & RESET
# ==============================================================================
with st.sidebar:
    st.markdown("### ⚙️ Workspace Controls")
    custom_key = st.text_input(
        "Optional: Your OpenRouter API Key",
        type="password",
        placeholder="sk-or-v1-...",
        help="Uses the shared free key by default (50 requests/day). Paste your own free key for dedicated quota.",
    )
    st.caption("Get a free key at [openrouter.ai/keys](https://openrouter.ai)")

    st.divider()
    difficulty = st.select_slider(
        "🎯 Explanation Depth",
        options=["Beginner (Simple)", "Intermediate (Exam Ready)", "Advanced (Technical)"],
        value="Intermediate (Exam Ready)",
    )

    if st.button("🔄 Clear Workspace"):
        for k in ["last_goal", "last_reply", "last_tokens", "doc_content", "chat_history"]:
            st.session_state.pop(k, None)
        st.rerun()

    st.divider()
    st.markdown("**Architecture (v2.0):**")
    st.caption("• Cached LLM Routing (`@st.cache_data`)\n• Multi-Page PDF Parser (`PyPDF`)\n• Context-Aware Follow-Up Chat")

api_key = custom_key.strip() if custom_key.strip() else default_api_key

# ==============================================================================
# HERO BANNER
# ==============================================================================
st.markdown(
    """
    <div class="hero-wrapper">
        <div class="status-pill"><span class="pulse-dot"></span> AI Study Engine Online • Version 2.0</div>
        <h1 class="hero-title">DocuMind AI</h1>
        <p class="hero-subtitle">Transform dense PDFs & lecture notes into glossy revision guides, interactive quizzes, and instant Q&A.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not api_key:
    st.error("API Key missing! Add OPENROUTER_API_KEY in .env, Streamlit Secrets, or the left sidebar.")
    st.stop()


# ==============================================================================
# CACHED AI HELPER (Protects Daily Free Quota)
# ==============================================================================
@st.cache_data(show_spinner=False, ttl=3600)
def call_openrouter_cached(prompt: str, key: str):
    with OpenRouter(api_key=key) as client:
        response = client.chat.send(
            model="openrouter/free",
            messages=[{"role": "user", "content": prompt}],
        )
    text = response.choices.message.content
    tokens = response.usage.total_tokens if response.usage else 0
    return text, tokens


# ==============================================================================
# TWO-COLUMN GLOSSY WORKSPACE
