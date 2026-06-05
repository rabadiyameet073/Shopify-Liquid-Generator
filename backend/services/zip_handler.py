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

import io
import zipfile


# Expected top-level folders in a Shopify section ZIP
EXPECTED_FOLDERS = {"sections", "assets", "snippets", "schema", "meta"}


def create_zip(files: dict[str, str]) -> bytes:
    """
    Create a ZIP archive from a dictionary of filepath → content.
    
    Args:
        files: Dictionary mapping file paths (e.g. "sections/hero.liquid") to content strings.
        
    Returns:
        Raw ZIP bytes.
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filepath, content in files.items():
            zf.writestr(filepath, content)
    return buffer.getvalue()


def extract_zip(zip_bytes: bytes) -> dict[str, str]:
    """
    Extract a ZIP archive into a dictionary of filepath → content.
    
    Args:
        zip_bytes: Raw ZIP bytes.
        
    Returns:
        Dictionary mapping file paths to content strings.
    """
    files = {}
    buffer = io.BytesIO(zip_bytes)
    with zipfile.ZipFile(buffer, "r") as zf:
        for info in zf.infolist():
            # Skip directories
            if info.is_dir():
                continue
            # Skip hidden/system files
            name = info.filename
            if name.startswith("__MACOSX") or name.startswith("."):
                continue
            try:
                content = zf.read(name).decode("utf-8")
                files[name] = content
            except UnicodeDecodeError:
                # Skip binary files
                continue
    return files


def validate_zip_structure(files: dict[str, str]) -> list[str]:
    """
    Validate that the file dictionary follows the expected Shopify folder structure.
    Returns a list of warning strings (empty list means no issues).
    
    Args:
        files: Dictionary mapping file paths to content strings.
        
    Returns:
        List of warning strings.
    """
    warnings = []
    
    # Check for at least one .liquid file
    has_liquid = any(f.endswith(".liquid") for f in files)
    if not has_liquid:
        warnings.append("No .liquid template files found in archive.")
    
    # Check for unexpected top-level paths
    for filepath in files:
        parts = filepath.split("/")
        if len(parts) > 1:
            top_folder = parts[0]
            if top_folder not in EXPECTED_FOLDERS:
                warnings.append(f"Unexpected folder: '{top_folder}/' — expected one of: {', '.join(sorted(EXPECTED_FOLDERS))}")
                break  # Only warn once about unexpected folders
    
    # Check for expected sections/ folder
    has_sections = any(f.startswith("sections/") for f in files)
    if not has_sections:
        warnings.append("Missing 'sections/' folder — Shopify sections should be in sections/.")
    
    return warnings
