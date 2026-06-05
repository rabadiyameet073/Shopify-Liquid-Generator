import os
from services.prompt_loader import load_image_description_prompt, load_master_prompt

def test_load_image_description_prompt():
    prompt = load_image_description_prompt()
    assert prompt is not None
    assert len(prompt) > 100
    assert "IMAGE-TO-DESCRIPTION PROMPT" in prompt
    assert "Shopify Design Visual Analyzer" in prompt

def test_load_master_prompt():
    prompt = load_master_prompt("v2_0")
    assert prompt is not None
    assert len(prompt) > 100
    assert "SHOPIFY LIQUID MASTER PROMPT" in prompt
    assert "Version 2.0" in prompt
