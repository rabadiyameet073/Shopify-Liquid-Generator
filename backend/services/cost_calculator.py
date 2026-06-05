"""
Cost Calculator Service — single source of truth for all AI pricing rates.
Update PRICING dict when providers change rates. Never hardcode rates elsewhere.

Pricing (per 1K tokens):
  - gpt-4o:                    input $0.0025, output $0.010
  - claude-sonnet-4-20250514:  input $0.003,  output $0.015
  - text-embedding-3-small:    input $0.00002, output $0.0

Functions:
  - calculate_cost(model, input_tokens, output_tokens) → float (USD)
  - get_supported_models() → list[str]
"""

PRICING = {
    "gpt-4o": {
        "input": 0.0025 / 1000,
        "output": 0.010 / 1000,
    },
    "claude-sonnet-4-20250514": {
        "input": 0.003 / 1000,
        "output": 0.015 / 1000,
    },
    "claude-3-5-sonnet-20240620": {
        "input": 0.003 / 1000,
        "output": 0.015 / 1000,
    },
    "text-embedding-3-small": {
        "input": 0.00002 / 1000,
        "output": 0.0,
    },
    "gemini-1.5-flash": {
        "input": 0.000075 / 1000,
        "output": 0.00030 / 1000,
    },
    "gemini-1.5-pro": {
        "input": 0.00125 / 1000,
        "output": 0.005 / 1000,
    },
    "gemini-2.5-flash": {
        "input": 0.000075 / 1000,
        "output": 0.00030 / 1000,
    },
    "gemini-2.5-pro": {
        "input": 0.00125 / 1000,
        "output": 0.005 / 1000,
    },
    "gemini-embedding-2": {
        "input": 0.00002 / 1000,
        "output": 0.0,
    },
    "text-embedding-004": {
        "input": 0.00002 / 1000,
        "output": 0.0,
    },
    "models/text-embedding-004": {
        "input": 0.00002 / 1000,
        "output": 0.0,
    },
    # HuggingFace free-tier models (no cost)
    "sentence-transformers/all-MiniLM-L6-v2": {
        "input": 0.0,
        "output": 0.0,
    },
    "Salesforce/blip2-opt-2.7b": {
        "input": 0.0,
        "output": 0.0,
    },
    "HuggingFaceH4/zephyr-7b-beta": {
        "input": 0.0,
        "output": 0.0,
    },
}


def calculate_cost(model: str, input_tokens: int, output_tokens: int = 0) -> float:
    """
    Calculate the USD cost of a model invocation.
    
    Args:
        model: The model identifier string.
        input_tokens: Number of input tokens.
        output_tokens: Number of output tokens.
        
    Returns:
        Rounded float representing cost in USD.
    """
    rates = PRICING.get(model, {"input": 0.0, "output": 0.0})
    return round((input_tokens * rates["input"]) + (output_tokens * rates["output"]), 6)


def get_supported_models() -> list[str]:
    """
    Get the list of supported models in the pricing table.
    """
    return list(PRICING.keys())
