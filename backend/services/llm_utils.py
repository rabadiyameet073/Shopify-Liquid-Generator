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
    """Read input/output token counts from LangChain AIMessage metadata.
    
    Supports:
      - OpenAI:   response_metadata.token_usage.{prompt_tokens, completion_tokens}
      - Gemini:   response_metadata.usage_metadata.{prompt_token_count, candidates_token_count}
      - Anthropic: response_metadata.usage.{input_tokens, output_tokens}
      - Direct usage_metadata attribute (newer LangChain versions)
    """
    input_tokens = 0
    output_tokens = 0

    # Check direct usage_metadata attribute first (newer LangChain / Gemini integration)
    usage_meta = getattr(response, "usage_metadata", None)
    if usage_meta and isinstance(usage_meta, dict):
        input_tokens = (
            usage_meta.get("input_tokens")
            or usage_meta.get("prompt_token_count")
            or usage_meta.get("prompt_tokens")
            or 0
        )
        output_tokens = (
            usage_meta.get("output_tokens")
            or usage_meta.get("candidates_token_count")
            or usage_meta.get("completion_tokens")
            or 0
        )
        if input_tokens or output_tokens:
            return int(input_tokens or 0), int(output_tokens or 0)

    # Fall back to response_metadata dict
    meta = getattr(response, "response_metadata", None) or {}
    if "token_usage" in meta:
        input_tokens = meta["token_usage"].get("prompt_tokens", 0)
        output_tokens = meta["token_usage"].get("completion_tokens", 0)
    elif "usage" in meta:
        input_tokens = meta["usage"].get("prompt_tokens") or meta["usage"].get("input_tokens") or 0
        output_tokens = meta["usage"].get("completion_tokens") or meta["usage"].get("output_tokens") or 0
    elif "usage_metadata" in meta:
        um = meta["usage_metadata"]
        input_tokens = (
            um.get("prompt_token_count")
            or um.get("input_token_count")
            or um.get("input_tokens")
            or 0
        )
        output_tokens = (
            um.get("candidates_token_count")
            or um.get("output_token_count")
            or um.get("output_tokens")
            or 0
        )
    return int(input_tokens or 0), int(output_tokens or 0)
