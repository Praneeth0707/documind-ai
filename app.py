import html
import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

st.set_page_config(
    page_title="DocuMind AI v2.0 | Voice & Study Workspace",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

load_dotenv()

try:
    secret_key = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    secret_key = None

default_api_key = os.getenv("OPENROUTER_API_KEY") or secret_key or ""

st.markdown(
    """
    <style>
    @import url('https://googleapis.com');

    @keyframes slideDownIn {
        0% { opacity: 0.25; transform: translateY(-14px); }
        100% { opacity: 1; transform: translateY(0); }
    }

    @keyframes glowPulse {
        0%, 100% { box-shadow: 0 0 12px rgba(56, 189, 248, 0.35); }
        50% { box-shadow: 0 0 24px rgba(129, 140, 248, 0.70); }
    }

    html, body, [class*='css'] {
        font-family: 'Inter', sans-serif;
    }

    header[data-testid='stHeader'] {
        background: transparent !important;
        height: 2.1rem !important;
    }

    .block-container {
        padding-top: 0.6rem !important;
        padding-bottom: 2rem !important;
        max-width: 1180px !important;
    }

    .stApp {
        background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.26) 0%, transparent 45%),
                    radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.22) 0%, transparent 45%),
                    linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%);
        color: #f1f5f9;
    }

    section[data-testid='stSidebar'] {
        width: 245px !important;
        min-width: 245px !important;
        background: rgba(13, 19, 38, 0.95) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.10);
    }

    .hero-box {
        text-align: center;
        margin-bottom: 0.9rem;
        padding-top: 0.2rem;
        animation: slideDownIn 0.45s ease-out;
    }

    .v2-tag {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.18);
        border: 1px solid rgba(16, 185, 129, 0.50);
        color: #6ee7b7;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.6px;
        margin-bottom: 5px;
    }

    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.15;
    }

    .hero-sub {
        color: #94a3b8;
        font-size: 0.93rem;
        margin-top: 4px;
        margin-bottom: 0.5rem;
    }

    .glass-panel {
        background: rgba(255, 255, 255, 0.045);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 18px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 14px 38px rgba(0, 0, 0, 0.42);
        margin-top: 0.9rem;
        margin-bottom: 1rem;
        animation: slideDownIn 0.4s ease-out;
    }

    .stTextInput input {
        background: rgba(15, 23, 42, 0.90) !important;
        border: 1.5px solid rgba(56, 189, 248, 0.48) !important;
        border-radius: 14px !important;
        color: #ffffff !important;
        font-size: 0.98rem !important;
        padding: 0.68rem 1rem !important;
        transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }

    .stTextInput input:focus {
        transform: translateY(4px) scale(1.01) !important;
        border-color: #38bdf8 !important;
        animation: glowPulse 1.8s infinite !important;
    }

    .stTextArea textarea, div[data-baseweb='select'] > div {
        background: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.36) !important;
        border-radius: 14px !important;
        color: #f8fafc !important;
        transition: all 0.25s ease !important;
    }

    .stTextArea textarea:focus, div[data-baseweb='select'] > div:hover {
        border-color: #38bdf8 !important;
        transform: translateY(3px) !important;
        box-shadow: 0 8px 22px rgba(56, 189, 248, 0.25) !important;
    }

    div[data-baseweb='popover'] {
        animation: slideDownIn 0.25s ease-out !important;
    }

    section[data-testid='stFileUploader'] {
        background: rgba(15, 23, 42, 0.80) !important;
        border: 1.5px dashed rgba(56, 189, 248, 0.55) !important;
        border-radius: 14px !important;
        padding: 0.6rem !important;
    }

    div.stButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 0.94rem !important;
        padding: 0.65rem 1.2rem !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.30) !important;
        box-shadow: 0 8px 22px rgba(79, 70, 229, 0.42) !important;
        transition: all 0.25s ease !important;
        width: 100%;
    }

    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 28px rgba(14, 165, 233, 0.60) !important;
    }

    .stat-pill {
        display: inline-block;
        background: rgba(99, 102, 241, 0.18);
        border: 1px solid rgba(129, 140, 248, 0.36);
        border-radius: 10px;
        padding: 4px 12px;
        font-size: 0.82rem;
        color: #c7d2fe;
        font-weight: 600;
        margin-right: 6px;
        margin-top: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("#### ⚙️ API & Reset")
    custom_key = st.text_input("Optional: OpenRouter Key", type="password", placeholder="sk-or-v1-...")
    st.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
    if st.button("🔄 Clear All"):
        for k in ("last_feature", "last_reply", "last_tokens", "doc_content", "chat_history"):
            st.session_state.pop(k, None)
        st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

st.markdown(
    """
    <div class="hero-box">
        <span class="v2-tag">✨ VERSION 2.0 • LIVE STUDY ENGINE</span>
        <h1 class="hero-title">DocuMind AI v2.0</h1>
        <p class="hero-sub">Speak or search any topic, upload multi-page PDFs, or paste long notes — generate notes, flashcards, quizzes & downloads.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False, ttl=3600)
def call_openrouter_cached(prompt: str, key: str):
    with OpenRouter(api_key=key) as client:
        response = client.chat.send(
            model="openrouter/free",
            messages=list(({"role": "user", "content": prompt},)),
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
        "<body style='font-family:Calibri,Arial,sans-serif;font-size:12pt;line-height:1.6;'>"
        "<h2>DocuMind AI v2.0 — Study Notes</h2><hr>"
        f"<div>{escaped}</div></body></html>"
    )
    return doc_html.encode("utf-8")


def build_simple_pdf_bytes(text: str) -> bytes:
    clean = re.sub(r"[#*`]", "", text)
    clean = clean.encode("latin-1", "replace").decode("latin-1")
    raw_lines = list()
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

    pages = list(raw_lines[i : i + 45] for i in range(0, max(1, len(raw_lines)), 45))
    objects = list()

    def add_obj(content: str) -> int:
        objects.append(content)
        return len(objects)

    catalog_id = add_obj("<< /Type /Catalog /Pages 2 0 R >>")
    pages_id = add_obj("")
    font_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids = list()
    for page_lines in pages:
        stream_cmds = list(("BT", "/F1 11 Tf", "50 750 Td", "15 TL"))
        for line in page_lines:
            safe_line = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            stream_cmds.append(f"({safe_line}) Tj T*")
        stream_cmds.append("ET")
        stream_data = "\n".join(stream_cmds)
        content_id = add_obj(f"<< /Length {len(stream_data)} >>\nstream\n{stream_data}\nendstream")
        p_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox (0, 0, 612, 792) "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
        )
        page_ids.append(f"{p_id} 0 R")

    objects[pages_id - 1] = f"<< /Type /Pages /Kids ({' '.join(page_ids)}) /Count {len(page_ids)} >>"

    pdf_parts = list(("%PDF-1.4\n",))
    offsets = list((0,))
    for idx, obj in enumerate(objects, start=1):
        offsets.append(sum(len(p.encode("latin-1")) for p in pdf_parts))
        pdf_parts.append(f"{idx} 0 obj\n{obj}\nendobj\n")
