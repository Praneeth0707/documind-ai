import html
import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

st.set_page_config(page_title="DocuMind AI v2.8", page_icon="✨", layout="wide", initial_sidebar_state="collapsed")
load_dotenv()
default_api_key = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", "")

st.markdown("<style>@import url('https://googleapis.com');html,body,[class*='css']{font-family:'Inter',sans-serif;}header[data-testid='stHeader']{background:transparent!important;height:2rem!important;}.block-container{padding-top:0.5rem!important;padding-bottom:2rem!important;max-width:1150px!important;}.stApp{background:radial-gradient(circle at 15% 15%,rgba(99,102,241,0.26) 0%,transparent 45%),radial-gradient(circle at 85% 25%,rgba(6,182,212,0.22) 0%,transparent 45%),linear-gradient(135deg,#070b19 0%,#0d1326 55%,#080d1c 100%);color:#f1f5f9;}section[data-testid='stSidebar']{width:245px!important;min-width:245px!important;background:rgba(13,19,38,0.95)!important;}.hero-box{text-align:center;margin-bottom:0.8rem;}.v2-tag{display:inline-block;padding:3px 13px;border-radius:999px;background:rgba(16,185,129,0.18);border:1px solid rgba(16,185,129,0.50);color:#6ee7b7;font-size:0.75rem;font-weight:700;margin-bottom:4px;}.hero-title{font-size:2.1rem;font-weight:800;background:linear-gradient(90deg,#ffffff 0%,#a5b4fc 50%,#38bdf8 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;}.hero-sub{color:#94a3b8;font-size:0.9rem;margin-top:3px;}.glass-panel{background:rgba(255,255,255,0.045);backdrop-filter:blur(20px);border:1px solid rgba(255,255,255,0.12);border-radius:16px;padding:1.15rem;margin-top:0.85rem;}.stTextInput input,.stTextArea textarea,div[data-baseweb='select']>div{background:rgba(15,23,42,0.88)!important;border:1px solid rgba(56,189,248,0.42)!important;border-radius:12px!important;color:#ffffff!important;}section[data-testid='stFileUploader']{background:rgba(15,23,42,0.80)!important;border:1.5px dashed rgba(56,189,248,0.55)!important;border-radius:12px!important;padding:0.4rem!important;}div.stButton>button,div.stDownloadButton>button{background:linear-gradient(135deg,#4f46e5 0%,#0ea5e9 50%,#7c3aed 100%)!important;color:#ffffff!important;font-weight:700!important;border-radius:12px!important;border:1px solid rgba(255,255,255,0.30)!important;width:100%;height:42px;}.stat-pill{display:inline-block;background:rgba(99,102,241,0.18);border:1px solid rgba(129,140,248,0.36);border-radius:8px;padding:3px 10px;font-size:0.8rem;color:#c7d2fe;font-weight:600;margin-right:6px;margin-top:4px;}</style>", unsafe_allow_html=True)

st.sidebar.markdown("#### ⚙️ API & Reset")
custom_key = st.sidebar.text_input("Optional: OpenRouter Key", type="password", placeholder="sk-or-v1-...")
st.sidebar.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
if st.sidebar.button("🔄 Clear All"):
    st.session_state.clear()
    st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key

st.markdown('<div class="hero-box"><span class="v2-tag">✨ VERSION 2.8 • CLEAN MINIMAL WORKSPACE</span><h1 class="hero-title">DocuMind AI v2.8</h1><p class="hero-sub">Search, speak, add PDF files, paste notes, generate study materials, and export in one click.</p></div>', unsafe_allow_html=True)

@st.cache_data(show_spinner=False, ttl=3600)
def call_openrouter_cached(prompt: str, key: str):
    client = OpenRouter(api_key=key)
    response = client.chat.send(model="openrouter/free", messages=list(({"role": "user", "content": prompt},)))
    first_choice = next(iter(response.choices))
    return first_choice.message.content, (response.usage.total_tokens if response.usage else 0)

def build_word_doc_bytes(markdown_text: str) -> bytes:
    escaped = html.escape(markdown_text).replace("\n", "<br>")
    return f"<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word'><head><meta charset='utf-8'></head><body style='font-family:Calibri,Arial;font-size:12pt;line-height:1.6;'><h2>DocuMind AI</h2><hr><div>{escaped}</div></body></html>".encode("utf-8")

def build_simple_pdf_bytes(text: str) -> bytes:
    clean = re.sub(r"[#*`]", "", text).encode("latin-1", "replace").decode("latin-1")
    raw_lines = list()
    for p in clean.splitlines():
        if not p.strip():
            raw_lines.append("")
            continue
        while len(p) > 85:
            sp = p.rfind(" ", 0, 85)
            sp = 85 if sp == -1 else sp
            raw_lines.append(p[:sp])
            p = p[sp:].lstrip()
        raw_lines.append(p)
    pages = list(raw_lines[i : i + 45] for i in range(0, max(1, len(raw_lines)), 45))
    objs = list()
    def add_o(c: str) -> int:
        objs.append(c)
        return len(objs)
    cat_id = add_o("<< /Type /Catalog /Pages 2 0 R >>")
    pgs_id = add_o("")
    fnt_id = add_o("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    p_ids = list()
    for pl in pages:
        cmds = list(("BT", "/F1 11 Tf", "50 750 Td", "15 TL"))
        for ln in pl:
            safe = ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            cmds.append(f"({safe}) Tj T*")
        cmds.append("ET")
        dt = "\n".join(cmds)
        c_id = add_o(f"<< /Length {len(dt)} >>\nstream\n{dt}\nendstream")
        p_id = add_o(f"<< /Type /Page /Parent {pgs_id} 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 {fnt_id} 0 R >> >> /Contents {c_id} 0 R >>")
        p_ids.append(f"{p_id} 0 R")
    objs[pgs_id - 1] = f"<< /Type /Pages /Kids [{' '.join(p_ids)}] /Count {len(p_ids)} >>"
    parts = list(("%PDF-1.4\n",))
    offs = list((0,))
    for idx, o in enumerate(objs, start=1):
        offs.append(sum(len(x.encode("latin-1")) for x in parts))
        parts.append(f"{idx} 0 obj\n{o}\nendobj\n")
    xref = sum(len(x.encode("latin-1")) for x in parts)
    parts.append(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n")
    for o in offs[1:]:
        parts.append(f"{o:010d} 00000 n \n")
    parts.append(f"trailer\n<< /Size {len(objs) + 1} /Root {cat_id} 0 R >>\nstartxref\n{xref}\n%%EOF")
    return "".join(parts).encode("latin-1")

# ROW 1: SEARCH + DEPTH ARROW + VOICE
c1, c2, c3 = st.columns((2.4, 1.1, 0.8))
search_query = c1.text_input("Search", placeholder="🔍 Ask or search any topic (e.g., 'Help me with Python')...", label_visibility="collapsed")
level = c2.selectbox("Depth", ("🟢 Beginner-Friendly", "🟡 Intermediate", "🔴 Expert / Deep-Dive", "⚡ Exam Revision"), label_visibility="collapsed")
with c3:
    components.html('<button id="micBtn" onclick="startVoice()" style="width:100%;height:40px;border-radius:12px;border:1px solid rgba(56,189,248,0.55);background:linear-gradient(135deg,#0ea5e9,#6366f1);color:white;font-weight:700;font-family:Inter,sans-serif;font-size:13px;cursor:pointer;">🎙️ Voice</button><script>function startVoice(){const b=document.getElementById("micBtn");const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){b.innerText="Chrome/Edge";return;}const r=new SR();r.lang="en-IN";b.innerText="🔴 Listening";r.onresult=function(e){const t=e.results.item(0).item(0).transcript;b.innerText="✅ Done";const ins=window.parent.document.querySelectorAll("input[type=text]");if(ins.length>0){const el=ins.item(0);const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,"value").set;s.call(el,t);el.dispatchEvent(new Event("input",{bubbles:true}));}setTimeout(()=>{b.innerText="🎙️ Voice";},1500);};r.onerror=function(){b.innerText="🎙️ Retry";};r.start();}</script>', height=44)

# ROW 2: ADD PDF FILE + PASTE LONG NOTES + OUTPUT TYPE
col_pdf, col_txt, col_fmt = st.columns((1.2, 1.3, 1.0))
pdf_text = ""
page_count = 0
col_pdf.markdown("**📄 Add PDF File**")
uploaded_pdf = col_pdf.file_uploader("Add PDF", type=("pdf",), label_visibility="collapsed")
if uploaded_pdf is not None:
    reader = PdfReader(uploaded_pdf)
    page_count = len(reader.pages)
    for pg in reader.pages:
        pdf_text += pg.extract_text() or ""
    if pdf_text.strip():
        col_pdf.success(f"✅ {uploaded_pdf.name} ({page_count}p)")
    else:
        col_pdf.warning("⚠️ Scanned PDF (no selectable text).")

col_txt.markdown("**📝 Paste Long Notes**")
pasted_notes = col_txt.text_area("Notes", height=88, placeholder="Paste lecture notes or syllabus...", label_visibility="collapsed")

col_fmt.markdown("**📚 Output Type**")
feature = col_fmt.selectbox("Format", ("📖 Step-by-Step Explanation", "📝 Exam Revision Notes", "⚡ 1-Page Cheat Sheet", "🗂️ Interactive Flashcards", "🎯 5-Question Quiz", "💻 Code & Examples"), label_visibility="collapsed")

final_input = pdf_text.strip() or pasted_notes.strip() or search_query.strip()

# ROW 3: SINGLE GENERATE BUTTON (BELOW ADD PDF) + FORMAT ARROW DROPDOWN + SINGLE DOWNLOAD BUTTON
b1, b2, b3 = st.columns((1.2, 1.1, 1.1))
generate_btn = b1.button("✨ Generate", key="single_gen")
dl_format = b2.selectbox("Download Format", ("📕 PDF (.pdf)", "📘 Word DOC (.doc)", "📝 Markdown (.md)", "📄 Text (.txt)"), label_visibility="collapsed")
export_text = st.session_state.get("last_reply") or final_input or "DocuMind AI — Study Notes"
if "PDF" in dl_format:
    b3.download_button("⬇️ Download", data=build_simple_pdf_bytes(export_text), file_name="documind_notes.pdf", mime="application/pdf", key="dl_btn")
elif "DOC" in dl_format:
    b3.download_button("⬇️ Download", data=build_word_doc_bytes(export_text), file_name="documind_notes.doc", mime="application/msword", key="dl_btn")
elif "Markdown" in dl_format:
    b3.download_button("⬇️ Download", data=export_text, file_name="documind_notes.md", mime="text/markdown", key="dl_btn")
else:
    b3.download_button("⬇️ Download", data=export_text, file_name="documind_notes.txt", mime="text/plain", key="dl_btn")

if final_input:
