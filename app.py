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
    page_title="DocuMind AI v2.1 | Voice & Study Workspace",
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

css_block = (
    "<style>"
    "@import url('https://googleapis.com');"
    "@keyframes slideDownIn { 0% { opacity: 0.25; transform: translateY(-14px); } 100% { opacity: 1; transform: translateY(0); } }"
    "html, body, [class*='css'] { font-family: 'Inter', sans-serif; }"
    "header[data-testid='stHeader'] { background: transparent !important; height: 2.1rem !important; }"
    ".block-container { padding-top: 0.6rem !important; padding-bottom: 2rem !important; max-width: 1180px !important; }"
    ".stApp { background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.26) 0%, transparent 45%), "
    "radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.22) 0%, transparent 45%), "
    "linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%); color: #f1f5f9; }"
    "section[data-testid='stSidebar'] { width: 245px !important; min-width: 245px !important; background: rgba(13, 19, 38, 0.95) !important; }"
    ".hero-box { text-align: center; margin-bottom: 0.85rem; animation: slideDownIn 0.4s ease-out; }"
    ".v2-tag { display: inline-block; padding: 4px 14px; border-radius: 999px; background: rgba(16, 185, 129, 0.18); "
    "border: 1px solid rgba(16, 185, 129, 0.50); color: #6ee7b7; font-size: 0.76rem; font-weight: 700; margin-bottom: 5px; }"
    ".hero-title { font-size: 2.25rem; font-weight: 800; background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%); "
    "-webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; }"
    ".hero-sub { color: #94a3b8; font-size: 0.93rem; margin-top: 4px; }"
    ".glass-panel { background: rgba(255, 255, 255, 0.045); backdrop-filter: blur(20px); border: 1px solid rgba(255, 255, 255, 0.12); "
    "border-radius: 18px; padding: 1.25rem 1.4rem; margin-top: 0.9rem; animation: slideDownIn 0.4s ease-out; }"
    ".stTextInput input { background: rgba(15, 23, 42, 0.90) !important; border: 1.5px solid rgba(56, 189, 248, 0.48) !important; "
    "border-radius: 14px !important; color: #ffffff !important; transition: all 0.25s ease !important; }"
    ".stTextInput input:focus { transform: translateY(3px) !important; border-color: #38bdf8 !important; }"
    ".stTextArea textarea, div[data-baseweb='select'] > div { background: rgba(15, 23, 42, 0.85) !important; "
    "border: 1px solid rgba(56, 189, 248, 0.36) !important; border-radius: 14px !important; color: #f8fafc !important; }"
    "section[data-testid='stFileUploader'] { background: rgba(15, 23, 42, 0.80) !important; "
    "border: 1.5px dashed rgba(56, 189, 248, 0.55) !important; border-radius: 14px !important; padding: 0.6rem !important; }"
    "div.stButton > button, div.stDownloadButton > button { background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important; "
    "color: #ffffff !important; font-weight: 700 !important; border-radius: 14px !important; "
    "border: 1px solid rgba(255, 255, 255, 0.30) !important; width: 100%; }"
    ".stat-pill { display: inline-block; background: rgba(99, 102, 241, 0.18); border: 1px solid rgba(129, 140, 248, 0.36); "
    "border-radius: 10px; padding: 4px 12px; font-size: 0.82rem; color: #c7d2fe; font-weight: 600; margin-right: 6px; margin-top: 6px; }"
    "</style>"
)
st.markdown(css_block, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("#### ⚙️ API & Reset")
    custom_key = st.text_input("Optional: OpenRouter Key", type="password", placeholder="sk-or-v1-...")
    st.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
    if st.button("🔄 Clear All"):
        for k in ("last_feature", "last_reply", "last_tokens", "doc_content", "chat_history"):
            st.session_state.pop(k, None)
        st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

hero_html = (
    '<div class="hero-box">'
    '<span class="v2-tag">✨ VERSION 2.1 • ALL CONTROLS ACTIVE</span>'
    '<h1 class="hero-title">DocuMind AI v2.1</h1>'
    '<p class="hero-sub">Speak or search any topic, upload multi-page PDFs, or paste long notes — generate notes, flashcards, quizzes & downloads.</p>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)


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
        "<html xmlns:o='urn:schemas-microsoft-com:office:office' "
        "xmlns:w='urn:schemas-microsoft-com:office:word'>"
        "<head><meta charset='utf-8'></head>"
        "<body style='font-family:Calibri,Arial;font-size:12pt;line-height:1.6;'>"
        f"<h2>DocuMind AI v2.1 — Study Notes</h2><hr><div>{escaped}</div></body></html>"
    )
    return doc_html.encode("utf-8")


def build_simple_pdf_bytes(text: str) -> bytes:
    clean = re.sub(r"[#*`]", "", text).encode("latin-1", "replace").decode("latin-1")
    raw_lines = list()
    for paragraph in clean.splitlines():
        if not paragraph.strip():
            raw_lines.append("")
            continue
        while len(paragraph) > 85:
            split_at = paragraph.rfind(" ", 0, 85)
            split_at = 85 if split_at == -1 else split_at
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
        cmds = list(("BT", "/F1 11 Tf", "50 750 Td", "15 TL"))
        for line in page_lines:
            safe = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            cmds.append(f"({safe}) Tj T*")
        cmds.append("ET")
        data = "\n".join(cmds)
        c_id = add_obj(f"<< /Length {len(data)} >>\nstream\n{data}\nendstream")
        p_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {c_id} 0 R >>"
        )
        page_ids.append(f"{p_id} 0 R")

    objects[pages_id - 1] = f"<< /Type /Pages /Kids [{' '.join(page_ids)}] /Count {len(page_ids)} >>"
    pdf_parts = list(("%PDF-1.4\n",))
    offsets = list((0,))
    for idx, obj in enumerate(objects, start=1):
        offsets.append(sum(len(p.encode("latin-1")) for p in pdf_parts))
        pdf_parts.append(f"{idx} 0 obj\n{obj}\nendobj\n")

    xref_offset = sum(len(p.encode("latin-1")) for p in pdf_parts)
    pdf_parts.append(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf_parts.append(f"{off:010d} 00000 n \n")
    pdf_parts.append(f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_offset}\n%%EOF")
    return "".join(pdf_parts).encode("latin-1")


c1, c2, c3 = st.columns((2.2, 1.1, 0.9))
with c1:
    search_query = st.text_input(
        "Search",
        placeholder="🔍 Search topic or command (e.g., 'Quiz on Python')...",
        label_visibility="collapsed",
        key="main_search_input",
    )
with c2:
    level = st.selectbox(
        "Depth",
        (
            "🟢 Beginner-Friendly (Simple)",
            "🟡 Intermediate (Medium)",
            "🔴 Expert / Deep-Dive (Hard)",
            "⚡ Exam Revision (Concise)",
        ),
        label_visibility="collapsed",
    )
with c3:
    voice_widget = (
        '<button id="micBtn" onclick="startVoice()" style="width:100%;height:42px;border-radius:14px;'
        'border:1px solid rgba(56,189,248,0.55);background:linear-gradient(135deg,#0ea5e9,#6366f1);'
        'color:white;font-weight:700;font-family:Inter,sans-serif;font-size:13.5px;cursor:pointer;">'
        '🎙️ Voice Command</button>'
        '<script>'
        'function startVoice(){'
        'const btn=document.getElementById("micBtn");'
        'const SR=window.SpeechRecognition||window.webkitSpeechRecognition;'
        'if(!SR){btn.innerText="Use Chrome/Edge";return;}'
        'const rec=new SR();rec.lang="en-IN";btn.innerText="🔴 Listening...";'
        'rec.onresult=function(e){'
        'const txt=e.results.item(0).item(0).transcript;btn.innerText="✅ Captured!";'
        'const inputs=window.parent.document.querySelectorAll("input[type=text]");'
        'if(inputs.length>0){const el=inputs.item(0);'
        'const setter=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,"value").set;'
        'setter.call(el,txt);el.dispatchEvent(new Event("input",{bubbles:true}));}'
        'setTimeout(()=>{btn.innerText="🎙️ Voice Command";},1800);};'
        'rec.onerror=function(){btn.innerText="🎙️ Try Again";};rec.start();}'
        '</script>'
    )
    components.html(voice_widget, height=46)
