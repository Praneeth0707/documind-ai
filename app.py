import os
import streamlit as st
from dotenv import load_dotenv
from openrouter import OpenRouter
from pypdf import PdfReader

# Load API key (works both on your laptop .env and on free Streamlit Cloud)
load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", None)

st.set_page_config(page_title="DocuMind AI | Study & Quiz Assistant", page_icon="📚")
st.title("📚 DocuMind AI - Study & Quiz Assistant")
st.write("Turn any PDF or study topic into simple notes, summaries, or practice MCQs — 100% Free!")

if not api_key:
    st.error("API Key missing! Please add OPENROUTER_API_KEY in .env or Streamlit Secrets.")
    st.stop()

# Choose input method
mode = st.radio("Step 1: Choose how to enter your study material", ["Type / Paste Notes", "Upload a PDF"])
content = ""

if mode == "Type / Paste Notes":
    content = st.text_area("Paste your notes or type any topic (e.g., 'Database Normalization'):", height=160)
else:
    uploaded_pdf = st.file_uploader("Upload your PDF notes or syllabus", type=["pdf"])
    if uploaded_pdf:
        reader = PdfReader(uploaded_pdf)
        for page in reader.pages:
            content += page.extract_text() or ""
        st.success(f"Successfully read {len(reader.pages)} pages!")

# Choose output format
goal = st.selectbox(
    "Step 2: What do you want the AI to create?",
    [
        "Simple Step-by-Step Explanation (Beginner Friendly)",
        "Revision Notes (Key Points + Advantages & Disadvantages)",
        "5 Practice MCQs with Answers",
    ],
)

# Generate button
if st.button("✨ Generate Now"):
    if not content.strip():
        st.warning("Please type a topic or upload a PDF first!")
    else:
        with st.spinner("Generating with Free OpenRouter AI..."):
            prompt = f"Task: {goal}\n\nStudy Material:\n{content[:6000]}"
            with OpenRouter(api_key=api_key) as client:
                response = client.chat.send(
                    model="openrouter/free",
                    messages=[{"role": "user", "content": prompt}],
                )
            st.subheader("Result:")
            st.markdown(response.choices[0].message.content)

            if response.usage:
                st.caption(f"Tokens used: {response.usage.total_tokens}")