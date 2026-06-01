"""Small utility to verify OpenAI embeddings from the command line."""

from __future__ import annotations

import argparse
import sys

from openai import OpenAI

from config import settings


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate an OpenAI embedding for a text sample.")
    parser.add_argument("--text", required=True, help="Text to embed")
    parser.add_argument(
        "--model",
        default="text-embedding-3-small",
        help="Embedding model name (default: text-embedding-3-small)",
    )
    args = parser.parse_args()

    if not settings.OPENAI_API_KEY:
        print("OPENAI_API_KEY is not set.", file=sys.stderr)
        return 1

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.embeddings.create(model=args.model, input=args.text)
    embedding = response.data[0].embedding

    print(f"model={args.model}")
    print(f"dimensions={len(embedding)}")
    print(f"preview={embedding[:10]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())