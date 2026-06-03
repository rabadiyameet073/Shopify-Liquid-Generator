import base64
import os
from config import settings
from services.llm_factory import LLMFactory
from langchain_core.messages import HumanMessage

def _load_image_prompt() -> str:
    """Load the versioned visual analyzer prompt from the backend/prompts folder."""
    prompt_path = os.path.join(
        os.path.dirname(__file__), 
        "..", 
        "prompts", 
        "shopify-image-to-description-prompt-v1_0.md"
    )
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()
    return "Analyze the attached screenshot and output a complete STRUCTURED IMAGE DESCRIPTION."

async def describe_image(component_image: bytes, section_image: bytes = None) -> tuple[str, int, int]:
    """
    Sends screenshot(s) to the configured vision model and returns a structured Markdown description.
    
    Args:
        component_image: close-up component screenshot
        section_image: full-section screenshot for layout context (optional)
        
    Returns:
        (description_text, input_tokens, output_tokens)
    """
    provider = settings.IMAGE_DESC_PROVIDER
    model_name = settings.IMAGE_DESC_MODEL
    
    # Initialize dynamic chat model for vision analysis
    llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.0)
    
    # Base64 encode the primary image
    comp_b64 = base64.b64encode(component_image).decode("utf-8")
    
    # Formulate content blocks for vision model
    image_prompt = _load_image_prompt()
    content = [{"type": "text", "text": image_prompt}]
    
    content.append({
        "type": "image_url",
        "image_url": {"url": f"data:image/png;base64,{comp_b64}"}
    })
    
    if section_image:
        sect_b64 = base64.b64encode(section_image).decode("utf-8")
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{sect_b64}"}
        })
        
    message = HumanMessage(content=content)
    
    # Invoke model asynchronously
    response = await llm.ainvoke([message])
    description_text = response.content
    
    # Extract token usage metadata from response
    input_tokens = 0
    output_tokens = 0
    
    if hasattr(response, "response_metadata") and response.response_metadata:
        meta = response.response_metadata
        if "token_usage" in meta:
            input_tokens = meta["token_usage"].get("prompt_tokens", 0)
            output_tokens = meta["token_usage"].get("completion_tokens", 0)
        elif "usage" in meta:
            input_tokens = meta["usage"].get("prompt_tokens", 0)
            output_tokens = meta["usage"].get("completion_tokens", 0)
        elif "usage_metadata" in meta:
            input_tokens = meta["usage_metadata"].get("prompt_token_count", 0) or meta["usage_metadata"].get("input_token_count", 0) or 0
            output_tokens = meta["usage_metadata"].get("candidates_token_count", 0) or meta["usage_metadata"].get("output_token_count", 0) or 0
            
    return description_text, input_tokens, output_tokens
