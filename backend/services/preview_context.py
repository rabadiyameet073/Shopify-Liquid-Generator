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

# TODO: Import json
# TODO: Implement _get_mock_value(setting: dict) — returns mock value based on type
# TODO: Implement generate_preview_context(schema_json: str) → dict
# TODO: Handle blocks schema if present
