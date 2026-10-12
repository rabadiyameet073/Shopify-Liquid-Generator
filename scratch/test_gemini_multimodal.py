import os
import asyncio
from dotenv import load_dotenv

load_dotenv(dotenv_path="d:/shopify/.env")

# Ensure backend directory is in path
import sys
sys.path.append("d:/shopify/backend")

from config import settings
from services.image_description import describe_image

async def main():
    image_path = "d:/shopify/storage/jobs/260605-184731-shopify-liquid-master-84d0/input/pasted-image-1780665342287-1.png"
    if not os.path.exists(image_path):
        print(f"Image not found at {image_path}")
        return
        
    print(f"Reading image from {image_path}")
    with open(image_path, "rb") as f:
        image_bytes = f.read()

    # Temporarily override settings to use Gemini 2.5 Flash
    settings.IMAGE_DESC_PROVIDER = "gemini"
    settings.IMAGE_DESC_MODEL = "gemini-2.5-flash"

    print("Testing describe_image using gemini-2.5-flash...")
    try:
        desc, in_tok, out_tok = await describe_image(
            component_image=image_bytes,
            section_image=None
        )
        print("Success! Gemini description:")
        print(desc[:500])
        print(f"Tokens: in={in_tok}, out={out_tok}")
    except Exception as e:
        print(f"Gemini image description failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
