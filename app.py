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

try:
    secret_key = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    secret_key = None

default_api_key = os.getenv("OPENROUTER_API_KEY") or secret_key or ""

st.set_page_config(
    page_title="DocuMind AI v2.0 | Voice & Study Workspace",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    "<style>"
    "@import url('https://googleapis.com');"
    "@keyframes slideDown { from { opacity: 0.3; transform: translateY(-12px); } to { opacity: 1; transform: translateY(0); } }"
    "html, body, [class*='css'] { font-family: 'Inter', sans-serif; }"
    "header[data-testid='stHeader'] { background: transparent !important; height: 2rem !important; }"
    ".block-container { padding-top: 0.6rem !important; max-width: 1160px !important; }"
    ".stApp { background: linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%); color: #f1f5f9; }"
    "section[data-testid='stSidebar'] { width: 240px !important; min-width: 240px !important; background: rgba(13, 19, 38, 0.95) !important; }"
    ".hero-box { text-align: center; margin-bottom: 0.8rem; animation: slideDown 0.4s ease-out; }"
    ".v2-tag { display: inline-block; padding: 4px 14px; border-radius: 999px; background: rgba(16, 185, 129, 0.18); border: 1px solid rgba(16, 185, 129, 0.5); color: #6ee7b7; font-size: 0.76rem; font-weight: 700; margin-bottom: 4px; }"
    ".hero-title { font-size: 2.2rem; font-weight: 800; background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; }"
    ".hero-sub { color: #94a3b8; font-size: 0.92rem; margin-top: 4px; }"
    ".glass-panel { background: rgba(255, 255, 255, 0.04); backdrop-filter: blur(18px); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 18px; padding: 1.2rem; margin-top: 0.8rem; animation: slideDown 0.4s ease-out; }"
    ".stTextInput input { background: rgba(15, 23, 42, 0.9) !important; border: 1.5px solid rgba(56, 189, 248, 0.5) !important; border-radius: 14px !important; color: #ffffff !important; transition: transform 0.25s ease !important; }"
    ".stTextInput input:focus { transform: translateY(3px) !important; border-color: #38bdf8 !important; box-shadow: 0 0 18px rgba(56, 189, 248, 0.45) !important; }"
    ".stTextArea textarea, div[data-baseweb='select'] > div { background: rgba(15, 23, 42, 0.85) !important; border: 1px solid rgba(56, 189, 248, 0.35) !important; border-radius: 14px !important; color: #f8fafc !important; }"
    "section[data-testid='stFileUploader'] { background: rgba(15, 23, 42, 0.8) !important; border: 1.5px dashed rgba(56, 189, 248, 0.55) !important; border-radius: 14px !important; padding: 0.5rem !important; }"
    "div.stButton > button, div.stDownloadButton > button { background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important; color: #ffffff !important; font-weight: 700 !important; border-radius: 14px !important; border: 1px solid rgba(255, 255, 255, 0.28) !important; width: 100%; transition: transform 0.2s ease !important; }"
    "div.stButton > button:hover, div.stDownloadButton > button:hover { transform: translateY(-2px) !important; }"
    ".stat-pill { display: inline-block; background: rgba(99, 102, 241, 0.2); border: 1px solid rgba(129, 140, 248, 0.38); border-radius: 10px; padding: 4px 12px; font-size: 0.82rem; color: #c7d2fe; font-weight: 600; margin-right: 6px; margin-top: 6px; }"
    "</style>",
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
    '<div class="hero-box">'
    '<span class="v2-tag">✨ VERSION 2.0 • LIVE STUDY ENGINE</span>'
    '<h1 class="hero-title">DocuMind AI v2.0</h1>'
    '<p class="hero-sub">Speak or search any topic, upload multi-page PDFs, or paste long notes — generate notes, flashcards, quizzes & downloads.</p>'
    '</div>',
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
    return first_choice.message.content, (response.usage.total_tokens if response.usage else 0)


def build_word_doc_bytes(markdown_text: str) -> bytes:
    escaped = html.escape(markdown_text).replace("\n", "<br>")
    doc_html = (
        "<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word'>"
        "<head><meta charset='utf-8'></head><body style='font-family:Calibri,Arial;font-size:12pt;'>"
        f"<h2>DocuMind AI v2.0 — Study Notes</h2><hr><div>{escaped}</div></body></html>"
    )
    return doc_html.encode("utf-8")


def build_simple_pdf_bytes(text: str) -> bytes:
    clean = re.sub(r"[#*`]", "", text).encode("latin-1", "replace").decode("latin-1")
    lines = list()
    for p in clean.splitlines():
        while len(p) > 85:
            idx = p.rfind(" ", 0, 85)
            idx = 85 if idx == -1 else idx
            lines.append(p[:idx])
            p = p[idx:].lstrip()
        lines.append(p)
    pages = list(lines[i : i + 45] for i in range(0, max(1, len(lines)), 45))
    objs = list()

    def add(s: str) -> int:
        objs.append(s)
        return len(objs)

    cat_id = add("<< /Type /Catalog /Pages 2 0 R >>")
    pages_id = add("")
    font_id = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    p_refs = list()
    for pg in pages:
        cmds = list(("BT", "/F1 11 Tf", "50 750 Td", "15 TL"))
        for ln in pg:
            safe = ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            cmds.append(f"({safe}) Tj T*")
        cmds.append("ET")
        data = "\n".join(cmds)
        c_id = add(f"<< /Length {len(data)} >>\nstream\n{data}\nendstream")
        p_id = add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {c_id} 0 R >>")
        p_refs.append(f"{p_id} 0 R")
    objs[pages_id - 1] = f"<< /Type /Pages /Kids [{' '.join(p_refs)}] /Count {len(p_refs)} >>"
    out = list(("%PDF-1.4\n",))
    offs = list((0,))
    for i, o in enumerate(objs, 1):
        offs.append(sum(len(x.encode("latin-1")) for x in out))
        out.append(f"{i} 0 obj\n{o}\nendobj\n")
    xref = sum(len(x.encode("latin-1")) for x in out)
    out.append(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n")
    for off in offs[1:]:
        out.append(f"{off:010d} 00000 n \n")
    out.append(f"trailer\n<< /Size {len(objs) + 1} /Root {cat_id} 0 R >>\nstartxref\n{xref}\n%%EOF")
    return "".join(out).encode("latin-1")


# ==============================================================================
# 1. SEARCH BAR + EDGE ARROW LEVEL DROPDOWN + VOICE SEARCH
# ==============================================================================
c1, c2, c3 = st.columns(3)
with c1:
    search_query = st.text_input("Search", placeholder="🔍 Search topic or command (e.g., 'Quiz on Python')...", label_visibility="collapsed")
with c2:
    level = st.selectbox(
        "Level",
        ("🟢 Beginner-Friendly (Simple)", "🟡 Intermediate (Medium)", "🔴 Expert / Deep-Dive (Hard)", "⚡ Exam Revision (Concise)"),
        label_visibility="collapsed",
    )
with c3:
    voice_html = (
        '<button id="micBtn" onclick="startVoice()" style="width:100%;height:40px;border-radius:14px;'
        'border:1px solid rgba(56,189,248,0.5);background:linear-gradient(135deg,#0ea5e9,#6366f1);'
        'color:white;font-weight:700;font-family:Inter,sans-serif;font-size:13.5px;cursor:pointer;">'
        '🎙️ Voice Search</button>'
        '<script>function startVoice(){const b=document.getElementById("micBtn");'
        'const SR=window.SpeechRecognition||window.webkitSpeechRecognition;'
        'if(!SR){b.innerText="Use Chrome/Edge";return;}const r=new SR();r.lang="en-IN";'
        'b.innerText="🔴 Listening...";r.onresult=function(e){const t=e.results.item(0).item(0).transcript;'
        'b.innerText="✅ Heard!";const inp=window.parent.document.querySelectorAll("input[type=text]");'
        'if(inp.length>0){const el=inp.item(0);const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,"value").set;'
        's.call(el,t);el.dispatchEvent(new Event("input",{bubbles:true}));}'
        'setTimeout(()=>{b.innerText="🎙️ Voice Search";},1800);};r.onerror=function(){b.innerText="🎙️ Try Again";};r.start();}</script>'
    )
    components.html(voice_html, height=44)

# ==============================================================================
# 2. PDF UPLOADER & PASTE LONG NOTES
# ==============================================================================
col_pdf, col_txt = st.columns(2)
pdf_text = ""
page_count = 0

with col_pdf:
    st.markdown("##### 📄 Upload PDF Document")
    uploaded_pdf = st.file_uploader("Upload PDF", type=("pdf",), label_visibility="collapsed")
    if uploaded_pdf is not None:
        try:
            reader = PdfReader(uploaded_pdf)
            page_count = len(reader.pages)
