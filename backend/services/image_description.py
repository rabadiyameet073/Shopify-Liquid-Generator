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
    import httpx
    from langchain_core.messages import SystemMessage, HumanMessage

    model_name = settings.IMAGE_DESC_MODEL
    api_key = settings.HUGGINGFACE_API_KEY
    headers = {"Authorization": f"Bearer {api_key}"}
    url = f"https://router.huggingface.co/hf-inference/models/{model_name}"

    descriptions = []

    # Describe component image
    comp_desc = None
    try:
        async with httpx.AsyncClient() as http_client:
            resp = await http_client.post(url, headers=headers, content=component_image, timeout=60.0)
            if resp.status_code == 403:
                raise ValueError(
                    "HuggingFace API returned 403 Forbidden. "
                    "Your Hugging Face token lacks the 'Make calls to Inference Providers' permission. "
                    "Please create a new fine-grained token with this scope at https://huggingface.co/settings/tokens"
                )
            if resp.status_code != 200:
                raise ValueError(f"HuggingFace API returned status code {resp.status_code}: {resp.text}")
            res_json = resp.json()
            if isinstance(res_json, list) and len(res_json) > 0:
                comp_desc = res_json[0].get("generated_text", str(res_json))
            elif isinstance(res_json, dict):
                comp_desc = res_json.get("generated_text", str(res_json))
            else:
                comp_desc = str(res_json)
        descriptions.append(("Component Screenshot", comp_desc))
    except Exception as e:
        print(f"[IMAGE_DESC HF] Component image failed: {e}")
        raise ValueError(f"HuggingFace image description failed: {e}") from e

    # Describe section image if provided
    sect_desc = None
    if section_image:
        try:
            async with httpx.AsyncClient() as http_client:
                resp = await http_client.post(url, headers=headers, content=section_image, timeout=60.0)
                if resp.status_code == 200:
                    res_json = resp.json()
                    if isinstance(res_json, list) and len(res_json) > 0:
                        sect_desc = res_json[0].get("generated_text", str(res_json))
                    elif isinstance(res_json, dict):
                        sect_desc = res_json.get("generated_text", str(res_json))
                    else:
                        sect_desc = str(res_json)
                    descriptions.append(("Full Section Context", sect_desc))
        except Exception as e:
            print(f"[IMAGE_DESC HF] Section image failed: {e}")

    # Now use the HuggingFace text model to format/enrich the description based on the system prompt
    try:
        image_prompt = load_image_description_prompt()
        system_content = image_prompt
        human_content = (
            "Here are the raw visual descriptions extracted from the Shopify section screenshot(s):\n\n"
            f"Component image description: {comp_desc}\n"
        )
        if sect_desc:
            human_content += f"Full section context: {sect_desc}\n"
            
        human_content += (
            "\nBased on the above descriptions, please produce a complete, accurate "
            "and fully structured Shopify Design Visual Analyzer description matching "
            "the format and constraints outlined in your system instructions. "
            "Return ONLY the structured description and no conversational headers/footers."
        )

        text_model_name = settings.EDITOR_CHAT_MODEL  # HuggingFaceH4/zephyr-7b-beta
        chat_llm = LLMFactory.get_chat_model("huggingface", text_model_name, temperature=0.1)
        
        response = await chat_llm.ainvoke([
            SystemMessage(content=system_content),
            HumanMessage(content=human_content)
        ])
        description_text = extract_text_content(response.content).strip()
    except Exception as text_err:
        print(f"[IMAGE_DESC HF] Formatting with text model failed: {text_err}. Falling back to default format.")
        # Build structured markdown output as fallback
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
    model_name = settings.IMAGE_DESC_MODEL

    # HuggingFace path: use Inference API image-to-text directly (free tier)
    if provider in ("huggingface", "hf"):
        return await _huggingface_describe_image(
            component_image,
            section_image,
            component_filename=component_filename,
            section_filename=section_filename,
        )

    # LangChain multimodal path with ordered fallbacks
    vision_candidates: list[tuple[str, str]] = []
    if provider not in ("huggingface", "hf"):
        vision_candidates.append((provider, model_name))
    if settings.OPENAI_API_KEY:
        vision_candidates.append(("openai", "gpt-4o"))
    if settings.GEMINI_API_KEY:
        vision_candidates.append(("google", "gemini-2.5-flash"))

    # Deduplicate while preserving order
    seen: set[tuple[str, str]] = set()
    unique_candidates = []
    for item in vision_candidates:
        if item not in seen:
            seen.add(item)
            unique_candidates.append(item)

    if not unique_candidates:
        raise ValueError(
            "No vision provider available. Configure HUGGINGFACE_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY."
        )

    image_prompt = load_image_description_prompt()
    message = _vision_message(
        image_prompt,
        component_image,
        section_image,
        component_filename=component_filename,
        section_filename=section_filename,
    )

    last_err: Exception | None = None
    for candidate_provider, candidate_model in unique_candidates:
        try:
            llm = LLMFactory.get_chat_model(candidate_provider, candidate_model, temperature=0.0)
            response = await invoke_with_rate_limit_retry(
                lambda model=llm: model.ainvoke([message])
            )
            description_text = extract_text_content(response.content).strip()
            input_tokens, output_tokens = extract_token_usage(response)
            print(f"[IMAGE_DESC] Vision succeeded via {candidate_provider}/{candidate_model}")
            return description_text, input_tokens, output_tokens
        except Exception as err:
            last_err = err
            print(f"[IMAGE_DESC] Vision failed via {candidate_provider}/{candidate_model}: {err}")

    raise ValueError(f"All vision providers failed. Last error: {last_err}") from last_err
