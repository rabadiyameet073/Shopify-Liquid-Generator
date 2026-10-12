"""
Unit tests for zip_handler service.

Test cases:
  - test_create_and_extract_roundtrip: create ZIP from dict → extract → verify contents match
  - test_empty_files: create ZIP with empty dict → verify empty ZIP
  - test_shopify_structure: verify files maintain sections/, assets/, schema/, meta/ paths
  - test_validate_structure_valid: valid structure returns no warnings
  - test_validate_structure_missing_liquid: missing .liquid file returns warning
  - test_validate_structure_unexpected_path: unexpected path returns warning
"""

from services.zip_handler import create_zip, extract_zip, validate_zip_structure


def test_create_and_extract_roundtrip():
    """Create a ZIP from a file dict, extract it, and verify contents match."""
    original = {
        "sections/hero.liquid": "<div>{{ section.settings.heading }}</div>",
        "assets/hero.css": ".hero { background: #000; }",
        "schema/hero.json": '{"name": "Hero"}',
        "meta/tags.json": '["hero", "dark"]',
    }
    zip_bytes = create_zip(original)
    extracted = extract_zip(zip_bytes)
    
    assert len(extracted) == len(original)
    for key, value in original.items():
        assert key in extracted, f"Missing file: {key}"
        assert extracted[key] == value, f"Content mismatch for {key}"


def test_empty_files():
    """Creating a ZIP with empty dict produces a valid but empty archive."""
    zip_bytes = create_zip({})
    extracted = extract_zip(zip_bytes)
    assert extracted == {}


def test_shopify_structure():
    """Verify files maintain the correct Shopify folder paths."""
    files = {
        "sections/hero.liquid": "content",
        "assets/hero.css": "body {}",
        "snippets/icon.liquid": "icon",
        "schema/hero.json": "{}",
        "meta/description.md": "desc",
    }
    zip_bytes = create_zip(files)
    extracted = extract_zip(zip_bytes)
    
    for key in files:
        assert key in extracted


def test_validate_structure_valid():
    """A valid Shopify structure should return no warnings."""
    files = {
        "sections/hero.liquid": "<div>Hero</div>",
        "assets/hero.css": ".hero {}",
    }
    warnings = validate_zip_structure(files)
    assert len(warnings) == 0


def test_validate_structure_missing_liquid():
    """Missing .liquid files should produce a warning."""
    files = {
        "assets/hero.css": ".hero {}",
    }
    warnings = validate_zip_structure(files)
    assert any("liquid" in w.lower() for w in warnings)


def test_validate_structure_unexpected_path():
    """Files in unexpected folders should produce a warning."""
    files = {
        "sections/hero.liquid": "content",
        "random_folder/test.txt": "unexpected",
    }
    warnings = validate_zip_structure(files)
    assert any("unexpected" in w.lower() or "random_folder" in w for w in warnings)
