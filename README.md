# 🚀 Multimodal Avatar Tutor — SEE → THINK → TALK (Local Version)

A complete AI system that uses **Ollama** and **LangChain** to understand images locally, reason about them as a tutor, and provide a verbal/visual explanation.

## 🏗️ Architecture

```mermaid
graph TD
    User([User]) -->|Uploads Image| UI[Streamlit Frontend]
    UI -->|API Request| Backend[FastAPI Backend]
    Backend -->|Local Vision| OllamaV[Ollama: llama3.2-vision]
    OllamaV -->|Text Description| Reasoning[Ollama: llama3.2-vision]
    Reasoning -->|Structured Tutorial| TTS[gTTS Module]
    TTS -->|MP3 Generation| Backend
    Backend -->|Placeholder| Avatar[Avatar Stub]
    Backend -->|Result| UI
    UI -->|Display| Results(Explanation + Audio + Avatar)
```

## 🛠️ Tech Stack

- **Local LLM:** Ollama (Llama 3.2 Vision)
- **Orchestration:** LangChain / LangChain-Ollama
- **Backend:** FastAPI (Async)
- **Frontend:** Streamlit
- **Speech:** gTTS
- **Vision:** Ollama Llama 3.2 Vision

## 🚀 Setup & Installation

### 1. Prerequisite: Install Ollama
- Download and install Ollama from [ollama.com](https://ollama.com/).
- In your terminal, run:
  ```bash
  ollama run llama3.2-vision
  ```

### 2. Environment Setup
```bash
git clone <your-repo-url>
cd avatar_gemini
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 🏃 How to Run

### Option 1: Run Full App
1. **Ensure Ollama is running.**
2. **Start Backend:**
   ```bash
   python app.py
   ```
3. **Start Frontend (New Terminal):**
   ```bash
   streamlit run ui.py
   ```

### Option 2: Run CLI Test
```bash
python test.py path/to/your/image.png
```

## 📁 Folder Structure
- `app.py`: FastAPI server
- `vision_gemini.py`: Image analysis using Gemini
- `chain.py`: Educational reasoning logic
- `tts.py`: Audio generation
- `avatar.py`: Visual avatar placeholder
- `ui.py`: User interface
- `test.py`: CLI testing script
- `static/`: Stores uploaded images and generated audio

## 📝 Roadmap
- [ ] Integrate Wav2Lip for real-time lip-sync.
- [ ] Add D-ID or HeyGen API support.
- [ ] Multi-language tutoring support.

## 🤝 Contribution
Feel free to open issues or pull requests.

---
Developed with Gemini & LangChain.
