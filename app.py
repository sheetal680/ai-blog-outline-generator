import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import re

# -------------------------------
# Load environment variables
# -------------------------------
load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")

# -------------------------------
# Page config
# -------------------------------
st.set_page_config(
    page_title="AI Blog Outline Generator",
    page_icon="📝",
    layout="centered"
)

st.title("📝 AI Blog Outline Generator")
st.caption("Generate clean, SEO-ready blog outlines using Mistral 7B")

# -------------------------------
# API key check
# -------------------------------
if not API_KEY:
    st.error("OPENROUTER_API_KEY not found in .env file")
    st.stop()

# -------------------------------
# OpenRouter client
# -------------------------------
client = OpenAI(
    api_key=API_KEY,
    base_url="https://openrouter.ai/api/v1",
    default_headers={
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "AI Blog Outline Generator"
    }
)

# -------------------------------
# UI inputs
# -------------------------------
st.divider()

topic = st.text_input(
    "📌 Blog Topic",
    placeholder="e.g. Why Every Startup Should Use AI Tools in 2025"
)

tone = st.selectbox(
    "🎯 Tone",
    ["Professional", "Conversational", "Persuasive", "Educational", "Storytelling"]
)

audience = st.selectbox(
    "👥 Target Audience",
    ["Beginners", "Intermediate Readers", "Experts", "Business Owners", "Students"]
)

generate_btn = st.button("🚀 Generate Outline")

# -------------------------------
# Helper: clean outline formatting
# -------------------------------
def clean_outline(text: str) -> str:
    # Remove duplicate H1 labels like "H1:" or "**H1:**"
    text = re.sub(r"\*?\*?H1:.*?\*?\*?\n?", "", text, flags=re.IGNORECASE)

    # Normalize headings
    text = re.sub(r"^##+\s*", "## ", text, flags=re.MULTILINE)
    text = re.sub(r"^###\s*H2:\s*", "## ", text, flags=re.IGNORECASE | re.MULTILINE)
    text = re.sub(r"^####\s*H3:\s*", "### ", text, flags=re.IGNORECASE | re.MULTILINE)

    return text.strip()

# -------------------------------
# Generate logic
# -------------------------------
if generate_btn:
    if topic.strip() == "":
        st.warning("Please enter a blog topic.")
    else:
        with st.spinner("Generating SEO-friendly outline..."):
            prompt = f"""
You are a professional SEO content strategist.

Create a clean, SEO-optimized blog outline.

STRICT RULES:
- Use ONE clear H1 (the blog title)
- Use H2 for main sections
- Use H3 for sub-points
- Do NOT write labels like "H1:", "H2:"
- Keep formatting clean and readable
- Include:
  • Introduction
  • 5–7 main sections
  • FAQ section (3–5 questions)
  • Conclusion with Call-to-Action

Blog topic: {topic}
Tone: {tone}
Target audience: {audience}

Return ONLY the outline.
"""

            try:
                response = client.chat.completions.create(
                    model="mistralai/mistral-7b-instruct",
                    messages=[
                        {"role": "system", "content": "You generate clean, professional blog outlines."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.6
                )

                raw_outline = response.choices[0].message.content
                final_outline = clean_outline(raw_outline)

                st.subheader("📄 Generated Blog Outline")
                st.markdown(final_outline)

                st.success("Outline generated successfully.")

            except Exception:
                st.error("Unable to generate outline right now. Please try again.")

# -------------------------------
# Footer
# -------------------------------
st.divider()
st.caption("Built with Streamlit + OpenRouter (Mistral 7B)")
