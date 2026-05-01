from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import os
import shutil
import uuid
import logging
import PyPDF2
import io
from vision_ollama import OllamaVision
from chain import TutorChain
from tts import TTSService
from avatar import AvatarModule
from dotenv import load_dotenv

# Initialize
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Multimodal Avatar Tutor API")

# Setup static directory for uploads and audio
UPLOAD_DIR = "static/uploads"
AUDIO_DIR = "static/audio"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Module instances
vision_module = OllamaVision()
tutor_chain = TutorChain()
tts_service = TTSService(output_dir=AUDIO_DIR)
avatar_module = AvatarModule()

# Supported file types
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
TEXT_EXTENSIONS = {".txt", ".md"}
PDF_EXTENSIONS = {".pdf"}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract plain text from a PDF file."""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        pages_text = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                pages_text.append(f"[Page {i + 1}]\n{text.strip()}")
        if not pages_text:
            return "No readable text found in this PDF. It may be a scanned image-only PDF."
        return "\n\n".join(pages_text)
    except Exception as e:
        logger.error(f"PDF extraction error: {str(e)}")
        return f"Failed to extract PDF text: {str(e)}"


@app.post("/explain")
async def explain_content(file: UploadFile = File(...)):
    """
    Endpoint to upload an image, PDF, or text file and get a structured
    tutorial explanation with audio. Supports: PNG, JPG, JPEG, WEBP, PDF, TXT.
    """
    file_extension = os.path.splitext(file.filename)[1].lower()
    file_bytes = await file.read()

    try:
        # ----------------------------------------------------------------
        # Step 1: Determine input type and extract content
        # ----------------------------------------------------------------
        if file_extension in IMAGE_EXTENSIONS:
            # Save temporarily for the vision model
            temp_image_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4().hex}_{file.filename}")
            with open(temp_image_path, "wb") as buffer:
                buffer.write(file_bytes)
            logger.info(f"Image saved to {temp_image_path}")

            # Vision Module: Analyze the image
            content = await vision_module.analyze_image(temp_image_path)
            input_type = "image"

        elif file_extension in PDF_EXTENSIONS:
            logger.info(f"Processing PDF: {file.filename}")
            content = extract_text_from_pdf(file_bytes)
            input_type = "pdf"

        elif file_extension in TEXT_EXTENSIONS:
            logger.info(f"Processing text file: {file.filename}")
            try:
                content = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                content = file_bytes.decode("latin-1")
            input_type = "text"

        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type '{file_extension}'. "
                       f"Supported: {IMAGE_EXTENSIONS | PDF_EXTENSIONS | TEXT_EXTENSIONS}"
            )

        if not content or content.strip() == '':
            raise HTTPException(status_code=422, detail="Could not extract any content from the uploaded file.")

        # Truncate to avoid very long context windows slowing down CPU inference.
        # 2000 chars is plenty for the tutor to generate a good explanation.
        MAX_CONTENT_CHARS = 2000
        if len(content) > MAX_CONTENT_CHARS:
            content_for_chain = content[:MAX_CONTENT_CHARS] + "\n\n[Content truncated for processing speed...]"
            logger.info(f"Content truncated from {len(content)} to {MAX_CONTENT_CHARS} chars")
        else:
            content_for_chain = content

        # ----------------------------------------------------------------
        # Step 2: TutorChain – generate structured explanation
        # ----------------------------------------------------------------
        structured_explanation = await tutor_chain.generate_explanation(content_for_chain)

        # ----------------------------------------------------------------
        # Step 3: TTS – generate audio
        # ----------------------------------------------------------------
        audio_path = await tts_service.generate_speech(structured_explanation)

        # ----------------------------------------------------------------
        # Step 4: Avatar – placeholder
        # ----------------------------------------------------------------
        avatar_data = await avatar_module.get_avatar_placeholder(audio_path)

        return JSONResponse(content={
            "success": True,
            "input_type": input_type,
            "extracted_content": content[:500] + "..." if len(content) > 500 else content,
            "structured_explanation": structured_explanation,
            "audio_url": f"/static/audio/{os.path.basename(audio_path)}",
            "avatar": avatar_data
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in /explain: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "structured_explanation": (
                    f"System Error: {str(e)}.\n\n"
                    "Troubleshooting:\n"
                    "- Ensure Ollama is running: `ollama serve`\n"
                    "- For images: `ollama pull llama3.2-vision`\n"
                    "- For text reasoning: `ollama pull llama3.2`"
                ),
                "audio_url": None,
                "avatar": {"status": "error", "message": str(e)}
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
