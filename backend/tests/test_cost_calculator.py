"""
Unit tests for cost_calculator service.

Test cases:
  - test_gpt4o_cost: verify calculate_cost("gpt-4o", 1000, 200) returns correct USD
  - test_claude_cost: verify calculate_cost("claude-sonnet-4-20250514", 3000, 500)
  - test_embedding_cost: verify calculate_cost("text-embedding-3-small", 500) — no output tokens
  - test_unknown_model: verify unknown model returns 0 cost
  - test_zero_tokens: verify 0 tokens returns 0 cost
  - test_get_supported_models: verify all three models are listed
"""

from services.cost_calculator import calculate_cost, get_supported_models

def test_gpt4o_cost():
    assert calculate_cost("gpt-4o", 1000, 200) == 0.0045

def test_claude_cost():
    assert calculate_cost("claude-sonnet-4-20250514", 3000, 500) == 0.0165

def test_embedding_cost():
    assert calculate_cost("text-embedding-3-small", 500) == 0.00001

def test_unknown_model():
    assert calculate_cost("non-existent-model", 1000, 500) == 0.0

def test_zero_tokens():
    assert calculate_cost("gpt-4o", 0, 0) == 0.0

def test_get_supported_models():
    models = get_supported_models()
    assert "gpt-4o" in models
    assert "claude-sonnet-4-20250514" in models
    assert "text-embedding-3-small" in models
    assert "gemini-1.5-flash" in models
    assert "gemini-1.5-pro" in models
