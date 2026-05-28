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

# TODO: Define PRICING dictionary with per-token rates for all three models
# TODO: Implement calculate_cost() function
# TODO: Implement get_supported_models() function
