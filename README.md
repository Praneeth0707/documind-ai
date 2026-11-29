# 📚 DocuMind AI — Study & Quiz Assistant

An interactive AI-powered web application that converts multi-page PDF documents and raw study notes into beginner-friendly explanations, structured revision summaries, and practice multiple-choice questions (MCQs).

🔗 **Live App:** https://documind-ai-hxdls3xqmypsehqfeacsyl.streamlit.app/

---

## ✨ Features
- **Dual Input Modes:** Upload multi-page PDF documents (`PyPDF`) or paste raw lecture notes and syllabus topics.
- **3 AI Generation Modes:**
  - **Simple Step-by-Step Explanation:** Breaks down complex topics into easy-to-follow concepts.
  - **Structured Revision Notes:** Extracts key takeaways along with advantages and disadvantages.
  - **Practice Quiz Generator:** Creates 5 multiple-choice questions (MCQs) with answers for self-assessment.
- **Real-Time Token Tracking:** Displays token consumption (`total_tokens`) for every generated response.
- **Secure API Handling:** Uses `.env` locally and Streamlit Secrets in production to keep API credentials private.

---

## 🛠️ Tech Stack
- **Language:** Python
- **Frontend & Deployment:** Streamlit, Streamlit Community Cloud
- **AI Integration:** OpenRouter SDK (`openrouter/free`)
- **PDF Processing & Config:** PyPDF, Python-Dotenv

---

## 🚀 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd documind-ai
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your OpenRouter API key:**
   Create a `.env` file in the root directory and add:
   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```

5. **Start the application:**
   ```bash
   streamlit run app.py
   ```
