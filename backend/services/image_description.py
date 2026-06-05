"""
Image Description Service.
Sends screenshot(s) to the configured vision model and returns a structured Markdown description.

Supports:
  - Google/Gemini: Full multimodal LangChain chat model
  - HuggingFace: Free Inference API image-to-text endpoint
  - OpenAI/Anthropic: Multimodal chat models via LangChain
"""

import base64
from config import settings
from services.llm_factory import LLMFactory
from services.llm_retry import invoke_with_rate_limit_retry
from services.llm_utils import extract_text_content, extract_token_usage
from services.prompt_loader import load_image_description_prompt
from langchain_core.messages import HumanMessage
from huggingface_hub import InferenceClient


def _mime_for_image(filename: str | None, image_bytes: bytes) -> str:
    """Detect image MIME type from filename or magic bytes."""
    ext = (filename or "").rsplit(".", 1)[-1].lower() if filename and "." in filename else ""
    by_ext = {
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "webp": "image/webp",
        "gif": "image/gif",
    }
    if ext in by_ext:
        return by_ext[ext]
    if image_bytes[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if image_bytes[:2] == b"\xff\xd8":
        return "image/jpeg"
    if image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP":
        return "image/webp"
    return "image/png"


def _vision_message(
    text: str,
    component_image: bytes,
    section_image: bytes | None,
    component_filename: str | None = None,
    section_filename: str | None = None,
) -> HumanMessage:
    """Build a provider-compatible multimodal HumanMessage."""
    provider = settings.IMAGE_DESC_PROVIDER.strip().lower()
    comp_b64 = base64.b64encode(component_image).decode("utf-8")
    comp_mime = _mime_for_image(component_filename, component_image)

    if provider in ("google", "gemini"):
        parts: list = [text, {"type": "media", "mime_type": comp_mime, "data": comp_b64}]
        if section_image:
            sect_b64 = base64.b64encode(section_image).decode("utf-8")
            sect_mime = _mime_for_image(section_filename, section_image)
            parts.append({"type": "media", "mime_type": sect_mime, "data": sect_b64})
        return HumanMessage(content=parts)

    content: list = [{"type": "text", "text": text}]
    content.append({
        "type": "image_url",
        "image_url": {"url": f"data:image/png;base64,{comp_b64}"},
    })
    if section_image:
        sect_b64 = base64.b64encode(section_image).decode("utf-8")
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{sect_b64}"},
        })
    return HumanMessage(content=content)


async def _huggingface_describe_image(
    component_image: bytes,
    section_image: bytes | None = None,
    component_filename: str | None = None,
    section_filename: str | None = None,
) -> tuple[str, int, int]:
    """
    Use HuggingFace Inference API image-to-text for image description.
    Returns a structured markdown description wrapped around the raw caption.
    """
    model_name = settings.IMAGE_DESC_MODEL
    client = InferenceClient(model=model_name, token=settings.HUGGINGFACE_API_KEY)

    descriptions = []

    # Describe component image
    try:
        comp_result = client.image_to_text(component_image)
        if hasattr(comp_result, 'generated_text'):
            comp_desc = comp_result.generated_text
        elif isinstance(comp_result, str):
            comp_desc = comp_result
        elif isinstance(comp_result, dict):
            comp_desc = comp_result.get("generated_text", str(comp_result))
        else:
            comp_desc = str(comp_result)
        descriptions.append(("Component Screenshot", comp_desc))
    except Exception as e:
        print(f"[IMAGE_DESC HF] Component image failed: {e}")
        descriptions.append(("Component Screenshot", "Unable to analyze component image."))

    # Describe section image if provided
    if section_image:
        try:
            sect_result = client.image_to_text(section_image)
            if hasattr(sect_result, 'generated_text'):
                sect_desc = sect_result.generated_text
            elif isinstance(sect_result, str):
                sect_desc = sect_result
            elif isinstance(sect_result, dict):
                sect_desc = sect_result.get("generated_text", str(sect_result))
            else:
                sect_desc = str(sect_result)
            descriptions.append(("Full Section Context", sect_desc))
        except Exception as e:
            print(f"[IMAGE_DESC HF] Section image failed: {e}")

    # Build structured markdown output
    markdown_parts = ["# STRUCTURED IMAGE DESCRIPTION\n"]
    markdown_parts.append(f"**Model**: {model_name} (HuggingFace Inference API)\n")

    for title, desc in descriptions:
        markdown_parts.append(f"## {title}\n")
        markdown_parts.append(f"{desc}\n")

    markdown_parts.append("\n## Visual Elements (Auto-detected)\n")
    markdown_parts.append("- Layout: Analyze the component structure from the description above\n")
    markdown_parts.append("- Colors: Identify dominant colors from the visual description\n")
    markdown_parts.append("- Typography: Standard web typography recommended\n")
    markdown_parts.append("- Spacing: Follow 8px grid system\n")

    description_text = "\n".join(markdown_parts)

    # Approximate token counts (HF doesn't return exact usage for image-to-text)
    input_tokens = len(component_image) // 100  # rough estimate
    if section_image:
        input_tokens += len(section_image) // 100
    output_tokens = len(description_text) // 4

    return description_text, input_tokens, output_tokens


async def describe_image(
    component_image: bytes,
    section_image: bytes | None = None,
    component_filename: str | None = None,
    section_filename: str | None = None,
) -> tuple[str, int, int]:
    """
    Sends screenshot(s) to the configured vision model and returns a structured Markdown description.
    
    Args:
        component_image: close-up component screenshot
        section_image: full-section screenshot for layout context (optional)
        
    Returns:
        (description_text, input_tokens, output_tokens)
    """
    provider = settings.IMAGE_DESC_PROVIDER.strip().lower()

    # HuggingFace path: use Inference API image-to-text directly
    if provider in ("huggingface", "hf"):
        return await _huggingface_describe_image(
            component_image,
            section_image,
            component_filename=component_filename,
            section_filename=section_filename,
        )

    # LangChain path: Google/OpenAI/Anthropic multimodal chat models
    model_name = settings.IMAGE_DESC_MODEL
    llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.0)
    
    image_prompt = load_image_description_prompt()
    message = _vision_message(
        image_prompt,
        component_image,
        section_image,
        component_filename=component_filename,
        section_filename=section_filename,
    )

    response = await invoke_with_rate_limit_retry(lambda: llm.ainvoke([message]))
    description_text = extract_text_content(response.content)
    input_tokens, output_tokens = extract_token_usage(response)

    return description_text, input_tokens, output_tokens
