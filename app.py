import csv
import html
import io
import json
import math
import os
import re
from collections import Counter
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

st.set_page_config(page_title="DocuMind AI v3.0 | RAG Study Engine", page_icon="✨", layout="wide", initial_sidebar_state="collapsed")
load_dotenv()
default_api_key = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", "")

st.markdown("<style>@import url('https://googleapis.com');html,body,[class*='css']{font-family:'Inter',sans-serif;}header[data-testid='stHeader']{background:transparent!important;height:2rem!important;}.block-container{padding-top:0.5rem!important;padding-bottom:2rem!important;max-width:1150px!important;}.stApp{background:radial-gradient(circle at 15% 15%,rgba(99,102,241,0.26) 0%,transparent 45%),radial-gradient(circle at 85% 25%,rgba(6,182,212,0.22) 0%,transparent 45%),linear-gradient(135deg,#070b19 0%,#0d1326 55%,#080d1c 100%);color:#f1f5f9;}section[data-testid='stSidebar']{width:255px!important;min-width:255px!important;background:rgba(13,19,38,0.95)!important;}.hero-box{text-align:center;margin-bottom:0.8rem;}.v2-tag{display:inline-block;padding:3px 13px;border-radius:999px;background:rgba(16,185,129,0.18);border:1px solid rgba(16,185,129,0.50);color:#6ee7b7;font-size:0.75rem;font-weight:700;margin-bottom:4px;}.hero-title{font-size:2.1rem;font-weight:800;background:linear-gradient(90deg,#ffffff 0%,#a5b4fc 50%,#38bdf8 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;}.hero-sub{color:#94a3b8;font-size:0.9rem;margin-top:3px;}.glass-panel{background:rgba(255,255,255,0.045);backdrop-filter:blur(20px);border:1px solid rgba(255,255,255,0.12);border-radius:16px;padding:1.15rem;margin-top:0.85rem;}.stTextInput input,.stTextArea textarea,div[data-baseweb='select']>div{background:rgba(15,23,42,0.88)!important;border:1px solid rgba(56,189,248,0.42)!important;border-radius:12px!important;color:#ffffff!important;}section[data-testid='stFileUploader']{background:rgba(15,23,42,0.80)!important;border:1.5px dashed rgba(56,189,248,0.55)!important;border-radius:12px!important;padding:0.4rem!important;}div.stButton>button,div.stDownloadButton>button{background:linear-gradient(135deg,#4f46e5 0%,#0ea5e9 50%,#7c3aed 100%)!important;color:#ffffff!important;font-weight:700!important;border-radius:12px!important;border:1px solid rgba(255,255,255,0.30)!important;width:100%;height:42px;}.stat-pill{display:inline-block;background:rgba(99,102,241,0.18);border:1px solid rgba(129,140,248,0.36);border-radius:8px;padding:3px 10px;font-size:0.8rem;color:#c7d2fe;font-weight:600;margin-right:6px;margin-top:4px;}</style>", unsafe_allow_html=True)

st.sidebar.markdown("#### ⚙️ API & Reset")
custom_key = st.sidebar.text_input("Optional: OpenRouter Key", type="password", placeholder="sk-or-v1-...")
st.sidebar.caption("Free key: [openrouter.ai/keys](https://openrouter.ai)")
if st.sidebar.button("🔄 Clear All"):
    st.session_state.clear()
    st.rerun()

if "study_history" not in st.session_state:
    st.session_state["study_history"] = list()
if st.session_state["study_history"]:
    st.sidebar.markdown("#### 📜 Recent Study History")
    for idx, item in enumerate(reversed(st.session_state["study_history"])):
        if st.sidebar.button(f"📄 {item['title'][:26]}", key=f"hist_{idx}"):
            st.session_state["last_feature"] = item["feature"]
            st.session_state["last_reply"] = item["reply"]
            st.rerun()

api_key = custom_key.strip() if custom_key.strip() else default_api_key
st.markdown('<div class="hero-box"><span class="v2-tag">⚡ VERSION 3.0 • FULL-PDF RAG + STREAMING + STUDY HISTORY</span><h1 class="hero-title">DocuMind AI v3.0</h1><p class="hero-sub">Full-text PDF retrieval with page citations, real-time streaming answers, session history, and PDF/DOC/Anki export.</p></div>', unsafe_allow_html=True)

def build_rag_chunks(pages_list: list, raw_notes: str) -> list:
    chunks = list()
    for p_num, p_txt in pages_list:
        for i in range(0, len(p_txt), 1100):
            seg = p_txt[i : i + 1250].strip()
            if seg:
                chunks.append((f"Page {p_num}", seg))
    if not chunks and raw_notes.strip():
        for idx, i in enumerate(range(0, len(raw_notes), 1100), start=1):
            seg = raw_notes[i : i + 1250].strip()
            if seg:
                chunks.append((f"Section {idx}", seg))
    return chunks

def retrieve_top_chunks(query: str, chunks: list, top_k: int = 4) -> str:
    if not chunks:
        return ""
    if len(chunks) <= top_k or not query.strip():
        return "\n\n".join(f"[{src}] {txt}" for src, txt in chunks[:top_k])
    q_tokens = set(re.findall(r"\w+", query.lower()))
    scored = list()
    for idx, (src, txt) in enumerate(chunks):
        words = re.findall(r"\w+", txt.lower())
        tf = Counter(words)
        score = sum(math.log1p(tf[w]) for w in q_tokens if w in tf)
        scored.append((score, idx, src, txt))
    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen = sorted(scored[:top_k], key=lambda x: x[1])
    return "\n\n".join(f"[{src}] {txt}" for _, _, src, txt in chosen)

def stream_openrouter(prompt: str, key: str):
    client = OpenRouter(api_key=key)
    stream = client.chat.send(model="openrouter/free", messages=list(({"role": "user", "content": prompt},)), stream=True)
    for event in stream:
        delta = event.choices[0].delta.content if event.choices else None
        if delta:
            yield delta

@st.cache_data(show_spinner=False, ttl=3600)
def call_openrouter_json(prompt: str, key: str) -> str:
    client = OpenRouter(api_key=key)
    res = client.chat.send(model="openrouter/free", messages=list(({"role": "user", "content": prompt},)))
    return next(iter(res.choices)).message.content

def build_anki_csv_bytes(raw_text: str) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(("Front", "Back"))
    try:
        cards = json.loads(re.sub(r"```json|```", "", raw_text).strip())
        for c in cards:
            writer.writerow((c.get("front", ""), c.get("back", "")))
    except Exception:
        for line in raw_text.splitlines():
            if line.strip():
                writer.writerow(("Study Note", line.strip()))
    return buf.getvalue().encode("utf-8")

def build_word_doc_bytes(markdown_text: str) -> bytes:
    escaped = html.escape(markdown_text).replace("\n", "<br>")
    return f"<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word'><head><meta charset='utf-8'></head><body style='font-family:Calibri,Arial;font-size:12pt;line-height:1.6;'><h2>DocuMind AI v3.0</h2><hr><div>{escaped}</div></body></html>".encode("utf-8")

# END_PART_1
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

c1, c2, c3 = st.columns((2.4, 1.1, 0.8))
search_query = c1.text_input("Search", placeholder="🔍 Ask or search across your entire PDF or any topic...", label_visibility="collapsed")
level = c2.selectbox("Depth", ("🟢 Beginner-Friendly", "🟡 Intermediate", "🔴 Expert / Deep-Dive", "⚡ Exam Revision"), label_visibility="collapsed")
with c3:
    components.html('<button id="micBtn" onclick="startVoice()" style="width:100%;height:40px;border-radius:12px;border:1px solid rgba(56,189,248,0.55);background:linear-gradient(135deg,#0ea5e9,#6366f1);color:white;font-weight:700;font-family:Inter,sans-serif;font-size:13px;cursor:pointer;">🎙️ Voice</button><script>function startVoice(){const b=document.getElementById("micBtn");const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){b.innerText="Chrome/Edge";return;}const r=new SR();r.lang="en-IN";b.innerText="🔴 Listening";r.onresult=function(e){const t=e.results.item(0).item(0).transcript;b.innerText="✅ Done";const ins=window.parent.document.querySelectorAll("input[type=text]");if(ins.length>0){const el=ins.item(0);const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,"value").set;s.call(el,t);el.dispatchEvent(new Event("input",{bubbles:true}));}setTimeout(()=>{b.innerText="🎙️ Voice";},1500);};r.onerror=function(){b.innerText="🎙️ Retry";};r.start();}</script>', height=44)

col_pdf, col_txt, col_fmt = st.columns((1.2, 1.3, 1.0))
pdf_pages = list()
col_pdf.markdown("**📄 Add PDF File (Full-Book RAG)**")
uploaded_pdf = col_pdf.file_uploader("Add PDF", type=("pdf",), label_visibility="collapsed")
if uploaded_pdf is not None:
    reader = PdfReader(uploaded_pdf)
    for idx, pg in enumerate(reader.pages, start=1):
        txt = pg.extract_text() or ""
        if txt.strip():
            pdf_pages.append((idx, txt))
    if pdf_pages:
        col_pdf.success(f"✅ {uploaded_pdf.name} ({len(reader.pages)}p indexed)")
    else:
        col_pdf.warning("⚠️ Scanned PDF (no selectable text).")

col_txt.markdown("**📝 Paste Long Notes**")
pasted_notes = col_txt.text_area("Notes", height=88, placeholder="Paste lecture notes or syllabus...", label_visibility="collapsed")

col_fmt.markdown("**📚 Output Type**")
feature = col_fmt.selectbox("Format", ("📖 Step-by-Step Explanation", "📝 Exam Revision Notes", "⚡ 1-Page Cheat Sheet", "🗂️ Interactive Flashcards", "🎯 5-Question Quiz", "💻 Code & Examples"), label_visibility="collapsed")

rag_chunks = build_rag_chunks(pdf_pages, pasted_notes)
full_raw = "\n".join(t for _, t in pdf_pages) or pasted_notes.strip() or search_query.strip()

b1, b2, b3 = st.columns((1.2, 1.1, 1.1))
generate_btn = b1.button("✨ Generate", key="single_gen")
dl_format = b2.selectbox("Download Format", ("📕 PDF (.pdf)", "📘 Word DOC (.doc)", "🃏 Anki Cards (.csv)", "📝 Markdown (.md)", "📄 Text (.txt)"), label_visibility="collapsed")
export_text = st.session_state.get("last_reply") or full_raw or "DocuMind AI v3.0"
if "PDF" in dl_format:
    b3.download_button("⬇️ Download", data=build_simple_pdf_bytes(export_text), file_name="documind_notes.pdf", mime="application/pdf", key="dl_btn")
elif "DOC" in dl_format:
    b3.download_button("⬇️ Download", data=build_word_doc_bytes(export_text), file_name="documind_notes.doc", mime="application/msword", key="dl_btn")
elif "Anki" in dl_format:
    b3.download_button("⬇️ Download", data=build_anki_csv_bytes(export_text), file_name="documind_anki.csv", mime="text/csv", key="dl_btn")
elif "Markdown" in dl_format:
    b3.download_button("⬇️ Download", data=export_text, file_name="documind_notes.md", mime="text/markdown", key="dl_btn")
else:
    b3.download_button("⬇️ Download", data=export_text, file_name="documind_notes.txt", mime="text/plain", key="dl_btn")

if full_raw:
    wt = len(full_raw.split())
    pb = f'<span class="stat-pill">📄 {len(pdf_pages)}p • {len(rag_chunks)} RAG chunks</span>' if pdf_pages else ""
    qs_score = st.session_state.get("quiz_best")
    sb = f'<span class="stat-pill">🏆 Best Quiz: {qs_score}</span>' if qs_score else ""
    st.markdown(f'{pb}<span class="stat-pill">📝 {wt:,} words</span><span class="stat-pill">⏱️ ~{max(1, round(wt / 200))}m read</span>{sb}', unsafe_allow_html=True)

if generate_btn:
    if not api_key:
        st.error("🔑 Paste your OpenRouter API Key in the top-left `>>` sidebar first!")
    elif not full_raw:
        st.warning("Enter a topic, add a PDF file, or paste notes first!")
    else:
        st.session_state["rag_chunks"] = rag_chunks
        af = feature
        ql = search_query.lower()
        if not pdf_pages and not pasted_notes:
            if "quiz" in ql or "mcq" in ql:
                af = "🎯 5-Question Quiz"
            elif "flashcard" in ql:
                af = "🗂️ Interactive Flashcards"
            elif "cheat sheet" in ql or "summary" in ql:
                af = "⚡ 1-Page Cheat Sheet"
        context_block = retrieve_top_chunks(search_query or af, rag_chunks, top_k=4) if rag_chunks else search_query.strip()
        try:
            if "Quiz" in af:
                with st.spinner("Building 5-Question Quiz..."):
                    prompt = f"Level: {level}. Create 5 MCQs from the context below. Return ONLY valid JSON list with keys question, options (4 choices), answer, explanation:\n\n{context_block}"
                    reply = call_openrouter_json(prompt, api_key)
            elif "Flashcards" in af:
                with st.spinner("Generating Flashcard Deck..."):
                    prompt = f"Level: {level}. Create 6 flashcards from the context below. Return ONLY valid JSON list with keys front and back:\n\n{context_block}"
                    reply = call_openrouter_json(prompt, api_key)
            else:
                st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
                cite_rule = "Cite page numbers like [Page 2] when referencing document chunks." if pdf_pages else ""
                prompt = f"Format: {af}\nLevel: {level}\nQuestion/Focus: {search_query}\n{cite_rule}\nWrite clear, structured study notes:\n\n{context_block}"
                reply = st.write_stream(stream_openrouter(prompt, api_key))
                st.markdown("</div>", unsafe_allow_html=True)
            label = (search_query.strip() or (uploaded_pdf.name if uploaded_pdf else "Pasted Notes"))[:30]
            st.session_state["study_history"].append({"title": label, "feature": af, "reply": reply})
            st.session_state["last_feature"] = af
            st.session_state["last_reply"] = reply
            st.rerun()
        except Exception as e:
            st.error(f"Error: {e}")

if "last_reply" in st.session_state:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    t_out, t_chat = st.tabs(("✨ Generated Output", "💬 Follow-Up Doubts (RAG)"))
    s_feat = st.session_state["last_feature"]
    s_rep = st.session_state["last_reply"]
    speech = re.sub(r"[#*`{}]", " ", s_rep)[:2500].replace("\n", " ").replace("\r", " ")
    with t_out:
        components.html('<button onclick="togSpk()" id="spkBtn" style="padding:8px 18px;border-radius:12px;border:1px solid rgba(255,255,255,0.28);background:linear-gradient(135deg,#10b981,#0ea5e9);color:white;font-weight:700;font-family:Inter,sans-serif;font-size:13px;cursor:pointer;">🔊 Read Aloud</button><script>function togSpk(){const b=document.getElementById("spkBtn");if(window.speechSynthesis.speaking){window.speechSynthesis.cancel();b.innerText="🔊 Read Aloud";}else{const m=new SpeechSynthesisUtterance(' + json.dumps(speech) + ');m.onend=()=>{b.innerText="🔊 Read Aloud";};window.speechSynthesis.speak(m);b.innerText="⏹️ Stop";}}</script>', height=44)
    if "Quiz" in s_feat:
        t_out.subheader("🎯 Interactive Quiz")
        try:
            qs = json.loads(re.sub(r"```json|```", "", s_rep).strip())
            ans = dict()
            for i, q in enumerate(qs):
                t_out.markdown(f"**Q{i + 1}. {q['question']}**")
                ans[i] = t_out.radio(f"q_{i}", q["options"], index=None, key=f"qz_{i}", label_visibility="collapsed")
            if t_out.button("✅ Submit Score"):
                sc = sum(1 for i, q in enumerate(qs) if ans.get(i) == q["answer"])
                st.session_state["quiz_best"] = f"{sc}/{len(qs)}"
                for i, q in enumerate(qs):
                    if ans.get(i) == q["answer"]:
                        t_out.success(f"Q{i + 1}: Correct! ({q['answer']})")
                    else:
                        t_out.error(f"Q{i + 1}: Correct answer: **{q['answer']}**")
                t_out.info(f"🏆 Score: **{sc} / {len(qs)}**")
        except Exception:
            t_out.markdown(s_rep)
    elif "Flashcards" in s_feat:
        t_out.subheader("🗂️ Flashcards (Exportable to Anki CSV)")
        try:
            cards = json.loads(re.sub(r"```json|```", "", s_rep).strip())
            for i, c in enumerate(cards):
                t_out.expander(f"🃏 Card {i + 1}: {c['front']}").markdown(c["back"])
        except Exception:
            t_out.markdown(s_rep)
    else:
        t_out.markdown(s_rep)

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = list()
    for msg in st.session_state["chat_history"]:
        t_chat.chat_message(msg["role"]).markdown(msg["content"])
    doubt = t_chat.chat_input("Ask follow-up questions across any page of your PDF...")
    if doubt:
        st.session_state["chat_history"].append({"role": "user", "content": doubt})
        t_chat.chat_message("user").markdown(doubt)
        try:
            rel_ctx = retrieve_top_chunks(doubt, st.session_state.get("rag_chunks", list()), top_k=4)
            ans = t_chat.chat_message("assistant").write_stream(stream_openrouter(f"Cite page numbers like [Page X] when relevant.\nContext:\n{rel_ctx}\n\nQuestion: {doubt}", api_key))
            st.session_state["chat_history"].append({"role": "assistant", "content": ans})
        except Exception as e:
            t_chat.error(f"Error: {e}")
    st.markdown("</div>", unsafe_allow_html=True)

# END_V3_0
