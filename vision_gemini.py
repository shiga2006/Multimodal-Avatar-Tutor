import google.generativeai as genai
import os
from PIL import Image
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

class GeminiVision:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')

    async def analyze_image(self, image_path: str) -> str:
        """
        Analyzes an image and returns a text description using Gemini 1.5 Flash.
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found at: {image_path}")

            img = Image.open(image_path)
            
            # Basic validation
            if img.format not in ["JPEG", "PNG", "WEBP"]:
                logger.warning(f"Unsupported image format: {img.format}. Gemini might struggle.")

            prompt = (
                "You are an expert tutor. Analyze this image in detail. "
                "Extract all objects, text, and diagrammatic meanings. "
                "Provide a comprehensive but concise technical description "
                "that will be used to generate a tutorial explanation."
            )

            response = self.model.generate_content([prompt, img])
            
            if not response.text:
                return "Gemini was unable to extract any information from this image."

            return response.text

        except Exception as e:
            logger.error(f"Error in GeminiVision.analyze_image: {str(e)}")
            return f"Analysis failed: {str(e)}"

if __name__ == "__main__":
    # Quick local test
    import asyncio
    async def main():
        vision = GeminiVision()
        # Ensure you have a sample.png for this test
        result = await vision.analyze_image("sample.png")
        print(result)
    
    # asyncio.run(main()) # Uncomment to run manual test
