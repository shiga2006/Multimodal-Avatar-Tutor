import streamlit as st
import requests
import os
from PIL import Image
import io

# ── Page Configuration ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multimodal Avatar Tutor",
    page_icon="🎓",
    layout="wide"
)

# ── Premium CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .main { background-color: #0e1117; color: #ffffff; }

    .stButton > button {
        width: 100%;
        border-radius: 12px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        border: none;
        transition: opacity 0.2s ease;
    }
    .stButton > button:hover { opacity: 0.88; }

    .tutor-card {
        background-color: #1a1d2e;
        padding: 22px 26px;
        border-radius: 16px;
        border: 1px solid #2e3250;
        margin-bottom: 18px;
        line-height: 1.75;
    }
    .badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 99px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .badge-image  { background: #1e3a5f; color: #60a5fa; }
    .badge-pdf    { background: #3a1e1e; color: #f87171; }
    .badge-text   { background: #1e3a2a; color: #4ade80; }
    .preview-box {
        background-color: #12151f;
        border-radius: 12px;
        padding: 16px;
        max-height: 250px;
        overflow-y: auto;
        font-size: 0.85rem;
        color: #94a3b8;
        border: 1px solid #2e3250;
        white-space: pre-wrap;
    }
    .stAudio { margin-top: 8px; }
    hr { border-color: #2e3250 !important; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🚀 Multimodal Avatar Tutor")
st.markdown("#### SEE → THINK → TALK  |  Upload an image, PDF, or text file")

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    api_url = st.text_input("Backend API URL", value="http://localhost:8000")
    st.markdown("---")
    st.markdown("**Supported Inputs**")
    st.markdown("🖼️ Images: PNG, JPG, JPEG, WEBP")
    st.markdown("📄 Documents: PDF, TXT, MD")
    st.markdown("---")
    st.info("Ensure the FastAPI backend is running:\n\n`uvicorn app:app --reload`")

# ── Layout ────────────────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("📂 Upload Content")
    uploaded_file = st.file_uploader(
        "Choose a file...",
        type=["png", "jpg", "jpeg", "webp", "pdf", "txt", "md"]
    )

    if uploaded_file is not None:
        file_ext = uploaded_file.name.rsplit(".", 1)[-1].lower()

        # ── Preview based on type ─────────────────────────────────────
        if file_ext in ["png", "jpg", "jpeg", "webp"]:
            image = Image.open(uploaded_file)
            st.image(image, caption=f"📸 {uploaded_file.name}", use_container_width=True)
            badge_html = '<span class="badge badge-image">🖼️ IMAGE</span>'

        elif file_ext == "pdf":
            badge_html = '<span class="badge badge-pdf">📄 PDF</span>'
            st.markdown(badge_html, unsafe_allow_html=True)
            st.markdown(f"**File:** `{uploaded_file.name}`")
            st.markdown(f"**Size:** `{uploaded_file.size / 1024:.1f} KB`")
            badge_html = ""  # already shown

        else:  # txt, md
            badge_html = '<span class="badge badge-text">📝 TEXT</span>'
            st.markdown(badge_html, unsafe_allow_html=True)
            raw_text = uploaded_file.read().decode("utf-8", errors="replace")
            uploaded_file.seek(0)  # reset for upload
            preview = raw_text[:800] + ("..." if len(raw_text) > 800 else "")
            st.markdown(f'<div class="preview-box">{preview}</div>', unsafe_allow_html=True)
            badge_html = ""

        st.markdown("")
        if st.button("🎓 Analyze & Explain", key="analyze_btn"):
            with st.spinner("⏳ Tutor is thinking… Local LLMs can take 2–5 minutes on CPU. Please wait!"):
                try:
                    uploaded_file.seek(0)
                    files = {
                        "file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)
                    }
                    # Timeout set high — local CPU inference can take 3-8 min for large inputs
                    response = requests.post(f"{api_url}/explain", files=files, timeout=600)

                    if response.status_code == 200:
                        st.session_state["result"] = response.json()
                        st.success("✅ Tutor is ready!")
                    else:
                        err = response.json() if response.headers.get("content-type", "").startswith("application/json") else {"detail": response.text}
                        st.error(f"Backend Error {response.status_code}: {err.get('detail', response.text)}")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot reach the backend. Is `uvicorn app:app --reload` running?")
                except Exception as e:
                    st.error(f"Unexpected error: {str(e)}")

with col2:
    if "result" in st.session_state:
        res = st.session_state["result"]
        input_type = res.get("input_type", "unknown")

        type_labels = {"image": "🖼️ Image", "pdf": "📄 PDF", "text": "📝 Text"}
        st.markdown(f"**Input Type:** {type_labels.get(input_type, input_type.title())}")

        # ── Extracted Content Preview ─────────────────────────────────
        extracted = res.get("extracted_content", "")
        if extracted and input_type != "image":
            with st.expander("📋 Extracted Content Preview"):
                st.markdown(f'<div class="preview-box">{extracted}</div>', unsafe_allow_html=True)
        elif input_type == "image":
            with st.expander("👁️ What the Vision Model Saw"):
                st.markdown(f'<div class="preview-box">{extracted}</div>', unsafe_allow_html=True)

        # ── Audio ─────────────────────────────────────────────────────
        if res.get("audio_url"):
            st.subheader("🔊 Hear the Tutor")
            audio_url = f"{api_url}{res.get('audio_url')}"
            st.audio(audio_url)

        # ── Avatar ────────────────────────────────────────────────────
        avatar_data = res.get("avatar", {})
        if avatar_data.get("status") == "ready" and avatar_data.get("video_url"):
            st.subheader("👤 AI Avatar")
            st.video(avatar_data.get("video_url"), format="video/mp4", start_time=0)

        # ── Main Explanation ──────────────────────────────────────────
        st.markdown("### 🎓 Tutor's Explanation")
        explanation = res.get("structured_explanation", "No explanation generated.")
        st.markdown(
            f'<div class="tutor-card">{explanation}</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown("""
        <div class="tutor-card" style="text-align:center; padding: 40px;">
            <h3>👆 Upload a file to get started</h3>
            <p style="color:#64748b;">
                Supports images (PNG/JPG/WEBP), PDFs, and plain text files.<br><br>
                The AI tutor will explain the content with key concepts,
                analogies, a quick quiz, and a summary.
            </p>
        </div>
        """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("Developed with ❤️ using **Ollama (llama3.2-vision + llama3.2)** & **LangChain**")
