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
    page_title="DocuMind AI",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CLEAN GLOSSY GLASSMORPHISM & SHIMMER BUTTONS CSS
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Reduce top padding so search bar appears immediately without scrolling */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        max-width: 880px !important;
    }

    /* Animated Aurora Dark Gradient Background */
    .stApp {
        background: radial-gradient(circle at 20% 15%, rgba(99, 102, 241, 0.22) 0%, transparent 45%),
                    radial-gradient(circle at 80% 25%, rgba(6, 182, 212, 0.18) 0%, transparent 45%),
                    linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%);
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
        background: rgba(13, 19, 38, 0.85) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Clean Hero Header */
    .hero-box {
        text-align: center;
        margin-bottom: 1.1rem;
    }
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 4px 14px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #6ee7b7;
        font-size: 0.76rem;
        font-weight: 600;
        margin-bottom: 8px;
    }
    .pulse-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #10b981;
        box-shadow: 0 0 8px #10b981;
        animation: pulseGlow 1.8s infinite;
    }
    @keyframes pulseGlow {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.45); opacity: 0.5; }
    }
    .hero-title {
        font-size: 2.45rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.15;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 0.96rem;
        margin-top: 5px;
    }

    /* Frosted Glass Panel */
    .glass-panel {
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.11);
        border-top: 1px solid rgba(255, 255, 255, 0.22);
        border-radius: 20px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 14px 38px rgba(0, 0, 0, 0.38);
        margin-bottom: 1rem;
    }

    /* Prominent Glossy Search Input */
    .stTextInput input {
        background: rgba(15, 23, 42, 0.85) !important;
        border: 1.5px solid rgba(56, 189, 248, 0.45) !important;
        border-radius: 16px !important;
        color: #ffffff !important;
        font-size: 1.02rem !important;
        padding: 0.82rem 1.15rem !important;
        box-shadow: 0 4px 20px rgba(14, 165, 233, 0.15) !important;
        transition: all 0.25s ease !important;
    }
    .stTextInput input:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.30) !important;
    }

    .stTextArea textarea, div[data-baseweb="select"] > div {
        background: rgba(15, 23, 42, 0.72) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 14px !important;
        color: #f8fafc !important;
    }

    /* Glossy Shimmer & Lift Buttons */
    div.stButton > button, div.stDownloadButton > button {
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important;
        background-size: 200% auto !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 0.96rem !important;
        padding: 0.72rem 1.5rem !important;
        border-radius: 15px !important;
        border: 1px solid rgba(255, 255, 255, 0.28) !important;
        box-shadow: 0 8px 24px rgba(79, 70, 229, 0.42), inset 0 1px 1px rgba(255, 255, 255, 0.4) !important;
        transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1) !important;
        width: 100%;
    }
    div.stButton > button::before, div.stDownloadButton > button::before {
        content: "";
        position: absolute;
        top: 0;
        left: -100%;
        width: 65%;
        height: 100%;
        background: linear-gradient(120deg, transparent, rgba(255, 255, 255, 0.45), transparent);
        transform: skewX(-25deg);
        transition: left 0.6s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-position: right center !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 28px rgba(14, 165, 233, 0.55) !important;
    }
    div.stButton > button:hover::before, div.stDownloadButton > button:hover::before {
        left: 140%;
    }

    /* Stat Badges */
    .stat-pill {
        display: inline-block;
        background: rgba(99, 102, 241, 0.16);
        border: 1px solid rgba(129, 140, 248, 0.32);
        border-radius: 10px;
        padding: 4px 11px;
        font-size: 0.8rem;
        color: #c7d2fe;
        font-weight: 600;
        margin-right: 6px;
        margin-top: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# COLLAPSED SIDEBAR (Only for Custom API Key & Reset)
# ==============================================================================
with st.sidebar:
    st.markdown("### ⚙️ API & Reset")
    custom_key = st.text_input(
        "Optional: Your OpenRouter Key",
        type="password",
        placeholder="sk-or-v1-...",
        help="Uses shared free key by default (50 requests/day).",
    )
    st.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
    if st.button("🔄 Clear Everything"):
        for k in ["last_feature", "last_reply", "last_tokens", "doc_content", "chat_history"]:
            st.session_state.pop(k, None)
        st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

# ==============================================================================
# COMPACT HERO HEADER
# ==============================================================================
st.markdown(
    """
    <div class="hero-box">
        <div class="status-badge"><span class="pulse-dot"></span> DocuMind AI • Version 2.0</div>
        <h1 class="hero-title">What do you want to master today?</h1>
        <p class="hero-sub">Search any topic, paste notes, or upload a PDF — get instant explanations, cheat sheets, flashcards & quizzes.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not api_key:
    st.error("API Key missing! Add OPENROUTER_API_KEY in Streamlit Secrets or the left sidebar.")
    st.stop()


# ==============================================================================
# CACHED LLM HELPER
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
# MAIN CLEAN SEARCH & CONTROL PANEL (All visible immediately!)
# ==============================================================================
st.markdown('<div class="glass-panel">', unsafe_allow_html=True)

# 1. Central Search Bar
search_query = st.text_input(
    "Search bar",
    placeholder="🔍 Search any topic (e.g., Database Normalization, OS Deadlocks, Python Decorators)...",
    label_visibility="collapsed",
)

# 2. Clean Option Row: Feature Mode + Difficulty Level
col_mode, col_level = st.columns([1.4, 1], gap="medium")
with col_mode:
    feature = st.selectbox(
        "Choose Feature",
        [
            "📖 Step-by-Step Explanation",
            "📝 Exam Revision Notes (Pros & Cons)",
            "⚡ 1-Page Quick Cheat Sheet",
            "🗂️ Interactive Flashcards (Q&A Cards)",
            "🎯 Interactive 5-Question Quiz (Scored)",
            "💻 Code & Real-World Examples",
        ],
    )
with col_level:
    level = st.radio(
        "Explanation Level",
        ["Simple", "Medium", "Advanced"],
        index=0,
        horizontal=True,
    )

# 3. Clean Optional Attachments (Collapsed neatly so interface stays super clean!)
with st.expander("📎 Optional: Upload a PDF or Paste Long Notes"):
    up_col, txt_col = st.columns(2, gap="medium")
    pdf_text = ""
    page_count = 0
