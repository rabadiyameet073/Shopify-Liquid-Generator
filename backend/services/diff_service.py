"""
Diff Service — computes differences between original model output and user-edited files.
The diff is the training signal for the Vector DB feedback loop.

Functions:
  - compute_diff(original: dict, edited: dict) → (diff_text: str, improvement_notes: str)

Uses Python's difflib module for unified diff format.

Handles:
  - Modified files (line-by-line diff)
  - Added files (in edited but not in original)
  - Deleted files (in original but not in edited)
  - Pattern detection (height→min-height, hardcoded→CSS variables, etc.)
"""

# TODO: Import difflib
# TODO: Implement compute_diff() function
# TODO: Generate unified diff format for each changed file
# TODO: Generate plain-English improvement summary
# TODO: Detect common improvement patterns in CSS files
