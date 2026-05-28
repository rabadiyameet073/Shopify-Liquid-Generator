"""
Image Description Service — GPT-4o Vision API.
Sends screenshot(s) to GPT-4o and returns a structured Markdown description.

Input:
  - component_image: bytes — close-up component screenshot (required)
  - section_image: bytes — full-section screenshot for layout context (optional)

Output:
  - description_text: str — structured markdown (layout, colors, typography, spacing)
  - input_tokens: int
  - output_tokens: int

Function:
  - describe_image(component_image, section_image=None) → (str, int, int)

Notes:
  - Images are base64-encoded before sending to OpenAI API
  - Uses "high" detail mode for accurate UI analysis
  - Handles both single-image and two-image cases
"""

# TODO: Import AsyncOpenAI client and base64
# TODO: Initialize OpenAI client with OPENAI_API_KEY from config
# TODO: Define the IMAGE_ANALYSIS_PROMPT constant
# TODO: Implement async describe_image() function
