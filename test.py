import sys
import asyncio
import os
from vision_ollama import OllamaVision
from chain import TutorChain
from tts import TTSService
from dotenv import load_dotenv

load_dotenv()

async def run_test(image_path: str):
    if not os.path.exists(image_path):
        print(f"Error: File {image_path} not found.")
        return

    print(f"--- 🚀 Starting Multimodal Test for: {image_path} ---")

    # 1. Vision
    print("\n[1/3] 👁️  Vision: Analyzing Image Locally (Ollama)...")
    vision = OllamaVision()
    description = await vision.analyze_image(image_path)
    print(f"Vision Result: {description[:200]}...")

    # 2. Reasoning
    print("\n[2/3] 🧠 Reasoning: Generating Tutor Response...")
    tutor = TutorChain()
    explanation = await tutor.generate_explanation(description)
    print(f"Tutor Response:\n{explanation}")

    # 3. TTS
    print("\n[3/3] 🔊 TTS: Generating Audio...")
    tts = TTSService()
    audio_file = await tts.generate_speech(explanation)
    print(f"Audio saved at: {audio_file}")

    print("\n--- ✅ Test Complete! ---")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test.py <path_to_image>")
    else:
        asyncio.run(run_test(sys.argv[1]))
