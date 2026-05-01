import ollama
import os
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OllamaVision:
    def __init__(self, model: str = "llama3.2-vision"):
        self.model = model

    async def analyze_image(self, image_path: str) -> str:
        """
        Analyzes an image and returns a detailed text description using Ollama
        (Llama 3.2 Vision). Each call produces a unique, content-specific description.
        """
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found at: {image_path}")

            # Specific prompt ensures the model analyses the ACTUAL content of the image
            prompt = (
                "You are an expert tutor and visual analyst. Look very carefully at this specific image. "
                "Describe in precise detail:\n"
                "1. What objects, text, diagrams, or charts are visible in THIS image.\n"
                "2. Any labels, headings, or annotations present in THIS image.\n"
                "3. The relationships between elements in THIS image.\n"
                "4. The overall topic or domain this image belongs to.\n\n"
                "Be very specific to what you see in this image. Do NOT give a generic description."
            )

            logger.info(f"Analyzing image: {image_path} with model: {self.model}")

            # The ollama python library returns a response object, not a plain dict
            response = ollama.chat(
                model=self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt,
                    'images': [image_path]
                }]
            )

            # Access as attribute (ollama >= 0.2.x returns a structured object)
            if hasattr(response, 'message'):
                description = response.message.content
            else:
                # Fallback for dict-style response (older ollama versions)
                description = response.get('message', {}).get('content', '')

            if not description or description.strip() == '':
                return "Ollama was unable to extract any information from this image."

            logger.info(f"Vision analysis successful, length: {len(description)} chars")
            return description

        except FileNotFoundError as e:
            logger.error(f"File not found: {str(e)}")
            return f"Image not found. {str(e)}"
        except Exception as e:
            logger.error(f"Error in OllamaVision.analyze_image: {str(e)}")
            if "not found" in str(e).lower() or "no such" in str(e).lower():
                return f"Model '{self.model}' not found. Please run: ollama pull {self.model}"
            if "connection" in str(e).lower() or "refused" in str(e).lower():
                return "Cannot connect to Ollama. Please ensure Ollama is running: ollama serve"
            return f"Vision analysis failed: {str(e)}"


if __name__ == "__main__":
    import asyncio

    async def main():
        vision = OllamaVision()
        # Quick smoke test
        # result = await vision.analyze_image("sample.png")
        # print(result)
        print("OllamaVision module loaded successfully.")

    asyncio.run(main())
