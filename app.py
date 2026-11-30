import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

load_dotenv()
default_api_key = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", None)

st.set_page_config(
    page_title="DocuMind AI | Voice & Study Workspace",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CUSTOM STYLING (GLASSMORPHISM & SHIMMER BUTTONS)
# ==============================================================================
st.markdown(
    "<style>"
    "@import url('https://googleapis.com');"
    "html, body, [class*='css'] { font-family: 'Inter', sans-serif; }"
    ".block-container { padding-top: 1.2rem !important; padding-bottom: 2rem !important; max-width: 1180px !important; }"
    ".stApp { background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.24) 0%, transparent 45%), radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.20) 0%, transparent 45%), linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%); color: #f1f5f9; }"
    "section[data-testid='stSidebar'] { background: rgba(13, 19, 38, 0.88) !important; backdrop-filter: blur(20px) !important; border-right: 1px solid rgba(255, 255, 255, 0.08); }"
    ".hero-box { text-align: center; margin-bottom: 0.9rem; }"
    ".status-badge { display: inline-flex; align-items: center; gap: 7px; padding: 4px 14px; border-radius: 999px; background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.35); color: #6ee7b7; font-size: 0.76rem; font-weight: 600; margin-bottom: 6px; }"
    ".hero-title { font-size: 2.35rem; font-weight: 800; background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; line-height: 1.15; }"
    ".hero-sub { color: #94a3b8; font-size: 0.94rem; margin-top: 4px; }"
    ".glass-panel { background: rgba(255, 255, 255, 0.04); backdrop-filter: blur(18px); border: 1px solid rgba(255, 255, 255, 0.11); border-radius: 18px; padding: 1.15rem 1.35rem; box-shadow: 0 12px 35px rgba(0, 0, 0, 0.35); margin-bottom: 1rem; }"
    ".stTextInput input { background: rgba(15, 23, 42, 0.88) !important; border: 1.5px solid rgba(56, 189, 248, 0.45) !important; border-radius: 14px !important; color: #ffffff !important; font-size: 1rem !important; padding: 0.72rem 1rem !important; }"
    ".stTextArea textarea, div[data-baseweb='select'] > div { background: rgba(15, 23, 42, 0.75) !important; border: 1px solid rgba(255, 255, 255, 0.16) !important; border-radius: 14px !important; color: #f8fafc !important; }"
    "section[data-testid='stFileUploader'] { background: rgba(15, 23, 42, 0.75) !important; border: 1.5px dashed rgba(56, 189, 248, 0.55) !important; border-radius: 14px !important; padding: 0.6rem !important; }"
    "div.stButton > button, div.stDownloadButton > button { background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important; color: #ffffff !important; font-weight: 700 !important; font-size: 0.95rem !important; padding: 0.68rem 1.4rem !important; border-radius: 14px !important; border: 1px solid rgba(255, 255, 255, 0.28) !important; box-shadow: 0 8px 24px rgba(79, 70, 229, 0.42) !important; transition: all 0.25s ease !important; width: 100%; }"
    "div.stButton > button:hover, div.stDownloadButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 12px 28px rgba(14, 165, 233, 0.55) !important; }"
    ".stat-pill { display: inline-block; background: rgba(99, 102, 241, 0.16); border: 1px solid rgba(129, 140, 248, 0.32); border-radius: 10px; padding: 4px 11px; font-size: 0.8rem; color: #c7d2fe; font-weight: 600; margin-right: 6px; margin-top: 6px; }"
    "</style>",
    unsafe_allow_html=True,
)

# ==============================================================================
# SIDEBAR: API & RESET
# ==============================================================================
with st.sidebar:
    st.markdown("### ⚙️ API & Reset")
    custom_key = st.text_input("Optional: Your OpenRouter Key", type="password", placeholder="sk-or-v1-...")
    st.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
    if st.button("🔄 Clear All"):
        for k in ["last_feature", "last_reply", "last_tokens", "doc_content", "chat_history"]:
            st.session_state.pop(k, None)
        st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

# ==============================================================================
# HERO BANNER
# ==============================================================================
st.markdown(
    '<div class="hero-box">'
    '<div class="status-badge">● DocuMind AI v2.0 • Voice, PDF & Study Engine</div>'
    '<h1 class="hero-title">DocuMind AI</h1>'
    '<p class="hero-sub">Speak or search any topic, upload multi-page PDFs, or paste long notes — generate notes, flashcards, quizzes & downloads.</p>'
    '</div>',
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
    text = response.choices[0].message.content
    tokens = response.usage.total_tokens if response.usage else 0
    return text, tokens


# ==============================================================================
# 1. TOP SEARCH BAR & VOICE COMMAND
# ==============================================================================
st.markdown('<div class="glass-panel">', unsafe_allow_html=True)

s_col, v_col = st.columns([3.2, 1.3], gap="medium")
with s_col:
    search_query = st.text_input(
        "Search Topic",
        placeholder="🔍 Search any topic or command (e.g., 'Explain Database Normalization' or 'Quiz on Python')...",
        label_visibility="collapsed",
        key="main_search_input",
    )

with v_col:
    voice_html = (
        '<button id="micBtn" onclick="startVoice()" style="'
        'width:100%;height:44px;border-radius:14px;border:1px solid rgba(56,189,248,0.5);'
        'background:linear-gradient(135deg,#0ea5e9,#6366f1);color:white;font-weight:700;'
        'font-family:Inter,sans-serif;font-size:14px;cursor:pointer;">'
        '🎙️ Voice Command</button>'
        '<script>'
        'function startVoice() {'
        '  const btn = document.getElementById("micBtn");'
        '  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;'
        '  if (!SR) { btn.innerText = "Use Chrome/Edge"; return; }'
        '  const rec = new SR();'
        '  rec.lang = "en-IN";'
        '  btn.innerText = "Listening...";'
        '  rec.onresult = function(e) {'
        '    const txt = e.results[0][0].transcript;'
        '    btn.innerText = "Heard!";'
        '    const inputs = window.parent.document.querySelectorAll("input[type=text]");'
        '    if (inputs.length > 0) {'
        '      const el = inputs[0];'
        '      const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;'
        '      setter.call(el, txt);'
        '      el.dispatchEvent(new Event("input", { bubbles: true }));'
        '    }'
        '    setTimeout(() => { btn.innerText = "🎙️ Voice Command"; }, 1800);'
        '  };'
        '  rec.onerror = function() { btn.innerText = "🎙️ Try Again"; };'
        '  rec.start();'
        '}'
        '</script>'
    )
    components.html(voice_html, height=50)

# ==============================================================================
# 2. PDF UPLOADER & PASTE LONG NOTES
# ==============================================================================
in_col1, in_col2 = st.columns([1, 1.25], gap="large")
pdf_text = ""
page_count = 0

with in_col1:
    st.markdown("##### 📄 Upload PDF Document")
    uploaded_pdf = st.file_uploader(
        "Click Browse files or drag & drop your PDF here",
        type=["pdf"],
        key="pdf_uploader_main",
    )
    if uploaded_pdf is not None:
        try:
            reader = PdfReader(uploaded_pdf)
            page_count = len(reader.pages)
            for page in reader.pages:
                pdf_text += page.extract_text() or ""
            if pdf_text.strip():
                st.success(f"✅ Loaded **{uploaded_pdf.name}** ({page_count} pages)")
            else:
                st.warning("⚠️ This PDF looks like scanned images (no selectable text found).")
        except Exception as pdf_err:
            st.error(f"Could not read PDF: {pdf_err}")

with in_col2:
    st.markdown("##### 📝 Paste Long Notes / Syllabus")
    pasted_notes = st.text_area(
        "Paste long notes here",
        height=135,
        placeholder="Paste your long lecture notes, articles, or syllabus paragraphs directly here...",
        label_visibility="collapsed",
        key="long_notes_area",
    )

final_input = pdf_text.strip() or pasted_notes.strip() or search_query.strip()

if final_input:
    words = len(final_input.split())
    mins = max(1, round(words / 200))
    p_badge = f'<span class="stat-pill">📄 {page_count} Pages</span>' if page_count else ""
    st.markdown(
        f'{p_badge}<span class="stat-pill">📝 {words:,} Words</span><span class="stat-pill">⏱️ ~{mins} min read</span>',
        unsafe_allow_html=True,
    )

st.write("")
