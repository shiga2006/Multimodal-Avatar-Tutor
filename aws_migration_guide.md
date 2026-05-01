# Cloud Migration & Tech Stack Guide

This document explains the underlying technology stack, how the avatar feature functions, and how to successfully migrate this application to AWS for production use.

## 1. How It Works (The Tech Stack)

The application follows a **"SEE → THINK → TALK"** pipeline. 

### 🟢 Frontend: Streamlit (`ui.py`)
- **Role:** The user-facing dashboard. It handles file uploads (Images, PDFs, Text) and displays the results (Text, Audio player, and Video).
- **Why Streamlit?** It allows for the rapid creation of interactive Python web apps without needing a complex React/Vue frontend.

### 🟡 Backend Orchestrator: FastAPI (`app.py`)
- **Role:** The API server that ties everything together. It has an endpoint `/explain` that receives the file, figures out what type of file it is, and routes it to the correct AI module.
- **Why FastAPI?** It is extremely fast, supports `async`/`await` natively (vital for slow AI tasks), and auto-generates API documentation.

### 🧠 Multimodal AI: Ollama & LangChain
- **Vision (`vision_ollama.py`):** Uses `llama3.2-vision` via Ollama to "look" at uploaded images and describe what objects, diagrams, and text are inside them.
- **Reasoning (`chain.py`):** Uses `llama3.2` via **LangChain**. LangChain provides a structured `PromptTemplate` dictating the exact format of the tutor output (Key Concepts, Analogies, Quizzes). It forces the LLM to output structured learning material instead of random conversational text.

### 🗣️ Audio Generation: Google Text-to-Speech (`tts.py`)
- **Role:** Uses `gTTS` to take the generated explanation and convert it into a human-sounding MP3 file.

---

## 2. How the Avatar Feature is Created

Currently, the system is designed with an extensible `AvatarModule` (`avatar.py`). 

### The Current State
Right now, the app returns a **mock/placeholder video** once the audio is ready. It prepares the data payload but does not run the heavy video generation locally to keep the app responsive.

### The Production Implementation (Wav2Lip / D-ID)
To make the avatar actually talk, you would implement **Wav2Lip** (An open-source deep learning model for lip-syncing) or use an API like **D-ID / HeyGen**.

**How the real flow works:**
1. You provide a static **source image** of a face (e.g., a teacher).
2. The AI has already generated the **audio file** (`.mp3` from gTTS).
3. The video generation model (like Wav2Lip) takes both the static image and the audio waveform.
4. It creates a video (`.mp4`) by morphing the lips of the static image to perfectly match the syllables spoken in the audio file.
5. The frontend then plays this generated video instead of the placeholder.

---

## 3. How to Migrate to AWS (Cloud Deployment)

Moving from a local laptop to AWS requires decoupling the services. Local LLMs (Ollama) require significant compute (GPU) to run fast.

Here is the step-by-step AWS architecture:

### 🚀 Step 1: Storage (Amazon S3)
Instead of storing user uploads (`.pdf`, `.png`) and generated audio/video in local folders (`/static/uploads`), switch to **Amazon S3**. 
- **Benefit:** Infinite storage and files won't be lost when the server restarts.

### 🚀 Step 2: The Database (Amazon DynamoDB or RDS)
To keep track of generated tutorials, you would add a database.
- Store the user's uploaded file S3 URL, the generated explanation text, and the final audio/video URL.
- **MongoDB Atlas** or **Amazon DynamoDB** are excellent choices for flexible data schemas.

### 🚀 Step 3: Deploying the Application (Amazon ECS or EC2)
- **Containerization:** Wrap the FastAPI backend and Streamlit frontend in **Docker** containers. 
- **EC2:** You can rent a single AWS EC2 instance, install Docker, and run the whole project using `docker-compose`. 
- **ECS (Elastic Container Service):** For higher reliability, use ECS with Fargate to run the backend and frontend automatically without managing the actual servers.

### 🚀 Step 4: Hosting the AI Models (Amazon SageMaker vs Bedrock)
You cannot run Ollama quickly on cheap AWS servers because LLMs require GPUs. You have two options:
1. **Managed APIs (Easiest):** Switch from local Ollama to **Amazon Bedrock**. Bedrock provides API access to Claude 3.5 Sonnet or Llama 3 models without you managing the servers. You pay per token.
2. **Self-Hosted (Harder):** Use **Amazon SageMaker** or a GPU-enabled EC2 instance (like the `g4dn` series) to keep running Ollama/llama3.2-vision. This gives you total control but costs a fixed hourly rate.

### 🚀 Step 5: Handling Video Generation (AWS SQS)
Generating an avatar video takes time. If you use Wav2Lip on AWS, you should use **Amazon SQS (Simple Queue Service)**.
- When an audio file is ready, the FastAPI server sends a "Generate Video" message to the SQS queue.
- A separate worker server (with a GPU) reads the queue, renders the lip-sync video, uploads it to S3, and flags the database as "Done". 

### Summary AWS Architecture Diagram

`User -> Streamlit (ECS) -> FastAPI (ECS) -> Amazon Bedrock (LLM) & S3 (Storage) -> SQS Queue -> GPU Worker (EC2) -> Final Avatar Video (S3)`
