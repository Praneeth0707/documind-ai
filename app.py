import html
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
    page_title="DocuMind AI v2.0 | Voice & Study Workspace",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CUSTOM STYLING: SLIM HEADER, COMPACT SIDEBAR, NO EXTRA DIVIDERS
# ==============================================================================
st.markdown(
    "<style>"
    "@import url('https://googleapis.com');"
    "html, body, [class*='css'] { font-family: 'Inter', sans-serif; }"
    "header[data-testid='stHeader'] { background: transparent !important; height: 2.1rem !important; }"
    ".block-container { padding-top: 0.5rem !important; padding-bottom: 1.5rem !important; max-width: 1180px !important; }"
    ".stApp { background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.24) 0%, transparent 45%), radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.20) 0%, transparent 45%), linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%); color: #f1f5f9; }"
    "section[data-testid='stSidebar'] { width: 240px !important; min-width: 240px !important; background: rgba(13, 19, 38, 0.92) !important; backdrop-filter: blur(20px) !important; border-right: 1px solid rgba(255, 255, 255, 0.08); }"
    ".hero-box { text-align: center; margin-bottom: 0.6rem; padding-top: 0.1rem; }"
    ".v2-tag { display: inline-block; padding: 3px 13px; border-radius: 999px; background: rgba(16, 185, 129, 0.16); border: 1px solid rgba(16, 185, 129, 0.45); color: #6ee7b7; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.5px; margin-bottom: 4px; }"
    ".hero-title { font-size: 2.2rem; font-weight: 800; background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; line-height: 1.15; }"
    ".hero-sub { color: #94a3b8; font-size: 0.92rem; margin-top: 3px; margin-bottom: 0.5rem; }"
    ".glass-panel { background: rgba(255, 255, 255, 0.035); backdrop-filter: blur(18px); border: 1px solid rgba(255, 255, 255, 0.09); border-radius: 18px; padding: 1.1rem 1.3rem; box-shadow: 0 12px 35px rgba(0, 0, 0, 0.35); margin-bottom: 1rem; }"
    ".stTextInput input { background: rgba(15, 23, 42, 0.88) !important; border: 1.5px solid rgba(56, 189, 248, 0.45) !important; border-radius: 14px !important; color: #ffffff !important; font-size: 0.98rem !important; padding: 0.66rem 1rem !important; }"
    ".stTextArea textarea, div[data-baseweb='select'] > div { background: rgba(15, 23, 42, 0.82) !important; border: 1px solid rgba(56, 189, 248, 0.32) !important; border-radius: 14px !important; color: #f8fafc !important; }"
    "section[data-testid='stFileUploader'] { background: rgba(15, 23, 42, 0.75) !important; border: 1.5px dashed rgba(56, 189, 248, 0.50) !important; border-radius: 14px !important; padding: 0.55rem !important; }"
    "div.stButton > button, div.stDownloadButton > button { background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important; color: #ffffff !important; font-weight: 700 !important; font-size: 0.92rem !important; padding: 0.62rem 1.1rem !important; border-radius: 14px !important; border: 1px solid rgba(255, 255, 255, 0.28) !important; box-shadow: 0 8px 22px rgba(79, 70, 229, 0.40) !important; transition: all 0.25s ease !important; width: 100%; }"
    "div.stButton > button:hover, div.stDownloadButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 12px 26px rgba(14, 165, 233, 0.55) !important; }"
    ".stat-pill { display: inline-block; background: rgba(99, 102, 241, 0.16); border: 1px solid rgba(129, 140, 248, 0.32); border-radius: 10px; padding: 4px 11px; font-size: 0.8rem; color: #c7d2fe; font-weight: 600; margin-right: 6px; margin-top: 6px; }"
    "</style>",
    unsafe_allow_html=True,
)

# ==============================================================================
# COMPACT SIDEBAR: API & RESET
# ==============================================================================
with st.sidebar:
    st.markdown("#### ⚙️ API & Reset")
    custom_key = st.text_input("Optional: OpenRouter Key", type="password", placeholder="sk-or-v1-...")
    st.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
    if st.button("🔄 Clear All"):
        for k in ["last_feature", "last_reply", "last_tokens", "doc_content", "chat_history"]:
            st.session_state.pop(k, None)
        st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

# ==============================================================================
# CLEAN HERO HEADER (NO GLOSSY LINE UNDER IT)
# ==============================================================================
st.markdown(
    '<div class="hero-box">'
    '<span class="v2-tag">✨ VERSION 2.0 • LIVE STUDY ENGINE</span>'
    '<h1 class="hero-title">DocuMind AI v2.0</h1>'
    '<p class="hero-sub">Speak or search any topic, upload multi-page PDFs, or paste long notes — generate notes, flashcards, quizzes & downloads.</p>'
    '</div>',
    unsafe_allow_html=True,
)

if not api_key:
    st.error("API Key missing! Add OPENROUTER_API_KEY in Streamlit Secrets or the left sidebar.")
    st.stop()


# ==============================================================================
# HELPER FUNCTIONS (CACHED LLM + WORD DOC & PDF GENERATORS)
# ==============================================================================
@st.cache_data(show_spinner=False, ttl=3600)
def call_openrouter_cached(prompt: str, key: str):
    with OpenRouter(api_key=key) as client:
        response = client.chat.send(
            model="openrouter/free",
            messages=[{"role": "user", "content": prompt}],
        )
    first_choice = next(iter(response.choices))
    text = first_choice.message.content
    tokens = response.usage.total_tokens if response.usage else 0
    return text, tokens


def build_word_doc_bytes(markdown_text: str) -> bytes:
    escaped = html.escape(markdown_text).replace("\n", "<br>")
    doc_html = (
        "<html xmlns:o='urn:schemas-microsoft-com:office:office' "
        "xmlns:w='urn:schemas-microsoft-com:office:word' "
        "xmlns='http://w3.org'>"
        "<head><meta charset='utf-8'><title>DocuMind AI Notes</title></head>"
        "<body style='font-family:Calibri,Arial,sans-serif;font-size:12pt;line-height:1.5;'>"
        "<h2>DocuMind AI v2.0 — Study Notes</h2><hr>"
        f"<div>{escaped}</div></body></html>"
    )
    return doc_html.encode("utf-8")


def build_simple_pdf_bytes(text: str) -> bytes:
    clean = re.sub(r"[#*`]", "", text)
    clean = clean.encode("latin-1", "replace").decode("latin-1")
    raw_lines = []
    for paragraph in clean.splitlines():
        if not paragraph.strip():
            raw_lines.append("")
            continue
        while len(paragraph) > 85:
            split_at = paragraph.rfind(" ", 0, 85)
            if split_at == -1:
                split_at = 85
            raw_lines.append(paragraph[:split_at])
            paragraph = paragraph[split_at:].lstrip()
        raw_lines.append(paragraph)

    pages = [raw_lines[i : i + 45] for i in range(0, max(1, len(raw_lines)), 45)]
    objects = []

    def add_obj(content: str) -> int:
        objects.append(content)
        return len(objects)

    catalog_id = add_obj("<< /Type /Catalog /Pages 2 0 R >>")
    pages_id = add_obj("")
    font_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids = []
    for page_lines in pages:
        stream_cmds = ["BT", "/F1 11 Tf", "50 750 Td", "15 TL"]
        for line in page_lines:
            safe_line = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            stream_cmds.append(f"({safe_line}) Tj T*")
        stream_cmds.append("ET")
        stream_data = "\n".join(stream_cmds)
        content_id = add_obj(f"<< /Length {len(stream_data)} >>\nstream\n{stream_data}\nendstream")
        p_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
        )
        page_ids.append(f"{p_id} 0 R")

    objects[pages_id - 1] = f"<< /Type /Pages /Kids [{' '.join(page_ids)}] /Count {len(page_ids)} >>"

    pdf_parts = ["%PDF-1.4\n"]
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(sum(len(p.encode("latin-1")) for p in pdf_parts))
        pdf_parts.append(f"{idx} 0 obj\n{obj}\nendobj\n")

    xref_offset = sum(len(p.encode("latin-1")) for p in pdf_parts)
    pdf_parts.append(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf_parts.append(f"{off:010d} 00000 n \n")
    pdf_parts.append(f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_offset}\n%%EOF")
    return "".join(pdf_parts).encode("latin-1")


# ==============================================================================
# 1. SEARCH BAR + EDGE ARROW DROPDOWN (LEVELS) + VOICE SEARCH
# ==============================================================================
s_col, lvl_col, v_col = st.columns([2.7, 1.35, 1.1], gap="small")

with s_col:
    search_query = st.text_input(
        "Search Topic",
        placeholder="🔍 Search any topic or command (e.g., 'Database Normalization' or 'Quiz on Python')...",
        label_visibility="collapsed",
        key="main_search_input",
    )

with lvl_col:
    level = st.selectbox(
