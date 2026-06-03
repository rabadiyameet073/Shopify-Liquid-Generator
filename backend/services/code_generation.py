import os
import re
import json
from typing import Dict, Tuple
from config import settings
from services.llm_factory import LLMFactory
from langchain_core.prompts import ChatPromptTemplate

_prompt_cache: Dict[str, str] = {}

def _load_system_prompt(version: str) -> str:
    """Load and cache the system prompt file from the backend/prompts directory."""
    if version in _prompt_cache:
        return _prompt_cache[version]
        
    prompt_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "prompts",
        f"shopify-liquid-master-prompt-{version}.md"
    )
    if not os.path.exists(prompt_path):
        # Fall back to using underscores in name if hyphenated version doesn't exist
        prompt_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "prompts",
            f"shopify-liquid-master-prompt-{version.replace('.', '_')}.md"
        )
        
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            content = f.read()
            _prompt_cache[version] = content
            return content
            
    return "You are a senior Shopify Liquid developer. Generate clean, modular Shopify theme files."

def _parse_files_from_response(response_text: str) -> dict[str, str]:
    """
    Parses files out of the markdown response.
    Expects format:
    ```[filepath]
    file content
    ```
    """
    files = {}
    # Pattern to match code blocks with path headers
    pattern = re.compile(r"```([a-zA-Z0-9_\-\.\/]+)\n(.*?)\n```", re.DOTALL)
    matches = pattern.findall(response_text)
    
    for filename, content in matches:
        filename_clean = filename.strip()
        # Ignore common language specifiers that are not paths
        if "/" in filename_clean or "." in filename_clean:
            files[filename_clean] = content.strip()
            
    # Support alternative format [FILE: filepath]
    alt_pattern = re.compile(r"\[FILE:\s*([a-zA-Z0-9_\-\.\/]+)\]\n```[a-zA-Z0-9]*\n(.*?)\n```", re.DOTALL)
    alt_matches = alt_pattern.findall(response_text)
    for filename, content in alt_matches:
        filename_clean = filename.strip()
        files[filename_clean] = content.strip()
        
    return files

async def generate_code(
    image_desc: str,
    user_prompt: str,
    vector_context: str = "",
    section_image_desc: str = ""
) -> Tuple[dict[str, str], int, int]:
    """
    Generates Shopify section files using the configured dynamic LLM via LangChain.
    
    Args:
        image_desc: Structured visual analyzer markdown description
        user_prompt: User's customization instructions
        vector_context: Similar past corrections from Pinecone (RAG context)
        section_image_desc: Full-section visual context description (optional)
        
    Returns:
        (files_dict, input_tokens, output_tokens)
    """
    provider = settings.CODE_GEN_PROVIDER
    model_name = settings.CODE_GEN_MODEL
    
    # Initialize the code generation LLM
    llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.2)
    
    # Load system rules prompt
    system_prompt = _load_system_prompt(settings.SYSTEM_PROMPT_VERSION)
    
    # Create ChatPromptTemplate
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", """
Here is the visual and textual context for the Shopify section to build.

### 1. STRUCTURED IMAGE DESCRIPTION (Close-up component screenshot)
{image_desc}

### 2. FULL-SECTION CONTEXT DESCRIPTION (If provided)
{section_image_desc}

### 3. PAST HUMAN CORRECTIONS (RAG learning context)
{vector_context}

### 4. USER CUSTOMIZATION INSTRUCTIONS
{user_prompt}

Please generate the complete codebase matching the specifications and the Critical Rules. Output each file inside a separate code block labelled with the exact filename (e.g., ```sections/my-section.liquid).
""")
    ])
    
    # Format and invoke LLM
    formatted_messages = prompt_template.format_messages(
        image_desc=image_desc,
        section_image_desc=section_image_desc or "None provided.",
        vector_context=vector_context or "No past corrections available.",
        user_prompt=user_prompt
    )
    
    response = await llm.ainvoke(formatted_messages)
    response_text = response.content
    
    # Parse output files
    files_dict = _parse_files_from_response(response_text)
    
    # Write meta files if missing
    if "meta/description.md" not in files_dict:
        files_dict["meta/description.md"] = f"# Description\n{image_desc}"
        
    if "meta/tags.json" not in files_dict:
        tags = ["shopify"]
        clean_prompt = re.sub(r'[^a-zA-Z\s]', '', user_prompt).lower()
        words = clean_prompt.split()
        for word in ["hero", "banner", "footer", "header", "card", "slider", "grid", "carousel", "dark", "light"]:
            if word in words:
                tags.append(word)
        files_dict["meta/tags.json"] = json.dumps(tags)
        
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
            
    return files_dict, input_tokens, output_tokens
