from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

class TutorChain:
    def __init__(self):
        # API Key no longer strictly required for local Ollama
        self.llm = ChatOllama(
            model="llava",
            temperature=0.7
        )

        self.prompt_template = PromptTemplate(
            input_variables=["vision_description"],
            template="""
            You are an AI Multimodal Tutor. Based on the following visual analysis of an image, 
            provide a structured educational response.

            Visual Analysis: {vision_description}

            Your response MUST follow this exact structure:
            1. **Key Concepts** (Exactly 5 bullet points explaining the core parts)
            2. **Analogy** (A simple real-world analogy to explain the concept)
            3. **Quick Quiz** (2 multiple-choice or short questions for the user)
            4. **Summary** (A single, simplified summary sentence)

            Make the tone helpful, professional, and encouraging.
            """
        )
        
        # Using modern LCEL (LangChain Expression Language) instead of LLMChain
        self.chain = self.prompt_template | self.llm

    async def generate_explanation(self, vision_description: str) -> str:
        """
        Generates a structured educational response from vision analysis.
        """
        try:
            # check for local error messages from vision
            if "not found" in vision_description.lower():
                 return vision_description
                 
            response = await self.chain.ainvoke({"vision_description": vision_description})
            # ChatOllama returns a BaseMessage, so we access .content
            return response.content
        except Exception as e:
            logger.error(f"Error in TutorChain.generate_explanation: {str(e)}")
            if "404" in str(e):
                 return "Error: Local model 'llama3.2-vision' not found. Please run 'ollama run llama3.2-vision' in your terminal."
            return f"Failed to generate reasoning: {str(e)}"

if __name__ == "__main__":
    import asyncio
    async def test():
        chain = TutorChain()
        res = await chain.generate_explanation("A diagram of a water cycle.")
        print(res)
    # asyncio.run(test())
