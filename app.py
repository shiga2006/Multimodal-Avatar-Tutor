from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import os
import shutil
import uuid
import logging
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

@app.post("/explain")
async def explain_image(file: UploadFile = File(...)):
    """
    Endpoint to upload an image and get a structured tutorial explanation with audio.
    """
    temp_image_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4().hex}_{file.filename}")
    
    try:
        # Save uploaded file
        with open(temp_image_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Image uploaded and saved to {temp_image_path}")

        # 1. Vision Module: See
        vision_description = await vision_module.analyze_image(temp_image_path)
        if not vision_description:
            raise HTTPException(status_code=500, detail="Vision analysis failed")

        # 2. LangChain Module: Think
        structured_explanation = await tutor_chain.generate_explanation(vision_description)

        # 3. TTS Module: Talk
        audio_path = await tts_service.generate_speech(structured_explanation)

        # 4. Avatar Module: Pose
        avatar_data = await avatar_module.get_avatar_placeholder(audio_path)

        return JSONResponse(content={
            "success": True,
            "vision_description": vision_description,
            "structured_explanation": structured_explanation,
            "audio_url": f"/static/audio/{os.path.basename(audio_path)}",
            "avatar": avatar_data
        })

    except Exception as e:
        logger.error(f"Error in /explain: {str(e)}")
        # Provide a more helpful error in the response body
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "structured_explanation": f"System Error: {str(e)}. Make sure Ollama is running and 'llama3.2-vision' is installed.",
                "audio_url": None,
                "avatar": {"status": "error", "message": str(e)}
            }
        )
    # Note: In production, you might want to cleanup the temp image or move to storage

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
