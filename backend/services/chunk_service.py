"""
Chunk Service — splits improvement signals into embeddable chunks (V3 Flow D).
Uses LangChain + Gemini for improvement summaries.
"""

import re
from typing import List, Tuple

from config import settings
from langchain_core.prompts import ChatPromptTemplate
from services.llm_factory import LLMFactory
from services.llm_utils import extract_text_content, extract_token_usage


def chunk_improvement_sources(
    diff_text: str,
    user_prompt: str,
    image_description: str,
    tags: list[str],
    improvement_summary: str,
    max_chunk_chars: int = 2000,
) -> List[str]:
    """
    Build one or more text chunks from diff, prompt, description, tags, and summary.
    """
    header = (
        f"Tags: {', '.join(tags) if tags else 'shopify'}\n"
        f"User prompt: {user_prompt or 'N/A'}\n"
        f"Summary: {improvement_summary}\n\n"
    )
    chunks: List[str] = []

    if image_description and image_description.strip():
        desc_chunk = f"{header}### Section context\n{image_description.strip()[:max_chunk_chars]}"
        chunks.append(desc_chunk)

    if diff_text and diff_text.strip():
        # Split large diffs by file boundary (--- a/ lines)
        sections = re.split(r"(?=--- a/|--- /dev/null)", diff_text)
        sections = [s.strip() for s in sections if s.strip()]
        if not sections:
            sections = [diff_text]

        for section in sections:
            body = f"{header}### Code diff\n{section}"
            while len(body) > max_chunk_chars:
                chunks.append(body[:max_chunk_chars])
                body = body[max_chunk_chars:]
            if body.strip():
                chunks.append(body)

    if not chunks and improvement_summary:
        chunks.append(f"{header}### Improvement\n{improvement_summary}")

    return chunks or [header.strip() or "Shopify section improvement"]


async def generate_improvement_summary(
    diff_text: str,
    user_prompt: str,
    tags: list[str],
) -> Tuple[str, int, int]:
    """
    LLM-generated plain-English summary of what changed and why (LangChain + Gemini).
    Returns (summary, input_tokens, output_tokens).
    """
    if not diff_text.strip():
        return "No code changes detected.", 0, 0

    llm = LLMFactory.get_chat_model(
        settings.CODE_GEN_PROVIDER,
        settings.CODE_GEN_MODEL,
        temperature=0.0,
    )
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You summarize Shopify theme code diffs for a learning database. "
            "Reply in 2-4 short bullet points: what changed and why it helps merchants or responsiveness.",
        ),
        (
            "human",
            "Tags: {tags}\nUser goal: {user_prompt}\n\nDiff:\n{diff_text}",
        ),
    ])
    messages = prompt.format_messages(
        tags=", ".join(tags) if tags else "shopify",
        user_prompt=user_prompt or "N/A",
        diff_text=diff_text[:12000],
    )
    response = await llm.ainvoke(messages)
    summary = extract_text_content(response.content).strip()
    in_tok, out_tok = extract_token_usage(response)
    return summary or "User refinements applied to generated section.", in_tok, out_tok
