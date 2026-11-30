# ✨ DocuMind AI — Intelligent Voice & Study Workspace

**Live App (Version 2.0):** https://documind-ai-hxdls3xqmypsehqfeacsyl.streamlit.app/

DocuMind AI is an AI-powered study and document-analysis workspace built with **Python**, **Streamlit**, and the **OpenRouter API**. It transforms multi-page PDFs, lecture notes, and voice or text queries into structured revision guides, one-page cheat sheets, interactive flashcards, scored practice quizzes, and follow-up Q&A sessions.

---

## 🚀 Project Evolution: Version 1.0 vs. Version 2.0

This repository preserves both the initial MVP (**v1.0**) and the upgraded production release (**v2.0**) to demonstrate iterative product development:

| Feature | Version 1.0 (`versions/app_v1.py`) | Version 2.0 (`app.py` — Live App) |
| :--- | :--- | :--- |
| **User Interface** | Standard single-column Streamlit layout | Custom Glassmorphism UI with central search bar & `Simple` / `Medium` / `Advanced` depth controls |
| **Input Methods** | Basic text box or PDF upload | Browser **Voice Commands** (Web Speech API), central topic search, multi-page PDF parser, and long-notes input |
| **Study Modes** | 3 static text outputs | **6 interactive modes**: Step-by-Step Explanation, Exam Revision Notes, 1-Page Cheat Sheet, Flip Flashcards, Scored 5-Question Quiz & Code Examples |
| **Audio & Export** | Read on screen only | Built-in **Text-to-Speech Read Aloud**, one-click `.md` & `.txt` downloads, and context-aware **Follow-Up Q&A Chat** |
| **Architecture & Quota** | Direct API call on every click | `@st.cache_data` response caching (zero duplicate token usage) + optional BYOK (Bring Your Own Key) sidebar |

---

## 📂 Repository Structure

```text
documind-ai/
├── app.py                 # Version 2.0 — Live production app (Voice, PDF, Flashcards, Quiz & Chat)
├── versions/
│   └── app_v1.py          # Version 1.0 — Initial MVP release for version comparison
├── requirements.txt       # Python dependencies (streamlit, openrouter, pypdf, python-dotenv)
└── README.md              # Project documentation & version history
```

---

## ✨ Key Features (Version 2.0)

* **🎙️ Voice Command & Read Aloud:** Speak a topic or command directly into the search bar using the browser Web Speech API, or listen to generated study notes hands-free.
* **📄 Multi-Page PDF & Notes Engine:** Extracts text from uploaded PDFs (`PyPDF`) or pasted lecture notes with live page count, word count, and estimated reading time badges.
* **🎯 6 Targeted Study Generators:**
  1. **Step-by-Step Explanation** tailored to `Simple`, `Medium`, or `Advanced` difficulty.
  2. **Exam Revision Notes** with structured headings, key takeaways, and pros/cons.
  3. **1-Page Quick Cheat Sheet** for rapid last-minute revision.
  4. **Interactive Flashcards** with click-to-reveal Question & Answer cards.
  5. **Interactive Scored Quiz** with 5 clickable MCQs, instant grading, progress bar, and answer explanations.
  6. **Code & Real-World Examples** for technical and programming concepts.
* **💬 Context-Aware Follow-Up Chat:** Ask follow-up doubts grounded directly in your uploaded PDF or searched topic.
* **⬇️ Instant Exports & Quota Caching:** Download study guides as Markdown (`.md`) or plain text (`.txt`), backed by `@st.cache_data` to prevent redundant API calls.

---

## 🛠️ Tech Stack

* **Frontend & Framework:** Streamlit (Python) + Custom Glassmorphism CSS & Web Speech API
* **AI Integration:** OpenRouter SDK (`openrouter/free` model routing)
* **Document Processing:** `pypdf` for multi-page PDF text extraction
* **Configuration & Security:** `python-dotenv` & Streamlit Cloud Secrets

---

## 💻 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd documind-ai
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Add your OpenRouter API key** in a `.env` file:
   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```
4. **Launch Version 2.0 (or Version 1.0):**
   ```bash
   streamlit run app.py
   # Or run the initial MVP:
   streamlit run versions/app_v1.py
   ```
