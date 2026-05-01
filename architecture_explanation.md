# Multimodal Avatar Tutor – Project Architecture & Interview Guide

## 1. What Is This Project?

The **Multimodal Avatar Tutor** is an AI-powered educational assistant that:
- **Sees** – Accepts image, PDF, or text inputs.
- **Thinks** – Uses a local Large Language Model (LLM) to generate structured, curriculum-style explanations.
- **Talks** – Converts the explanation to lifelike speech audio using Google Text-to-Speech (gTTS).

It is entirely **locally hosted** using [Ollama](https://ollama.ai) – meaning no API keys, no cloud LLM costs, and full data privacy.

---

## 2. System Architecture Diagram

```
User Input (Image / PDF / Text)
            │
            ▼
┌──────────────────────────────────┐
│   Streamlit UI  (ui.py)          │
│   - File Upload Widget           │
│   - Type Detection + Preview     │
│   - Result Display               │
└──────────┬───────────────────────┘
           │  HTTP POST /explain (multipart)
           ▼
┌──────────────────────────────────────────────────────┐
│              FastAPI Backend  (app.py)                │
│                                                      │
│  ┌─────────────────────────────────────────────┐     │
│  │  Route by File Type                         │     │
│  │                                             │     │
│  │  Image (.jpg/.png/.webp)                    │     │
│  │    └──► OllamaVision (vision_ollama.py)     │     │
│  │           └──► llama3.2-vision              │     │
│  │                   └──► text description     │     │
│  │                                             │     │
│  │  PDF (.pdf)                                 │     │
│  │    └──► PyPDF2 (extract raw text)           │     │
│  │                                             │     │
│  │  Text (.txt / .md)                          │     │
│  │    └──► Direct UTF-8 decode                 │     │
│  └────────────────┬────────────────────────────┘     │
│                   │  (content: str)                  │
│                   ▼                                  │
│  ┌─────────────────────────────────────────────┐     │
│  │  TutorChain  (chain.py)                     │     │
│  │  - LangChain Prompt Template                │     │
│  │  - ChatOllama (llama3.2 text model)         │     │
│  │  - Structured output:                       │     │
│  │      1. Key Concepts  2. Analogy            │     │
│  │      3. Quick Quiz    4. Summary            │     │
│  └────────────────┬────────────────────────────┘     │
│                   │                                  │
│                   ▼                                  │
│  ┌─────────────────────────────────────────────┐     │
│  │  TTSService  (tts.py)                       │     │
│  │  - Google gTTS converts text → MP3          │     │
│  │  - Saved to /static/audio/                  │     │
│  └────────────────┬────────────────────────────┘     │
│                   │                                  │
│                   ▼                                  │
│  ┌─────────────────────────────────────────────┐     │
│  │  AvatarModule  (avatar.py)                  │     │
│  │  - Placeholder (extensible with Wav2Lip)    │     │
│  └─────────────────────────────────────────────┘     │
│                                                      │
│  JSON Response → Streamlit UI                        │
└──────────────────────────────────────────────────────┘
```

---

## 3. Component-by-Component Explanation

### 3.1 Frontend – `ui.py` (Streamlit)
- **Role**: The user-facing web interface.
- **Why Streamlit?** Streamlit converts Python scripts into web apps with zero JavaScript. It's ideal for rapid AI demos.
- **How it works**:
  1. User uploads a file (image/PDF/text).
  2. File type is detected by extension.
  3. An HTTP `POST` request is made to the FastAPI `/explain` endpoint using the `requests` library.
  4. The JSON response is displayed: extracted content preview, audio player, and the tutor's explanation.

### 3.2 Backend API – `app.py` (FastAPI)
- **Role**: The central orchestrator that ties all modules together.
- **Why FastAPI?** FastAPI is async-native, high-performance, auto-generates Swagger docs at `/docs`, and has excellent type validation via Pydantic.
- **Flow**:
  1. A file is received as `multipart/form-data`.
  2. The file extension is checked against three sets: images, PDFs, and text files.
  3. The appropriate extraction method is called.
  4. The extracted content string is fed into the TutorChain.
  5. TTS is called on the structured explanation.
  6. All results are returned as a JSON response.
- **Why async?** `async def` + `await` allows FastAPI to handle multiple requests concurrently without blocking (important when Ollama takes 10–30s for large models).

### 3.3 Vision Module – `vision_ollama.py` (Ollama + llama3.2-vision)
- **Role**: Analyze uploaded images and return a detailed text description.
- **Model**: `llama3.2-vision` – a multimodal LLM that can "see" images and describe them in natural language. It runs fully locally via Ollama.
- **Key Design Decision**: A carefully crafted prompt forces the model to be **specific to the uploaded image** rather than generic. It asks for objects, text labels, relationships, and domain detection.
- **API used**: `ollama.chat()` – the Ollama Python SDK. The image is passed as a file path inside the `messages` list (`'images': [image_path]`).

### 3.4 Reasoning Module – `chain.py` (LangChain + llama3.2)
- **Role**: Takes extracted content (text) and generates a structured educational explanation.
- **Why a separate text model from the vision model?**
  - `llava` (vision model) is optimized for understanding images, not for generating structured text documents. Using it for text-only tasks causes repetitive/generic outputs.
  - `llama3.2` (text model) excels at instruction-following and producing structured markdown output.
- **LangChain components used**:
  - `PromptTemplate` – Defines the instruction template with a `{content}` variable.
  - `ChatOllama` – A LangChain wrapper around the local Ollama instance.
  - `LCEL` (LangChain Expression Language) – `prompt | llm` creates a composable chain.
  - `.ainvoke()` – Async invocation of the chain.
- **Output Structure**:
  1. **Key Concepts** – 5 specific bullet points
  2. **Analogy** – Beginner-friendly real-world comparison
  3. **Quick Quiz** – 2 MCQ/short questions
  4. **Summary** – One sentence

### 3.5 TTS Module – `tts.py` (gTTS)
- **Role**: Converts the tutor's text explanation to spoken audio (MP3).
- **Why gTTS?** Google Text-to-Speech is simple, free, and produces natural-sounding audio without requiring a speech synthesis server.
- The generated audio is saved to `static/audio/` and served as a static file by FastAPI.

### 3.6 Avatar Module – `avatar.py` (Extensible Placeholder)
- **Role**: Currently a placeholder that returns avatar metadata.
- **Extension path**: Can be connected to **Wav2Lip** – a deep learning model that animates a face video to match the audio waveform of the TTS output, creating a talking avatar effect.

### 3.7 PDF Extraction – inline in `app.py` (PyPDF2)
- **Role**: Reads a PDF binary, loops through each page, and extracts text using `PyPDF2.PdfReader`.
- **Limitation**: Only works for text-based PDFs (not scanned image PDFs). For scanned PDFs, OCR (e.g., `pytesseract`) would be needed.

---

## 4. Technology Choices – Interview Q&A

| Question | Answer |
|---|---|
| **Why Ollama?** | Runs LLMs locally – no cloud costs, full privacy, works offline. |
| **Why FastAPI over Flask?** | Async support, auto-generated Swagger docs, Pydantic validation, high performance. |
| **Why LangChain?** | Provides a composable abstraction layer over LLMs. Enables prompt templates, chaining, and easy model swapping without code rewrites. |
| **Why did you separate vision and text models?** | Vision models (llava) are optimized for image understanding, not structured text generation. Using a pure text model (llama3.2) for the explanation step produces far better, more specific output. |
| **How does it avoid repetitive outputs?** | By passing a **specific** prompt that requires the model to reference the actual uploaded content, and by using a pure text model (llama3.2) with a well-structured template. |
| **Why Streamlit over a custom frontend?** | Streamlit is ideal for AI/ML demos – it eliminates the need for HTML/JS, has built-in audio and file upload widgets, and can be launched with a single command. |
| **How would you scale this?** | Replace Ollama with a cloud inference endpoint (e.g., Google Vertex AI, AWS Bedrock), add a task queue (Celery + Redis) for async processing, containerize with Docker, and deploy behind a load balancer. |
| **Can it handle scanned PDFs?** | Not currently. It would need an OCR layer (e.g., `pytesseract` + `pdf2image`) to first convert scanned pages to images and then extract text.  |
| **Is LangChain Expression Language (LCEL) important?** | Yes – LCEL (`prompt | llm | parser`) is the modern way to build LangChain pipelines. It supports streaming, batch processing, and is much cleaner than the deprecated `LLMChain`. |

---

## 5. Data Flow – Step by Step

```
1. User opens Streamlit at http://localhost:8501
2. User uploads a file (e.g., "machine_learning_diagram.png")
3. Streamlit sends HTTP POST to FastAPI at http://localhost:8000/explain
4. FastAPI detects ".png" → routes to OllamaVision
5. OllamaVision calls ollama.chat(model="llama3.2-vision", images=["path/to.png"])
6. Ollama loads llama3.2-vision locally, processes the image, returns text description
7. FastAPI passes the description to TutorChain.generate_explanation()
8. LangChain formats the prompt and calls ChatOllama(model="llama3.2")
9. Ollama loads llama3.2, generates structured explanation with key concepts, quiz, etc.
10. FastAPI calls TTSService.generate_speech(explanation)
11. gTTS converts explanation text to MP3, saves to /static/audio/uuid.mp3
12. FastAPI returns JSON: { explanation, audio_url, extracted_content }
13. Streamlit displays: text preview, audio player, full explanation
```

---

## 6. Running the Project

### Prerequisites
```bash
# Install Ollama
# https://ollama.ai  (download and install)

# Pull required models
ollama pull llama3.2-vision   # For image analysis
ollama pull llama3.2          # For text reasoning

# Install Python dependencies
pip install -r requirements.txt
```

### Start Backend
```bash
uvicorn app:app --reload --port 8000
# API docs: http://localhost:8000/docs
```

### Start Frontend
```bash
streamlit run ui.py
# UI: http://localhost:8501
```

---

## 7. Potential Improvements (for Interview Discussion)

| Feature | How to Add |
|---|---|
| **MongoDB session storage** | Use `motor` (async MongoDB driver) to persist each Q&A session |
| **Multi-turn conversation** | Add chat history to the LangChain prompt using `ConversationBufferMemory` |
| **Talking Avatar** | Integrate Wav2Lip: feed avatar image + TTS audio to get an animated talking face |
| **Scanned PDF support** | Add `pdf2image` + `pytesseract` for OCR before text extraction |
| **Streaming responses** | Use LangChain's `.astream()` + FastAPI's `StreamingResponse` to stream tokens in real-time |
| **GPU acceleration** | Ollama auto-detects CUDA GPUs; models run significantly faster on GPU |
| **Docker deployment** | Single `docker-compose.yml` to spin up FastAPI + Ollama + Streamlit |
| **Model switching** | Add a sidebar dropdown in the UI to switch between models at runtime |

---

*Prepared for Multimodal Avatar Tutor — a project demonstrating local LLM orchestration, multimodal AI, and full-stack Python development.*
