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

import difflib
import re
from typing import Tuple



def compute_diff(original: dict[str, str], edited: dict[str, str]) -> Tuple[str, str]:
    """
    Compute the differences between original model output and user-edited files.
    
    Args:
        original: Dictionary of filepath → content (model output)
        edited: Dictionary of filepath → content (user-edited)
        
    Returns:
        Tuple of (diff_text, improvement_notes):
          - diff_text: Unified diff format string
          - improvement_notes: Plain-English improvement summary
    """
    diff_parts = []
    changes_summary = []
    
    all_files = set(list(original.keys()) + list(edited.keys()))
    
    modified_count = 0
    added_count = 0
    deleted_count = 0
    css_patterns_found = []
    
    for filepath in sorted(all_files):
        orig_content = original.get(filepath)
        edit_content = edited.get(filepath)
        
        if orig_content is None and edit_content is not None:
            # New file added by user
            added_count += 1
            diff_parts.append(f"--- /dev/null")
            diff_parts.append(f"+++ b/{filepath}")
            for line in edit_content.splitlines():
                diff_parts.append(f"+{line}")
            diff_parts.append("")
            
        elif orig_content is not None and edit_content is None:
            # File deleted by user
            deleted_count += 1
            diff_parts.append(f"--- a/{filepath}")
            diff_parts.append(f"+++ /dev/null")
            for line in orig_content.splitlines():
                diff_parts.append(f"-{line}")
            diff_parts.append("")
            
        elif orig_content != edit_content:
            # File modified
            modified_count += 1
            orig_lines = orig_content.splitlines(keepends=True)
            edit_lines = edit_content.splitlines(keepends=True)
            
            diff = difflib.unified_diff(
                orig_lines,
                edit_lines,
                fromfile=f"a/{filepath}",
                tofile=f"b/{filepath}",
                lineterm=""
            )
            diff_text = "\n".join(diff)
            if diff_text:
                diff_parts.append(diff_text)
                diff_parts.append("")
            
            # Detect CSS patterns in .css files
            if filepath.endswith(".css"):
                css_patterns_found.extend(
                    _detect_css_patterns(orig_content, edit_content)
                )
    
    # Build improvement notes
    if modified_count == 0 and added_count == 0 and deleted_count == 0:
        return "", "No changes detected."
    
    notes_parts = []
    if modified_count > 0:
        notes_parts.append(f"{modified_count} file(s) modified")
    if added_count > 0:
        notes_parts.append(f"{added_count} new file(s) added")
    if deleted_count > 0:
        notes_parts.append(f"{deleted_count} file(s) deleted")
    
    improvement_notes = "; ".join(notes_parts) + "."
    
    if css_patterns_found:
        unique_patterns = list(set(css_patterns_found))
        improvement_notes += f" CSS improvements: {', '.join(unique_patterns)}."
    
    full_diff = "\n".join(diff_parts)
    
    return full_diff, improvement_notes


def _detect_css_patterns(original_css: str, edited_css: str) -> list[str]:
    """
    Detect common CSS improvement patterns between original and edited CSS.
    
    Returns a list of pattern description strings.
    """
    detected = []
    
    # height → min-height: standalone "height:" in original replaced by "min-height:" in edited
    orig_height = len(re.findall(r'(?<![a-zA-Z-])height\s*:', original_css))
    edit_height = len(re.findall(r'(?<![a-zA-Z-])height\s*:', edited_css))
    edit_min_height = len(re.findall(r'min-height\s*:', edited_css))
    orig_min_height = len(re.findall(r'min-height\s*:', original_css))
    if orig_height > edit_height and edit_min_height > orig_min_height:
        detected.append("height → min-height")
    
    # hardcoded color → CSS variable
    orig_hardcoded = len(re.findall(r'#[0-9a-fA-F]{3,8}', original_css))
    edit_hardcoded = len(re.findall(r'#[0-9a-fA-F]{3,8}', edited_css))
    edit_vars = len(re.findall(r'var\(--', edited_css))
    orig_vars = len(re.findall(r'var\(--', original_css))
    if orig_hardcoded > edit_hardcoded and edit_vars > orig_vars:
        detected.append("hardcoded color → CSS variable")
    
    # px → relative units
    orig_px = len(re.findall(r'\dpx\b', original_css))
    edit_px = len(re.findall(r'\dpx\b', edited_css))
    edit_relative = len(re.findall(r'\d(rem|em|%|vw|vh)\b', edited_css))
    orig_relative = len(re.findall(r'\d(rem|em|%|vw|vh)\b', original_css))
    if orig_px > edit_px and edit_relative > orig_relative:
        detected.append("px units → relative units")
    
    # !important removed
    orig_important = len(re.findall(r'!important', original_css))
    edit_important = len(re.findall(r'!important', edited_css))
    if orig_important > edit_important:
        detected.append("removed !important")
    
    return detected
