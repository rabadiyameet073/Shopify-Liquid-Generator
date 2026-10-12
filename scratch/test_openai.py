import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(dotenv_path="d:/shopify/.env")

api_key = os.getenv("OPENAI_API_KEY")
print(f"API Key starting with: {api_key[:15] if api_key else 'None'}")

client = OpenAI(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": "Hello"}],
        max_tokens=5
    )
    print("Success! Response:")
    print(response.choices[0].message.content)
except Exception as e:
    print("Failed with Exception:")
    import traceback
    traceback.print_exc()
