from services.mcp_validator import run_theme_check, format_offenses

def test_valid_theme_check():
    """Verify that a valid Liquid file produces no offenses."""
    valid_files = {
        "sections/valid-hero.liquid": "{% if true %}<h2>Hello World</h2>{% endif %}",
        "assets/valid-style.css": ".title { color: #333; }"
    }
    offenses = run_theme_check(valid_files)
    assert len(offenses) == 0

def test_invalid_theme_check():
    """Verify that an invalid Liquid file produces syntax offenses."""
    invalid_files = {
        "sections/bad-hero.liquid": "{% if true %}<h2>Hello World</h2>",
        "assets/valid-style.css": ".title { color: #333; }"
    }
    offenses = run_theme_check(invalid_files)
    
    # We should have exactly 1 file with offenses (bad-hero.liquid)
    assert len(offenses) == 1
    assert offenses[0]["file"] == "sections/bad-hero.liquid"
    assert len(offenses[0]["offenses"]) > 0
    
    # Check severity and type of offense
    first_offense = offenses[0]["offenses"][0]
    assert first_offense["severity"] in ("error", "warning")
    assert "LiquidHTMLSyntaxError" in first_offense["check"]

def test_format_offenses():
    """Verify that offenses format correctly into a human-readable string."""
    mock_offenses = [
        {
            "file": "sections/bad-hero.liquid",
            "offenses": [
                {
                    "check": "LiquidHTMLSyntaxError",
                    "severity": "error",
                    "start_row": 1,
                    "start_column": 10,
                    "message": "Liquid tag 'if' was never closed"
                }
            ]
        }
    ]
    report = format_offenses(mock_offenses)
    assert "bad-hero.liquid" in report
    assert "[ERROR]" in report
    assert "line 1" in report
    assert "never closed" in report
