import html
import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

st.set_page_config(page_title="DocuMind AI v2.5 | Voice & Study Workspace", page_icon="✨", layout="wide", initial_sidebar_state="collapsed")
load_dotenv()

default_api_key = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", "")

css_block = (
    "<style>"
    "@import url('https://googleapis.com');"
    "html, body, [class*='css'] { font-family: 'Inter', sans-serif; }"
    "header[data-testid='stHeader'] { background: transparent !important; height: 2rem !important; }"
    ".block-container { padding-top: 0.5rem !important; padding-bottom: 2rem !important; max-width: 1200px !important; }"
    ".stApp { background: radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.26) 0%, transparent 45%), "
    "radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.22) 0%, transparent 45%), "
    "linear-gradient(135deg, #070b19 0%, #0d1326 55%, #080d1c 100%); color: #f1f5f9; }"
    "section[data-testid='stSidebar'] { width: 245px !important; min-width: 245px !important; background: rgba(13, 19, 38, 0.95) !important; }"
    ".hero-box { text-align: center; margin-bottom: 0.7rem; }"
    ".v2-tag { display: inline-block; padding: 3px 13px; border-radius: 999px; background: rgba(16, 185, 129, 0.18); "
    "border: 1px solid rgba(16, 185, 129, 0.50); color: #6ee7b7; font-size: 0.75rem; font-weight: 700; margin-bottom: 4px; }"
    ".hero-title { font-size: 2.15rem; font-weight: 800; background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #38bdf8 100%); "
    "-webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; }"
    ".hero-sub { color: #94a3b8; font-size: 0.90rem; margin-top: 3px; }"
    ".glass-panel { background: rgba(255, 255, 255, 0.045); backdrop-filter: blur(20px); border: 1px solid rgba(255, 255, 255, 0.12); "
    "border-radius: 16px; padding: 1.15rem 1.3rem; margin-top: 0.8rem; }"
    ".stTextInput input { background: rgba(15, 23, 42, 0.90) !important; border: 1.5px solid rgba(56, 189, 248, 0.48) !important; "
    "border-radius: 12px !important; color: #ffffff !important; }"
    ".stTextArea textarea, div[data-baseweb='select'] > div { background: rgba(15, 23, 42, 0.85) !important; "
    "border: 1px solid rgba(56, 189, 248, 0.36) !important; border-radius: 12px !important; color: #f8fafc !important; }"
    "section[data-testid='stFileUploader'] { background: rgba(15, 23, 42, 0.80) !important; "
    "border: 1.5px dashed rgba(56, 189, 248, 0.55) !important; border-radius: 12px !important; padding: 0.45rem !important; }"
    "div.stButton > button, div.stDownloadButton > button { background: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 50%, #7c3aed 100%) !important; "
    "color: #ffffff !important; font-weight: 700 !important; border-radius: 12px !important; "
    "border: 1px solid rgba(255, 255, 255, 0.30) !important; width: 100%; }"
    ".stat-pill { display: inline-block; background: rgba(99, 102, 241, 0.18); border: 1px solid rgba(129, 140, 248, 0.36); "
    "border-radius: 8px; padding: 3px 10px; font-size: 0.80rem; color: #c7d2fe; font-weight: 600; margin-right: 6px; }"
    "</style>"
)
st.markdown(css_block, unsafe_allow_html=True)

st.sidebar.markdown("#### ⚙️ API & Reset")
custom_key = st.sidebar.text_input("Optional: OpenRouter Key", type="password", placeholder="sk-or-v1-...")
st.sidebar.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
if st.sidebar.button("🔄 Clear All"):
    st.session_state.clear()
    st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

st.markdown(
    '<div class="hero-box"><span class="v2-tag">✨ VERSION 2.5 • ZERO-INDENTATION EDITION</span>'
    '<h1 class="hero-title">DocuMind AI v2.5</h1>'
    '<p class="hero-sub">Search, speak, upload PDFs, paste long notes, generate study materials, and download in PDF or DOC.</p></div>',
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False, ttl=3600)
def call_openrouter_cached(prompt: str, key: str):
    client = OpenRouter(api_key=key)
    response = client.chat.send(model="openrouter/free", messages=list(({"role": "user", "content": prompt},)))
    first_choice = next(iter(response.choices))
    return first_choice.message.content, (response.usage.total_tokens if response.usage else 0)


def build_word_doc_bytes(markdown_text: str) -> bytes:
    escaped = html.escape(markdown_text).replace("\n", "<br>")
    doc_html = (
        "<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word'>"
        "<head><meta charset='utf-8'></head><body style='font-family:Calibri,Arial;font-size:12pt;line-height:1.6;'>"
        f"<h2>DocuMind AI v2.5 — Study Notes</h2><hr><div>{escaped}</div></body></html>"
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
        p_id = add_obj(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {c_id} 0 R >>")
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


c1, c2, c3, c4 = st.columns((2.1, 1.05, 0.85, 0.85))
search_query = c1.text_input("Search", placeholder="🔍 Ask or search (e.g., 'Help me with Python')...", label_visibility="collapsed")
level = c2.selectbox("Depth", ("🟢 Beginner-Friendly (Simple)", "🟡 Intermediate (Medium)", "🔴 Expert / Deep-Dive (Hard)", "⚡ Exam Revision (Concise)"), label_visibility="collapsed")
voice_widget = (
    '<button id="micBtn" onclick="startVoice()" style="width:100%;height:40px;border-radius:12px;'
    'border:1px solid rgba(56,189,248,0.55);background:linear-gradient(135deg,#0ea5e9,#6366f1);'
    'color:white;font-weight:700;font-family:Inter,sans-serif;font-size:13px;cursor:pointer;">🎙️ Voice</button>'
    '<script>function startVoice(){const b=document.getElementById("micBtn");const SR=window.SpeechRecognition||window.webkitSpeechRecognition;'
    'if(!SR){b.innerText="Chrome/Edge";return;}const r=new SR();r.lang="en-IN";b.innerText="🔴 Listening";'
    'r.onresult=function(e){const t=e.results.item(0).item(0).transcript;b.innerText="✅ Done";'
    'const ins=window.parent.document.querySelectorAll("input[type=text]");if(ins.length>0){const el=ins.item(0);'
    'const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,"value").set;s.call(el,t);el.dispatchEvent(new Event("input",{bubbles:true}));}'
    'setTimeout(()=>{b.innerText="🎙️ Voice";},1500);};r.onerror=function(){b.innerText="🎙️ Retry";};r.start();}</script>'
)
with c3:
    components.html(voice_widget, height=44)
top_generate_btn = c4.button("✨ Generate", key="top_gen_btn")

col_pdf, col_txt, col_fmt = st.columns((1.1, 1.2, 0.9))
pdf_text = ""
page_count = 0

col_pdf.markdown("**📄 Add PDF File**")
uploaded_pdf = col_pdf.file_uploader("Add PDF File", type=("pdf",), label_visibility="collapsed")
if uploaded_pdf is not None:
    reader = PdfReader(uploaded_pdf)
    page_count = len(reader.pages)
    for pg in reader.pages:
        pdf_text += pg.extract_text() or ""
    if pdf_text.strip():
        col_pdf.success(f"✅ {uploaded_pdf.name} ({page_count}p)")
    else:
        col_pdf.warning("⚠️ Scanned PDF (no selectable text).")

col_txt.markdown("**📝 Paste Long Notes / Syllabus**")
pasted_notes = col_txt.text_area("Notes", height=95, placeholder="Paste lecture notes or syllabus paragraphs...", label_visibility="collapsed")

col_fmt.markdown("**📚 Output Type & Action**")
feature = col_fmt.selectbox(
    "Format",
    (
        "📖 Step-by-Step Explanation",
        "📝 Exam Revision Notes",
        "⚡ 1-Page Quick Cheat Sheet",
        "🗂️ Interactive Flashcards",
        "🎯 5-Question Scored Quiz",
        "💻 Code & Examples",
    ),
