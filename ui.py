import streamlit as st
import requests
import os
from PIL import Image
import base64

# Page Configuration
st.set_page_config(
    page_title="Multimodal Avatar Tutor",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .tutor-card {
        background-color: #1e2130;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #3e4451;
        margin-bottom: 20px;
    }
    .quiz-section {
        background-color: #262730;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #00d4ff;
    }
</style>
""", unsafe_allow_html=True)

st.title("🚀 Multimodal Avatar Tutor (SEE → THINK → TALK)")
st.write("Upload an image (screenshot, diagram, or UI) and let the AI tutor explain it to you!")

# Sidebar
with st.sidebar:
    st.header("Settings")
    api_url = st.text_input("Backend API URL", value="http://localhost:8000")
    st.info("Ensure the FastAPI backend is running.")

# Layout: 2 Columns
col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("📸 Upload Vision")
    uploaded_file = st.file_uploader("Choose an image...", type=["png", "jpg", "jpeg", "webp"])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption='Uploaded Image', use_container_width=True)
        
        if st.button("Analyze & Explain"):
            with st.spinner("Tutor is thinking..."):
                try:
                    # Preparations for request
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    response = requests.post(f"{api_url}/explain", files=files)
                    
                    if response.status_code == 200:
                        st.session_state['result'] = response.json()
                        st.success("Tutor is ready!")
                    else:
                        st.error(f"Error: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"Connection failed: {str(e)}")

with col2:
    if 'result' in st.session_state:
        res = st.session_state['result']
        
        # Avatar Section
        st.subheader("👤 AI Avatar")
        avatar_data = res.get("avatar", {})
        if avatar_data.get("status") == "ready":
             # Displaying a placeholder video for now (as per requirements)
            st.video(avatar_data.get("video_url"), format="video/mp4", start_time=0)
            
        # Audio Section
        st.subheader("🔊 Hear the Tutor")
        audio_url = f"{api_url}{res.get('audio_url')}"
        st.audio(audio_url)

        # Content Sections
        st.markdown("### 🎓 Tutor's Explanation")
        st.markdown(f'<div class="tutor-card">{res.get("structured_explanation")}</div>', unsafe_allow_html=True)
        
        # Breakdown raw text if needed or just show the structured one
        # The prompt already structures it with Key Concepts, Analogy, etc.
        
    else:
        st.info("Upload an image and click 'Analyze & Explain' to see the tutor's insights.")

# Footer
st.divider()
st.markdown("Developed with ❤️ using Gemini 1.5 Flash & LangChain")
