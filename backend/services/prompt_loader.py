"""
Load versioned system prompts from backend/prompts/.
"""

import os

_PROMPT_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")
_cache: dict[str, str] = {}


def load_prompt_file(filename: str, *, fallback: str = "") -> str:
    """Load a prompt markdown file by exact filename."""
    if filename in _cache:
        return _cache[filename]

    path = os.path.join(_PROMPT_DIR, filename)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            _cache[filename] = content
            return content

    return fallback


def load_image_description_prompt() -> str:
    """shopify-image-to-description-prompt-v1_0.md"""
    return load_prompt_file(
        "shopify-image-to-description-prompt-v1_0.md",
        fallback=(
            "Analyze the attached screenshot and output a complete STRUCTURED IMAGE DESCRIPTION "
            "for a Shopify Liquid engineer."
        ),
    )


def load_master_prompt(version: str = "v2_0") -> str:
    """shopify-liquid-master-prompt-{version}.md"""
    filename = f"shopify-liquid-master-prompt-{version}.md"
    content = load_prompt_file(filename)
    if content:
        return content

    alt = f"shopify-liquid-master-prompt-{version.replace('.', '_')}.md"
    return load_prompt_file(
        alt,
        fallback="You are a senior Shopify Liquid developer. Follow Theme Store quality standards.",
    )
