"""Retry LangChain model calls on transient Gemini rate limits."""

import asyncio
from typing import Awaitable, Callable, TypeVar

T = TypeVar("T")


def _is_rate_limit_error(exc: BaseException) -> bool:
    text = str(exc).lower()
    return "429" in str(exc) or "quota" in text or "resourceexhausted" in text


async def invoke_with_rate_limit_retry(
    call: Callable[[], Awaitable[T]],
    *,
    max_attempts: int = 3,
    base_delay_sec: float = 5.0,
) -> T:
    """Retry async LLM calls when Gemini returns 429 / quota errors."""
    last_exc: BaseException | None = None
    for attempt in range(max_attempts):
        try:
            return await call()
        except Exception as exc:
            last_exc = exc
            if not _is_rate_limit_error(exc) or attempt >= max_attempts - 1:
                raise
            delay = base_delay_sec * (2 ** attempt)
            print(f"[LLM] Rate limited, retrying in {delay:.0f}s (attempt {attempt + 1}/{max_attempts})")
            await asyncio.sleep(delay)
    raise last_exc  # type: ignore[misc]
