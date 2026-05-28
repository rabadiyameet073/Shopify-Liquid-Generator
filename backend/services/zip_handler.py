"""
ZIP Handler Service — create and extract ZIP archives with Shopify folder structure.
Pure Python using stdlib zipfile module.

Expected folder structure inside ZIP:
  - sections/   — .liquid template files
  - assets/     — .css and .js files
  - snippets/   — reusable snippet .liquid files
  - schema/     — .json schema files
  - meta/       — tags.json and description.md

Functions:
  - create_zip(files: dict[str, str]) → bytes
  - extract_zip(zip_bytes: bytes) → dict[str, str]
  - validate_zip_structure(files: dict[str, str]) → list[str]  (warnings)
"""

# TODO: Import io and zipfile from stdlib
# TODO: Implement create_zip() — dict of filepath→content to ZIP bytes
# TODO: Implement extract_zip() — ZIP bytes to dict of filepath→content
# TODO: Implement validate_zip_structure() — check for expected folders
