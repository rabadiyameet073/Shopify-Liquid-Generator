"""
Unit tests for diff_service.

Test cases:
  - test_no_changes: identical files → "No changes detected"
  - test_modified_file: changed CSS values → diff + summary
  - test_added_file: new file in edited → "Added new file" in summary
  - test_deleted_file: file removed in edited → "Deleted file" in summary
  - test_multiple_files: changes across multiple files → combined diff
  - test_css_pattern_detection: height→min-height detected in summary
"""

from services.diff_service import compute_diff


def test_no_changes():
    """Identical files should return empty diff and 'No changes' message."""
    files = {"sections/hero.liquid": "<div>Hello</div>"}
    diff_text, notes = compute_diff(files, files)
    assert diff_text == ""
    assert "No changes" in notes


def test_modified_file():
    """Modified CSS values should produce a diff and a summary."""
    original = {"assets/hero.css": ".hero { color: red; }"}
    edited = {"assets/hero.css": ".hero { color: blue; }"}
    
    diff_text, notes = compute_diff(original, edited)
    assert diff_text != ""
    assert "1 file(s) modified" in notes
    assert "red" in diff_text
    assert "blue" in diff_text


def test_added_file():
    """A new file in edited should be detected."""
    original = {"sections/hero.liquid": "<div>Hero</div>"}
    edited = {
        "sections/hero.liquid": "<div>Hero</div>",
        "assets/new.css": ".new { display: flex; }",
    }
    
    diff_text, notes = compute_diff(original, edited)
    assert "1 new file(s) added" in notes
    assert "new.css" in diff_text


def test_deleted_file():
    """A file removed in edited should be detected."""
    original = {
        "sections/hero.liquid": "<div>Hero</div>",
        "assets/old.css": ".old { display: none; }",
    }
    edited = {"sections/hero.liquid": "<div>Hero</div>"}
    
    diff_text, notes = compute_diff(original, edited)
    assert "1 file(s) deleted" in notes
    assert "old.css" in diff_text


def test_multiple_files():
    """Changes across multiple files should produce a combined diff."""
    original = {
        "sections/hero.liquid": "<div>Old</div>",
        "assets/hero.css": ".hero { height: 100px; }",
    }
    edited = {
        "sections/hero.liquid": "<div>New</div>",
        "assets/hero.css": ".hero { min-height: 100px; }",
    }
    
    diff_text, notes = compute_diff(original, edited)
    assert "2 file(s) modified" in notes
    assert "hero.liquid" in diff_text
    assert "hero.css" in diff_text


def test_css_pattern_detection():
    """CSS pattern height→min-height should be detected in the summary."""
    original = {"assets/hero.css": ".hero { height: 500px; }"}
    edited = {"assets/hero.css": ".hero { min-height: 500px; }"}
    
    diff_text, notes = compute_diff(original, edited)
    assert "height → min-height" in notes
