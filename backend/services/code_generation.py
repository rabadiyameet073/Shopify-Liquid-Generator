import re
import json
from typing import Dict, Tuple
from config import settings
from services.llm_factory import LLMFactory
from services.llm_retry import invoke_with_rate_limit_retry
from services.llm_utils import extract_text_content, extract_token_usage
from services.prompt_loader import load_master_prompt
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage

_CODEGEN_HUMAN_SUFFIX = """
Apply EVERY rule in the system prompt (CRITICAL RULES, FILE STRUCTURE, OUTPUT FORMAT, CONNECTION CHECKLIST).
Do not skip the 8px grid, px-only units, no <h1>, no underscores in class names, and all schema rules.

Output each file as its own fenced code block with the exact path on the first line, for example:
```sections/hero-banner.liquid
...content...
```
```assets/section-hero-banner.css
...content...
```
```schema/hero-banner.json
...content...
```

Include at minimum: sections/*.liquid, assets/*.css, and schema/*.json (plus assets/*.js only if required).
"""


def _load_system_prompt(version: str) -> str:
    """Load shopify-liquid-master-prompt from backend/prompts."""
    return load_master_prompt(version)

def _is_file_path(label: str) -> bool:
    """True if a code-fence label looks like a project file path."""
    label = label.strip().lower()
    if label in ("liquid", "css", "js", "json", "html", "markdown", "md", "txt", "javascript"):
        return False
    return "/" in label or label.endswith((".liquid", ".css", ".js", ".json", ".md"))


def _parse_files_from_response(response_text: str) -> dict[str, str]:
    """
    Parse generated files from LLM output (fenced paths, FILE markers, headings).
    """
    files: dict[str, str] = {}

    # ```sections/foo.liquid\n...\n```
    pattern = re.compile(r"```([^\n`]+)\n(.*?)```", re.DOTALL)
    for label, content in pattern.findall(response_text):
        label_clean = label.strip()
        if _is_file_path(label_clean):
            files[label_clean] = content.strip()

    # [FILE: sections/foo.liquid] + fence
    alt_pattern = re.compile(
        r"\[FILE:\s*([a-zA-Z0-9_\-\.\/]+)\]\s*\n```[a-zA-Z0-9]*\n(.*?)```",
        re.DOTALL,
    )
    for filename, content in alt_pattern.findall(response_text):
        files[filename.strip()] = content.strip()

    # ### sections/foo.liquid
    heading_pattern = re.compile(
        r"#{1,3}\s*([a-zA-Z0-9_\-\.\/]+\.(?:liquid|css|js|json|md))\s*\n+```[a-zA-Z0-9]*\n(.*?)```",
        re.DOTALL,
    )
    for filename, content in heading_pattern.findall(response_text):
        files[filename.strip()] = content.strip()

    # Bare path line immediately before a fence
    line_path_pattern = re.compile(
        r"(?:^|\n)(sections/[^\n]+\.liquid|assets/[^\n]+\.(?:css|js)|schema/[^\n]+\.json|meta/[^\n]+\.(?:json|md))\s*\n+```[a-zA-Z0-9]*\n(.*?)```",
        re.DOTALL,
    )
    for filename, content in line_path_pattern.findall(response_text):
        files[filename.strip()] = content.strip()

    # Fallback: Closest preceding file path matching for non-standard formats
    has_liquid = any(k.endswith(".liquid") for k in files)
    if not files or not has_liquid:
        path_regex = re.compile(
            r"\b(sections/[a-zA-Z0-9_\-\./]+\.liquid|assets/[a-zA-Z0-9_\-\./]+\.(?:css|js)|schema/[a-zA-Z0-9_\-\./]+\.json|meta/[a-zA-Z0-9_\-\./]+\.(?:json|md))\b"
        )
        paths = []
        for match in path_regex.finditer(response_text):
            paths.append((match.group(1), match.end()))

        fence_regex = re.compile(r"```[a-zA-Z0-9]*\n(.*?)\n```", re.DOTALL)
        fences = []
        for match in fence_regex.finditer(response_text):
            fences.append((match.group(1), match.start()))

        for content, fence_start in fences:
            closest_path = None
            closest_dist = float("inf")
            for path_name, path_end in paths:
                if path_end <= fence_start:
                    dist = fence_start - path_end
                    if dist < closest_dist:
                        closest_dist = dist
                        closest_path = path_name
            if closest_path and closest_dist < 1000:
                files[closest_path] = content.strip()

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
    
    # Create Human ChatPromptTemplate and prepend static SystemMessage.
    # This prevents LangChain from parsing Shopify/JSON braces in the system prompt.
    human_prompt = ChatPromptTemplate.from_messages([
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

Please generate the complete codebase from the structured description and user instructions.
{codegen_suffix}
""")
    ])
    
    # Format and invoke LLM
    formatted_human = human_prompt.format_messages(
        image_desc=image_desc,
        section_image_desc=section_image_desc or "None provided.",
        vector_context=vector_context or "No past corrections available.",
        user_prompt=user_prompt,
        codegen_suffix=_CODEGEN_HUMAN_SUFFIX,
    )
    
    formatted_messages = [SystemMessage(content=system_prompt)] + formatted_human
    
    response = await invoke_with_rate_limit_retry(lambda: llm.ainvoke(formatted_messages))
    response_text = extract_text_content(response.content)
    input_tokens, output_tokens = extract_token_usage(response)
    
    files_dict = _parse_files_from_response(response_text)

    # ── Self-Healing validation loop via Shopify theme check ──
    from services.mcp_validator import run_theme_check, format_offenses
    
    attempts = 0
    max_heal_attempts = 2
    
    while attempts < max_heal_attempts:
        offenses = run_theme_check(files_dict)
        if not offenses:
            break
            
        attempts += 1
        print(f"[CODE_GEN] Found {len(offenses)} validation issues. Self-healing attempt {attempts}/{max_heal_attempts}...")
        
        # Build correction prompt
        formatted_error_report = format_offenses(offenses)
        correction_messages = formatted_messages + [
            HumanMessage(content=f"""
The code you generated has the following validation offenses from `shopify theme check` linter:

{formatted_error_report}

Please fix ALL listed offenses. Output the updated code files in their entirety (using the same path code-fences). Maintain the original functionality and fix the syntax or schema errors completely.
""")
        ]
        
        heal_response = await invoke_with_rate_limit_retry(lambda: llm.ainvoke(correction_messages))
        heal_text = extract_text_content(heal_response.content)
        
        # Track token usage
        in_t, out_t = extract_token_usage(heal_response)
        input_tokens += in_t
        output_tokens += out_t
        
        # Overwrite file dict with new healed code
        files_dict = _parse_files_from_response(heal_text)

    has_liquid = any(k.endswith(".liquid") for k in files_dict)
    if not has_liquid:
        snippet = (response_text or "")[:800]
        print(
            "[CODE_GEN] Warning: No .liquid files found in the single Gemini response. Snippet:\n"
            f"{snippet}"
        )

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
        
    return files_dict, input_tokens, output_tokens
