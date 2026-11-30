# ✨ DocuMind AI v2.0 — Full-PDF RAG Study & Document Engine

[![Streamlit App](https://streamlit.io)](https://streamlit.app)
![Python](https://shields.io)
![Streamlit](https://shields.io)
![OpenRouter](https://shields.io)

**DocuMind AI v2.0** is an AI-powered study workspace and document intelligence web application built with **Python** and **Streamlit**. It transforms multi-page PDFs, lecture notes, voice commands, and search topics into structured explanations, cheat sheets, interactive quizzes, flashcards, and exportable study documents.

🔗 **Live Demo:** https://documind-ai-hxdls3xqmypsehqfeacsyl.streamlit.app/

---

## 🚀 Key Features

- **📚 Full-PDF Retrieval-Augmented Generation (RAG):**
  - Parses entire multi-page PDF documents (`pypdf`) into overlapping text chunks with page metadata (`[Page X]`).
  - Ranks chunks against user queries using a custom **TF-IDF / log-frequency relevance retriever** and generates page-cited answers.
- **⚡ Real-Time Word-by-Word Streaming:**
  - Streams LLM responses token-by-token (`stream=True` via OpenRouter) using `st.write_stream` for near-instant perceived latency.
- **🔐 User Accounts & Persistent Study History:**
  - Built-in **SQLite3** authentication with **PBKDF2-HMAC-SHA256** salted password hashing and parameterized SQL queries.
  - Signed-in users can save generated study notes, reload previous sessions from the sidebar, delete individual records (`🗑️`), or clear all history (`🧹`).
- **🎙️ Multimodal Inputs:**
  - Supports keyword search, **Web Speech API** browser voice-to-text input, PDF file uploads, and raw pasted notes across 4 difficulty levels (*Beginner-Friendly*, *Intermediate*, *Expert*, *Exam Revision*).
- **🎯 Interactive Study Modes & RAG Follow-Up Chat:**
  - Generates **Step-by-Step Explanations**, **Exam Revision Notes**, **1-Page Cheat Sheets**, **Interactive Flip Flashcards**, **Scored 5-Question MCQs**, and context-grounded **Follow-Up Doubts** chat.
- **📥 One-Click Multi-Format Export & Audio:**
  - Exports study material directly to **PDF (`.pdf`)**, **Word Document (`.doc`)**, **Anki Flashcard Deck (`.csv`)**, **Markdown (`.md`)**, and **Plain Text (`.txt`)**, plus built-in browser Text-to-Speech (`🔊 Read Aloud`).

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend & UI** | Streamlit, Custom Glassmorphism CSS, HTML5 Web Speech & SpeechSynthesis APIs |
| **LLM & RAG Engine** | OpenRouter API (`openrouter/free`), PyPDF, Custom Python Chunking & TF-IDF Retriever |
| **Auth & Storage** | SQLite3 (`documind_users.db`), Python `hashlib` (`PBKDF2-HMAC-SHA256`) |
| **Document Exporters** | Pure-Python PDF 1.4 Binary Builder, HTML-to-DOC Generator, CSV Writer |

---

## 📂 Project Structure

```text
documind-ai/
├── app.py               # Main Streamlit application (Auth, RAG engine, UI, Exporters)
├── requirements.txt     # Python dependencies (streamlit, openrouter, pypdf, python-dotenv)
└── README.md            # Project documentation
```

---

## ⚙️ Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd documind-ai
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your API key:**
   Create `.streamlit/secrets.toml` (or `.env`) and add your free OpenRouter API key:
   ```toml
   OPENROUTER_API_KEY = "sk-or-v1-your-key-here"
   ```

4. **Launch the app:**
   ```bash
   streamlit run app.py
   ```

---

## 🔮 Future Production Roadmap (v3.0 Enterprise Scale)
- Migrate local SQLite storage to managed **PostgreSQL (Supabase)** + **pgvector** for persistent cloud vector search.
- Add **OAuth 2.0 / OTP Email Verification** for verified user onboarding.
- Implement async background workers for 500+ page textbook indexing.
-
