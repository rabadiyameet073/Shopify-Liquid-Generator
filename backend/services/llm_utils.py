"""Shared helpers for LangChain model responses (Gemini, OpenAI, Anthropic)."""


def extract_text_content(content) -> str:
    """Normalize chat model response.content to a plain string."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                parts.append(block.get("text") or block.get("content") or "")
            else:
                parts.append(str(block))
        return "".join(parts)
    return str(content)


def extract_token_usage(response) -> tuple[int, int]:
    """Read input/output token counts from LangChain AIMessage metadata."""
    input_tokens = 0
    output_tokens = 0
    meta = getattr(response, "response_metadata", None) or {}
    if "token_usage" in meta:
        input_tokens = meta["token_usage"].get("prompt_tokens", 0)
        output_tokens = meta["token_usage"].get("completion_tokens", 0)
    elif "usage" in meta:
        input_tokens = meta["usage"].get("prompt_tokens", 0)
        output_tokens = meta["usage"].get("completion_tokens", 0)
    elif "usage_metadata" in meta:
        um = meta["usage_metadata"]
        input_tokens = um.get("prompt_token_count") or um.get("input_token_count") or 0
        output_tokens = um.get("candidates_token_count") or um.get("output_token_count") or 0
    return int(input_tokens or 0), int(output_tokens or 0)
