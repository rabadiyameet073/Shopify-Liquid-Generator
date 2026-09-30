import os
import shutil
import tempfile
import subprocess
import json
from typing import Dict, List, Any

def run_theme_check(files_dict: Dict[str, str]) -> List[Dict[str, Any]]:
    """
    Writes the files in files_dict to a temporary directory, ensures all standard
    Shopify folders exist (to prevent ENOENT scan crashes in Shopify CLI),
    runs `shopify theme check --output json`, and returns the list of check offenses.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create all standard directories
        for folder in ["layout", "templates", "sections", "snippets", "assets", "config", "locales"]:
            os.makedirs(os.path.join(tmpdir, folder), exist_ok=True)
            
        # Write files
        for relative_path, content in files_dict.items():
            # Avoid path traversal by normalizing and ensuring it's relative
            clean_rel = relative_path.replace("\\", "/").lstrip("/")
            full_path = os.path.join(tmpdir, clean_rel)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
                
        # Run shopify theme check
        try:
            result = subprocess.run(
                ["shopify", "theme", "check", "--path", tmpdir, "--output", "json"],
                capture_output=True,
                text=True,
                check=False,
                shell=True
            )
            stdout = result.stdout.strip()
            if not stdout:
                return []
            
            # Parse json offenses
            try:
                offenses = json.loads(stdout)
                return filter_and_format_offenses(offenses, tmpdir, set(files_dict.keys()))
            except json.JSONDecodeError:
                # If stdout is not valid JSON, there might be CLI error output
                print(f"[THEME_CHECK] JSON parsing failed. Output: {stdout}")
                return []
        except Exception as e:
            print(f"[THEME_CHECK] Exception running theme check: {e}")
            return []

def filter_and_format_offenses(offenses: List[Dict[str, Any]], temp_dir: str, generated_files: set) -> List[Dict[str, Any]]:
    """
    Normalizes paths, filters out any offenses in files not generated, and retains
    only offenses with error/warning severity.
    """
    filtered = []
    temp_dir_norm = temp_dir.replace("\\", "/").lower()
    gen_files_norm = {f.replace("\\", "/").lower() for f in generated_files}
    
    # Map normalized names to their original keys to preserve case
    case_map = {f.replace("\\", "/").lower(): f for f in generated_files}
    
    for item in offenses:
        abs_path = item.get("path", "")
        # Normalize and remove the temp path prefix
        abs_path_norm = abs_path.replace("\\", "/").lower()
        
        # Extract relative path
        if temp_dir_norm in abs_path_norm:
            parts = abs_path_norm.split(temp_dir_norm)
            rel_path = parts[-1].lstrip("/")
        else:
            rel_path = abs_path.replace("\\", "/").lstrip("/")
            
        if rel_path in gen_files_norm:
            orig_file_key = case_map[rel_path]
            item_offenses = item.get("offenses", [])
            valid_offenses = []
            
            for off in item_offenses:
                # Retain only error and warning offenses
                if off.get("severity") in ("error", "warning"):
                    valid_offenses.append({
                        "check": off.get("check"),
                        "severity": off.get("severity"),
                        "start_row": off.get("start_row"),
                        "start_column": off.get("start_column"),
                        "end_row": off.get("end_row"),
                        "end_column": off.get("end_column"),
                        "message": off.get("message")
                    })
                    
            if valid_offenses:
                filtered.append({
                    "file": orig_file_key,
                    "offenses": valid_offenses
                })
                
    return filtered

def format_offenses(filtered_offenses: List[Dict[str, Any]]) -> str:
    """
    Formats the list of offenses into a clean, human-readable markdown format
    that can be appended to prompt corrections.
    """
    if not filtered_offenses:
        return "No errors found."
        
    lines = []
    for item in filtered_offenses:
        lines.append(f"### File: {item['file']}")
        for off in item["offenses"]:
            line_no = off.get("start_row", "?")
            col_no = off.get("start_column", "?")
            lines.append(
                f"- **[{off.get('severity').upper()}]** Check `{off.get('check')}` "
                f"at line {line_no}, column {col_no}: {off.get('message')}"
            )
        lines.append("") # spacer
    return "\n".join(lines).strip()
