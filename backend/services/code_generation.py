"""
Code Generation Service — Claude API.
Sends the full context bundle to Claude and parses the response into individual files.

Input context bundle:
  - image_description: str — structured markdown from GPT-4o Vision (Step 1)
  - user_prompt: str — user's customization instructions
  - vector_context: str — past corrections from vector DB (Step 2, optional)
  - section_image_description: str — full-section image description (optional)

Output files Claude generates:
  - sections/section-name.liquid  — main Shopify Liquid template
  - assets/section-name.css       — CSS styles
  - assets/section-name.js        — JavaScript (only if genuinely needed)
  - schema/section-name.json      — Shopify schema settings
  - meta/tags.json                — auto-generated tags
  - meta/description.md           — human-readable description

Functions:
  - generate_code(image_desc, user_prompt, vector_context, section_image_desc) → (dict, int, int)

Internal:
  - _load_system_prompt() — loads versioned prompt file from backend/prompts/
  - _parse_files_from_response(response_text) — extracts files from Claude's markdown response
"""

# TODO: Import AsyncAnthropic client
# TODO: Initialize Anthropic client with ANTHROPIC_API_KEY from config
# TODO: Implement _load_system_prompt() with file caching
# TODO: Implement _parse_files_from_response() to extract code blocks as files
# TODO: Implement async generate_code() function
