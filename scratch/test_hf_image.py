import os
import asyncio
import traceback
import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path="d:/shopify/.env")

# Ensure backend directory is in path
import sys
sys.path.append("d:/shopify/backend")

from config import settings

async def main():
    api_key = settings.HUGGINGFACE_API_KEY
    print(f"HF Key: {api_key[:10]}...")
    
    # Test image
    image_path = "d:/shopify/storage/jobs/260605-184731-shopify-liquid-master-84d0/input/pasted-image-1780665342287-1.png"
    if not os.path.exists(image_path):
        import glob
        images = glob.glob("d:/shopify/storage/jobs/**/*.png", recursive=True)
        if images:
            image_path = images[0]
        else:
            print("No test images found.")
            return
            
    print(f"Found test image: {image_path}")
    with open(image_path, "rb") as f:
        image_bytes = f.read()

    # Model to test
    model = "Salesforce/blip2-opt-2.7b"

    # Test 1: No authorization header to router.huggingface.co
    print("\n--- Test 1: No auth to router.huggingface.co ---")
    try:
        url = f"https://router.huggingface.co/hf-inference/models/{model}"
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, content=image_bytes, timeout=30.0)
            print(f"Response code: {resp.status_code}")
            print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Test 1 failed:")
        traceback.print_exc()

    # Test 2: Different VLM model (e.g. Qwen/Qwen2-VL-7B-Instruct)
    print("\n--- Test 2: Chat completion VLM model via router.huggingface.co/v1 ---")
    try:
        # We can construct OpenAI compatible multimodal request
        url = "https://router.huggingface.co/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        # base64 encode image
        import base64
        comp_b64 = base64.b64encode(image_bytes).decode("utf-8")
        data = {
            "model": "meta-llama/Llama-3.2-11B-Vision-Instruct",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe this image briefly."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{comp_b64}"}}
                    ]
                }
            ],
            "max_tokens": 100
        }
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, headers=headers, json=data, timeout=30.0)
            print(f"Response code: {resp.status_code}")
            print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Test 2 failed:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
