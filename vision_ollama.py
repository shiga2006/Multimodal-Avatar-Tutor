import ollama
import os
import logging
import base64
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OllamaVision:
    def __init__(self, model: str = "llava"):
        self.model = model

    async def analyze_image(self, image_path: str) -> str:
        """
        Analyzes an image and returns a text description using Ollama (Llama 3.2 Vision).
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found at: {image_path}")

            # Prepare the prompt
            prompt = (
                "You are an expert tutor. Analyze this image in detail. "
                "Extract all objects, text, and diagrammatic meanings. "
                "Provide a comprehensive but concise technical description "
                "that will be used to generate a tutorial explanation."
            )

            # Use ollama.chat for vision
            # Note: The ollama python library is usually synchronous in basic usage, 
            # but we can wrap it or use the async client if available.
            # For simplicity and robustness during setup, we'll call it via the standard client.
            
            response = ollama.chat(
                model=self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt,
                    'images': [image_path]
                }]
            )
            
            description = response.get('message', {}).get('content', '')
            
            if not description:
                return "Ollama was unable to extract any information from this image."

            return description

        except Exception as e:
            logger.error(f"Error in OllamaVision.analyze_image: {str(e)}")
            if "not found" in str(e).lower():
                return f"Model '{self.model}' not found. Please run: ollama run {self.model}"
            return f"Local analysis failed: {str(e)}"

if __name__ == "__main__":
    import asyncio
    async def main():
        vision = OllamaVision()
        # Test with a sample if available
        # result = await vision.analyze_image("sample.png")
        # print(result)
    
    # asyncio.run(main())
