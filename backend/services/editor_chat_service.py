"""
IDE side-chat: Hugging Face for conversational replies; Gemini + master prompt for code edits.
"""

import json
import re
from typing import Dict, Tuple

from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate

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
) -> Tuple[str, int, int]:
    """Short conversational reply via Hugging Face Inference API (free tier)."""
    provider = settings.EDITOR_CHAT_PROVIDER
    model_name = settings.EDITOR_CHAT_MODEL

    try:
        llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.7)
    except Exception as e:
        print(f"[CHAT HF] Unavailable, using fallback message: {e}")
        return (
            f"Understood — I'll update the workspace for: {instruction}",
            0,
            0,
        )

    system = (
        "You are a helpful Shopify theme coding assistant in an IDE chat panel. "
        "Reply in 1-3 short sentences. Confirm what you will change. Do not output code."
    )
    human = (
        f"User request: {instruction}\n"
        f"Active file: {active_file or 'none'}\n"
        f"Workspace files: {', '.join(file_paths[:20])}"
    )

    is_hf = provider.strip().lower() in ("huggingface", "hf")
    if is_hf:
        prompt_str = f"<|system|>\n{system}</s>\n<|user|>\n{human}</s>\n<|assistant|>\n"
        input_data = prompt_str
    else:
        prompt = ChatPromptTemplate.from_messages([
            ("system", system),
            ("human", human),
        ])
        input_data = prompt.format_messages()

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
            text = f"I'll apply your changes: {instruction}"
        return text[:2000], in_tok, out_tok
    except Exception as e:
        print(f"[CHAT HF] invoke failed: {e}")
        return f"I'll apply your changes: {instruction}", 0, 0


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
) -> Tuple[Dict[str, str], int, int]:
    """Apply edits using Gemini + shopify-liquid-master-prompt (same as pipeline codegen)."""
    provider = settings.EDITOR_CODE_PROVIDER
    model_name = settings.EDITOR_CODE_MODEL or settings.CODE_GEN_MODEL

    llm = LLMFactory.get_chat_model(provider, model_name, temperature=0.15)
    master_prompt = load_master_prompt(settings.SYSTEM_PROMPT_VERSION)

    workspace_files_desc = ""
    for filepath, content in files.items():
        workspace_files_desc += f"\n--- FILE: {filepath} ---\n{content}\n"

    human_prompt = """The user is editing their Shopify section in the IDE.

### CURRENT WORKSPACE FILES
{workspace_files_desc}

### ACTIVE FILE
{active_file}

### USER CHANGE REQUEST
{instruction}

{editor_suffix}
"""

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", master_prompt),
        ("human", human_prompt),
    ])

    formatted_messages = prompt_template.format_messages(
        workspace_files_desc=workspace_files_desc,
        active_file=active_file or "None selected",
        instruction=instruction,
        editor_suffix=_EDITOR_CODE_SUFFIX,
    )

    total_in = 0
    total_out = 0
    last_text = ""

    for attempt in range(2):
        response = await invoke_with_rate_limit_retry(lambda: llm.ainvoke(formatted_messages))
        response_text = extract_text_content(response.content).strip()
        last_text = response_text
        in_tok, out_tok = extract_token_usage(response)
        total_in += in_tok
        total_out += out_tok

        updated = _parse_files_from_response(response_text)
        if not updated:
            updated = _parse_json_patch(response_text) or {}

        if updated:
            return updated, total_in, total_out

        if attempt == 0:
            formatted_messages = list(formatted_messages) + [
                HumanMessage(
                    content=(
                        "Your reply did not include parseable file blocks. "
                        "Reply again with fenced blocks only — exact paths like "
                        "```sections/name.liquid``` and ```assets/section-name.css```."
                    )
                )
            ]

    print(f"[CHAT GEMINI] No files parsed. Snippet: {last_text[:500]}")
    return {}, total_in, total_out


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

    hf_message, hf_in, hf_out = await _huggingface_chat_reply(
        instruction, active_file, file_paths
    )

    updated_files, gem_in, gem_out = await _gemini_code_patch(
        files, active_file, instruction
    )

    total_in = hf_in + gem_in
    total_out = hf_out + gem_out

    if updated_files:
        changed = ", ".join(updated_files.keys())
        message = f"{hf_message}\n\nUpdated: {changed}"
    else:
        message = (
            f"{hf_message}\n\n"
            "I could not produce file changes this time. "
            "Check GEMINI_API_KEY/quota or try a simpler instruction."
        )

    return updated_files, message, total_in, total_out
