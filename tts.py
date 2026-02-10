from gtts import gTTS
import os
import uuid
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self, output_dir: str = "static/audio"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def generate_speech(self, text: str) -> str:
        """
        Converts text to speech and returns the path to the mp3 file.
        """
        try:
            filename = f"explanation_{uuid.uuid4().hex[:8]}.mp3"
            filepath = self.output_dir / filename
            
            # gTTS is synchronous, but we can wrap it if needed. 
            # For small texts it's fast enough.
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(str(filepath))
            
            logger.info(f"Audio saved to {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error in TTSService.generate_speech: {str(e)}")
            return ""

if __name__ == "__main__":
    import asyncio
    async def test():
        tts = TTSService()
        path = await tts.generate_speech("Hello, I am your multimodal tutor!")
        print(f"Test audio created at: {path}")
    # asyncio.run(test())
