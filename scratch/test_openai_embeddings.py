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
    print(f"OpenAI API Key: {settings.OPENAI_API_KEY[:20]}...")
    try:
        embeddings = LLMFactory.get_embeddings("openai", "text-embedding-3-small")
        result = embeddings.embed_query("Hello Shopify")
        print(f"Success! Generated embedding vector of length {len(result)}")
        print(f"Vector sample: {result[:5]}")
    except Exception as e:
        print(f"OpenAI embeddings test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
