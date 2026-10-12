import os
import asyncio
from dotenv import load_dotenv

load_dotenv(dotenv_path="d:/shopify/.env")

# Ensure backend directory is in path
import sys
sys.path.append("d:/shopify/backend")

from config import settings
from services.llm_factory import LLMFactory

async def main():
    print(f"Gemini API Key: {settings.GEMINI_API_KEY[:10]}...")
    try:
        llm = LLMFactory.get_chat_model("gemini", "gemini-1.5-flash")
        response = await llm.ainvoke([("human", "Hello, are you working?")])
        print("Success! Gemini response:")
        print(response.content)
    except Exception as e:
        print(f"Gemini test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
