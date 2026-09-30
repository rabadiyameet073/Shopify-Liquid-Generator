"""
IDE side-chat: Hugging Face for conversational replies; Gemini + master prompt for code edits.
"""

import json
import re
from typing import Dict, Tuple

from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from services.code_generation import _parse_files_from_response
from services.llm_factory import LLMFactory
from services.llm_retry import invoke_with_rate_limit_retry
from services.llm_utils import extract_text_content, extract_token_usage
from services.prompt_loader import load_master_prompt

_EDITOR_CODE_SUFFIX = """
# WORKSPACE EDITOR MODE (in addition to all rules above)

You are editing an EXISTING Shopify section workspace — not building from a screenshot.

Rules for this turn:
- Apply ONLY the user's requested change(s).
- Obey every CRITICAL RULE in the system prompt for all new/edited lines.
- Return ONLY files that changed, each as a fenced block with the exact path on the first line, e.g.:
```sections/hero-banner.liquid
...full updated file content...
```
```assets/section-hero-banner.css
...full updated file content...
```
- If a file does not need changes, omit it from the response.
- Do not add commentary outside the code blocks.
"""


async def _huggingface_chat_reply(
    instruction: str,
    active_file: str | None,
    file_paths: list[str],
    is_conversational: bool = False,
) -> Tuple[str, int, int]:
    """Short conversational reply via Hugging Face Inference API (free tier)."""
    provider = settings.EDITOR_CHAT_PROVIDER
    model_name = settings.EDITOR_CHAT_MODEL

    try:
        llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.7)
    except Exception as e:
        print(f"[CHAT HF] Unavailable, using fallback message: {e}")
        return (
            "Hello! How can I help you edit your Shopify section today?" if is_conversational else f"Understood — I'll update the workspace for: {instruction}",
            0,
            0,
        )

    if is_conversational:
        system = (
            "You are a helpful Shopify theme coding assistant in an IDE chat panel. "
            "The user is greeting you or asking a general question. "
            "Reply naturally, concisely (1-3 sentences), and offer to help them edit their Shopify Liquid/CSS workspace code."
        )
    else:
        system = (
            "You are a helpful Shopify theme coding assistant in an IDE chat panel. "
            "Reply in 1-3 short sentences. Confirm what you will change. Do not output code."
        )

    human = (
        f"User request: {instruction}\n"
        f"Active file: {active_file or 'none'}\n"
        f"Workspace files: {', '.join(file_paths[:20])}"
    )

    # Use raw messages instead of ChatPromptTemplate to avoid brace parsing issues
    input_data = [SystemMessage(content=system), HumanMessage(content=human)]

    try:
        response = await llm.ainvoke(input_data)
        if isinstance(response, str):
            text = response.strip()
            if "<|assistant|>" in text:
                text = text.split("<|assistant|>")[-1].strip()
            in_tok, out_tok = 0, 0
        else:
            text = extract_text_content(response.content).strip()
            in_tok, out_tok = extract_token_usage(response)

        if not text:
            text = "Hello! How can I help you edit your Shopify section today?" if is_conversational else f"I'll apply your changes: {instruction}"
        return text[:2000], in_tok, out_tok
    except Exception as e:
        print(f"[CHAT HF] invoke failed: {e}. Trying fallback to code model...")
        try:
            provider = settings.EDITOR_CODE_PROVIDER
            model_name = settings.EDITOR_CODE_MODEL or settings.CODE_GEN_MODEL
            fallback_llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.7)
            
            if is_conversational:
                system = (
                    "You are a helpful Shopify theme coding assistant in an IDE chat panel. "
                    "The user is greeting you or asking a general question. "
                    "Reply naturally, concisely (1-3 sentences), and offer to help them edit their Shopify Liquid/CSS workspace code."
                )
            else:
                system = (
                    "You are a helpful Shopify theme coding assistant in an IDE chat panel. "
                    "The user is asking a conversational question or has greeted you. "
                    "Reply naturally and helpfully to the user's message, keeping your response concise (1-3 sentences). "
                    "If they ask to make changes, guide them. If they say hi/hello, greet them back and ask how you can help."
                )
            human = (
                f"User message: {instruction}\n"
                f"Active file: {active_file or 'none'}\n"
                f"Workspace files: {', '.join(file_paths[:10])}"
            )
            response = await fallback_llm.ainvoke([SystemMessage(content=system), HumanMessage(content=human)])
            text = extract_text_content(response.content).strip()
            in_tok, out_tok = extract_token_usage(response)
            return text[:2000], in_tok, out_tok
        except Exception as fallback_err:
            print(f"[CHAT HF] Fallback also failed: {fallback_err}")
            return "Hello! How can I help you edit your Shopify section today?", 0, 0


def _parse_json_patch(response_text: str) -> Dict[str, str] | None:
    cleaned = response_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\n", "", cleaned)
        cleaned = re.sub(r"\n```$", "", cleaned)
        cleaned = cleaned.strip()
    try:
        data = json.loads(cleaned)
        files = data.get("files", {})
        if isinstance(files, dict) and files:
            return {k: str(v) for k, v in files.items()}
    except Exception:
        pass
    return None


async def _gemini_code_patch(
    files: Dict[str, str],
    active_file: str | None,
    instruction: str,
) -> Tuple[Dict[str, str], int, int, str]:
    """Apply edits using Gemini + shopify-liquid-master-prompt (same as pipeline codegen)."""
    provider = settings.EDITOR_CODE_PROVIDER
    model_name = settings.EDITOR_CODE_MODEL or settings.CODE_GEN_MODEL

    llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.15)
    master_prompt = load_master_prompt(settings.SYSTEM_PROMPT_VERSION)

    workspace_files_desc = ""
    for filepath, content in files.items():
        workspace_files_desc += f"\n--- FILE: {filepath} ---\n{content}\n"

    # Build human message as a plain string to avoid LangChain template parsing
    # issues with Shopify Liquid braces ({{ }}, {% %}) in workspace files
    human_content = (
        "The user is editing their Shopify section in the IDE.\n\n"
        "### CURRENT WORKSPACE FILES\n"
        f"{workspace_files_desc}\n\n"
        "### ACTIVE FILE\n"
        f"{active_file or 'None selected'}\n\n"
        "### USER CHANGE REQUEST\n"
        f"{instruction}\n\n"
        f"{_EDITOR_CODE_SUFFIX}"
    )

    formatted_messages = [
        SystemMessage(content=master_prompt),
        HumanMessage(content=human_content),
    ]

    response = await invoke_with_rate_limit_retry(lambda: llm.ainvoke(formatted_messages))
    response_text = extract_text_content(response.content).strip()
    total_in, total_out = extract_token_usage(response)

    updated = _parse_files_from_response(response_text)
    if not updated:
        updated = _parse_json_patch(response_text) or {}

    # ── Self-Healing validation loop via Shopify theme check ──
    if updated:
        from services.mcp_validator import run_theme_check, format_offenses
        
        attempts = 0
        max_heal_attempts = 2
        
        while attempts < max_heal_attempts:
            # Merge proposed updates into full files dict for complete-context validation
            merged_files = {**files, **updated}
            
            # Run linter on the merged files
            offenses = run_theme_check(merged_files)
            
            # Filter offenses so we only check files that were actually modified/added in 'updated'
            offenses = [item for item in offenses if item["file"] in updated]
            
            if not offenses:
                break
                
            attempts += 1
            print(f"[EDITOR_CHAT] Found {len(offenses)} validation issues. Self-healing attempt {attempts}/{max_heal_attempts}...")
            
            formatted_error_report = format_offenses(offenses)
            correction_messages = formatted_messages + [
                HumanMessage(content=f"""
The code edits you proposed have the following validation offenses from `shopify theme check` linter:

{formatted_error_report}

Please fix ALL listed offenses. Output the updated code files in their entirety (using the same path code-fences). Maintain the original functionality and fix the syntax or schema errors completely.
""")
            ]
            
            heal_response = await invoke_with_rate_limit_retry(lambda: llm.ainvoke(correction_messages))
            heal_text = extract_text_content(heal_response.content).strip()
            
            # Track token usage
            in_t, out_t = extract_token_usage(heal_response)
            total_in += in_t
            total_out += out_t
            
            updated = _parse_files_from_response(heal_text)
            if not updated:
                updated = _parse_json_patch(heal_text) or {}

    if not updated:
        print(f"[CHAT GEMINI] Warning: No files parsed in the single Gemini response. Snippet: {response_text[:500]}")

    return updated, total_in, total_out, response_text


def is_conversational(instruction: str) -> bool:
    """Detect if the user instruction is a conversational message (greeting, general question) vs code edit request."""
    # Normalize instruction
    text = instruction.strip().lower()
    
    # Simple list of greetings / small talk
    greetings = {
        "hello", "hi", "hey", "hola", "greetings", "good morning", "good afternoon", "good evening", 
        "how are you", "how's it going", "howdy", "yo", "what's up", "sup", "thank you", "thanks", 
        "ok", "okay", "cool", "nice", "awesome", "perfect", "clear"
    }
    # Check if text is exactly a greeting or a greeting followed by punctuation
    clean_text = re.sub(r"[^\w\s]", "", text).strip()
    if clean_text in greetings:
        return True
        
    # Check if it is a general question about capabilities or help
    general_queries = [
        "what do you do", "what is this", "who are you", "how does this work", "how do i use", 
        "help", "help me", "show help", "what are your capabilities", "explain this project"
    ]
    if any(q in clean_text for q in general_queries):
        return True
        
    # Check if it has explicit coding instructions
    action_words = {
        "change", "modify", "update", "create", "make", "add", "remove", "delete", "replace",
        "fix", "solve", "color", "button", "text", "style", "css", "liquid", "html", "js",
        "schema", "header", "footer", "section", "font", "size", "padding", "margin", "border",
        "hide", "show", "render"
    }
    words = set(clean_text.split())
    if len(words) <= 3 and not words.intersection(action_words):
        # Very short message without programming action words is conversational
        return True
        
    return False


async def modify_code_with_chat(
    files: Dict[str, str],
    active_file: str | None,
    instruction: str,
) -> Tuple[Dict[str, str], str, int, int]:
    """
    Hugging Face: conversational message for the chat panel.
    Gemini + master prompt: code file patches.

    Returns:
        (updated_files, assistant_message, input_tokens, output_tokens)
    """
    file_paths = list(files.keys())

    is_conv = is_conversational(instruction)

    if is_conv:
        hf_message, hf_in, hf_out = await _huggingface_chat_reply(
            instruction, active_file, file_paths, is_conversational=True
        )
        return {}, hf_message, hf_in, hf_out

    hf_message, hf_in, hf_out = await _huggingface_chat_reply(
        instruction, active_file, file_paths, is_conversational=False
    )

    updated_files, gem_in, gem_out, raw_response = await _gemini_code_patch(
        files, active_file, instruction
    )

    total_in = hf_in + gem_in
    total_out = hf_out + gem_out

    if updated_files:
        changed = ", ".join(updated_files.keys())
        message = f"{hf_message}\n\nUpdated: {changed}"
    else:
        # Check if the LLM response contained code blocks, indicating an edit was attempted
        has_code_blocks = "```" in raw_response
        if has_code_blocks:
            key_hint = settings.provider_key_hint(settings.EDITOR_CODE_PROVIDER)
            message = (
                f"{hf_message}\n\n"
                "I could not produce file changes this time. "
                f"Check {key_hint}/quota or try a simpler instruction."
            )
        else:
            message = hf_message

    return updated_files, message, total_in, total_out
