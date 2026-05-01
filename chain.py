from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv
import os
import logging
import ollama as ollama_sdk

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()


def _pick_best_model() -> str:
    """
    Selects the best locally available Ollama model for text reasoning.
    Prefers llama3.2 > llama3 > llama3.2-vision (fallback).
    """
    preferred = ["llama3.2", "llama3", "llama3.1", "llama3.2-vision", "llava"]
    try:
        available = [m.model for m in ollama_sdk.list().models]
        logger.info(f"Available Ollama models: {available}")
        for pref in preferred:
            for avail in available:
                if avail.startswith(pref):
                    logger.info(f"Selected reasoning model: {avail}")
                    return avail
    except Exception as e:
        logger.warning(f"Could not query Ollama model list: {e}")

    # Hard fallback
    env_model = os.getenv("TUTOR_MODEL", "llama3.2-vision")
    logger.warning(f"Falling back to env/default model: {env_model}")
    return env_model


class TutorChain:
    def __init__(self):
        model_name = _pick_best_model()
        logger.info(f"TutorChain initialised with model: {model_name}")

        self.llm = ChatOllama(
            model=model_name,
            temperature=0.7,
            num_predict=512,   # Capped for faster CPU inference
        )

        self.prompt_template = PromptTemplate(
            input_variables=["content"],
            template="""You are an expert AI Multimodal Tutor. You have been given the following content
to analyse. This may be a visual description of an image OR extracted text from a document.

Content:
{content}

Based ONLY on the content above, provide a structured educational response in this exact format:

**1. Key Concepts**
- (concept specific to the content above)
- (concept specific to the content above)
- (concept specific to the content above)
- (concept specific to the content above)
- (concept specific to the content above)

**2. Analogy**
A simple real-world analogy that explains the main idea for a beginner.

**3. Quick Quiz**
- Q1: (A specific question drawn from the content)
  a) Option A  b) Option B  c) Option C  d) Option D
- Q2: (Another specific question drawn from the content)

**4. Summary**
One clear, simplified sentence summarising what this content is about.

IMPORTANT: Ground every point in the specific content provided. Do NOT give generic or repetitive answers.
"""
        )

        # LCEL chain: prompt -> LLM
        self.chain = self.prompt_template | self.llm

    async def generate_explanation(self, content: str) -> str:
        """
        Generates a structured educational response from a visual description or document text.
        """
        try:
            if not content or content.strip() == "":
                return "No content was provided to analyse."

            # Pass through error messages from earlier pipeline stages
            error_indicators = [
                "not found", "cannot connect", "analysis failed",
                "model '", "please run:", "ollama serve"
            ]
            if any(ind in content.lower() for ind in error_indicators):
                return content

            logger.info(f"Generating explanation for {len(content)}-char content …")
            response = await self.chain.ainvoke({"content": content})

            # ChatOllama returns a BaseMessage; access .content
            result = response.content
            if not result or result.strip() == "":
                return "The model returned an empty response. Please try again."

            logger.info("Explanation generated successfully.")
            return result

        except Exception as e:
            logger.error(f"Error in TutorChain.generate_explanation: {str(e)}")
            if "404" in str(e):
                return (
                    "Error: Reasoning model not found in Ollama.\n"
                    "Run: ollama pull llama3.2"
                )
            if "connection" in str(e).lower() or "refused" in str(e).lower():
                return "Cannot connect to Ollama. Please run: ollama serve"
            return f"Failed to generate explanation: {str(e)}"


if __name__ == "__main__":
    import asyncio

    async def test():
        chain = TutorChain()
        res = await chain.generate_explanation(
            "A diagram of the water cycle showing evaporation from the ocean, "
            "condensation forming clouds, and precipitation falling as rain."
        )
        print(res)

    asyncio.run(test())
