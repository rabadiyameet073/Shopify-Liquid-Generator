"""
Preview Context Service — generates mock Shopify data from schema.json for live preview.

Function:
  - generate_preview_context(schema_json: str) → dict

Mock value mapping by schema setting type:
  - text         → "Sample heading text"
  - richtext     → "<p>Sample paragraph content</p>"
  - image_picker → None (placeholder)
  - color        → "#000000"
  - range        → midpoint of min/max
  - checkbox     → True
  - select       → first option value
  - url          → "#"
  - focal_point  → "50% 50%"

Returns: { "section": { "settings": { ... }, "id": "preview", "blocks": [...] } }
"""

import json
from typing import Any


# Default mock values by Shopify setting type
MOCK_VALUES = {
    "text": "Sample heading text",
    "textarea": "Sample paragraph content with more detail to preview layout behavior.",
    "richtext": "<p>Sample paragraph content</p>",
    "image_picker": None,
    "color": "#000000",
    "color_background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    "checkbox": True,
    "url": "#",
    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "html": "<div>Sample HTML content</div>",
    "article": None,
    "blog": None,
    "collection": None,
    "collection_list": [],
    "product": None,
    "product_list": [],
    "page": None,
    "link_list": None,
    "font_picker": "assistant_n4",
    "number": 0,
    "liquid": "",
    "inline_richtext": "Sample inline text",
    "header": None,
    "paragraph": None,
}


def _get_mock_value(setting: dict) -> Any:
    """
    Generate a mock value for a single Shopify schema setting based on its type.
    
    Args:
        setting: A single setting dict from the schema (must contain 'type' and 'id').
        
    Returns:
        A sensible mock value for the setting type.
    """
    setting_type = setting.get("type", "text")
    
    # Use default value if provided in schema
    if "default" in setting:
        return setting["default"]
    
    # Handle range type with min/max
    if setting_type == "range":
        min_val = setting.get("min", 0)
        max_val = setting.get("max", 100)
        step = setting.get("step", 1)
        midpoint = (min_val + max_val) / 2
        # Round to nearest step
        midpoint = round(midpoint / step) * step
        return midpoint
    
    # Handle select type — pick first option
    if setting_type == "select":
        options = setting.get("options", [])
        if options:
            return options[0].get("value", "")
        return ""
    
    # Handle radio type — pick first option
    if setting_type == "radio":
        options = setting.get("options", [])
        if options:
            return options[0].get("value", "")
        return ""
    
    # Handle color with specific info from ID
    if setting_type == "color":
        setting_id = setting.get("id", "")
        if "background" in setting_id:
            return "#ffffff"
        elif "text" in setting_id or "heading" in setting_id:
            return "#000000"
        elif "button" in setting_id or "accent" in setting_id:
            return "#3b82f6"
        return "#000000"
    
    # Fallback to the type-based mock value
    return MOCK_VALUES.get(setting_type, f"Sample {setting_type}")


def generate_preview_context(schema_json: str) -> dict:
    """
    Parse a schema.json string and generate a full mock Shopify section context
    for live preview rendering with LiquidJS.
    
    Args:
        schema_json: JSON string of the Shopify section schema.
        
    Returns:
        Dict with structure: { "section": { "settings": {...}, "id": "preview", "blocks": [...] } }
    """
    try:
        schema = json.loads(schema_json)
    except (json.JSONDecodeError, TypeError):
        return {
            "section": {
                "settings": {},
                "id": "preview",
                "blocks": []
            }
        }
    
    # Build settings from schema
    settings = {}
    schema_settings = schema.get("settings", [])
    
    for setting in schema_settings:
        setting_id = setting.get("id")
        setting_type = setting.get("type", "")
        
        # Skip header and paragraph info types (they are display-only, no value)
        if setting_type in ("header", "paragraph"):
            continue
        
        if setting_id:
            settings[setting_id] = _get_mock_value(setting)
    
    # Build blocks from schema if present
    blocks = []
    schema_blocks = schema.get("blocks", [])
    
    for block_schema in schema_blocks:
        block_type = block_schema.get("type", "unknown")
        block_name = block_schema.get("name", block_type)
        block_settings = {}
        
        for setting in block_schema.get("settings", []):
            setting_id = setting.get("id")
            setting_type = setting.get("type", "")
            
            if setting_type in ("header", "paragraph"):
                continue
            
            if setting_id:
                block_settings[setting_id] = _get_mock_value(setting)
        
        blocks.append({
            "type": block_type,
            "id": f"preview-block-{len(blocks)}",
            "settings": block_settings
        })
    
    # If no blocks defined but schema has block types, add one of each
    if not blocks and schema_blocks:
        for idx, block_schema in enumerate(schema_blocks[:3]):  # Max 3 preview blocks
            block_type = block_schema.get("type", "unknown")
            block_settings = {}
            for setting in block_schema.get("settings", []):
                setting_id = setting.get("id")
                setting_type = setting.get("type", "")
                if setting_type in ("header", "paragraph"):
                    continue
                if setting_id:
                    block_settings[setting_id] = _get_mock_value(setting)
            blocks.append({
                "type": block_type,
                "id": f"preview-block-{idx}",
                "settings": block_settings
            })
    
    return {
        "section": {
            "settings": settings,
            "id": "preview",
            "blocks": blocks
        }
    }
