import tempfile
import subprocess
import json
import os

def run_theme_check(files_dict: dict[str, str]) -> list[dict]:
    with tempfile.TemporaryDirectory() as tmpdir:
        for folder in ["layout", "templates", "sections", "snippets", "assets", "config", "locales"]:
            os.makedirs(os.path.join(tmpdir, folder), exist_ok=True)
            
        for relative_path, content in files_dict.items():
            full_path = os.path.join(tmpdir, relative_path.replace("\\", "/"))
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
                
        try:
            result = subprocess.run(
                ["shopify", "theme", "check", "--path", tmpdir, "--output", "json"],
                capture_output=True,
                text=True,
                check=False,
                shell=True
            )
            stdout = result.stdout.strip()
            print(f"STDOUT: {stdout}")
            print(f"STDERR: {result.stderr}")
            if not stdout:
                return []
            offenses = json.loads(stdout)
            return offenses
        except Exception as e:
            print(f"Error: {e}")
            return []

if __name__ == "__main__":
    # Deliberate syntax errors:
    # 1. Unclosed Liquid if tag
    # 2. Invalid CSS syntax
    test_files = {
        "sections/bad-hero.liquid": "{% if true %}\n<h2>Hello World</h2>\n",
        "assets/bad-style.css": "h2 { color: ;\n"
    }
    
    offenses = run_theme_check(test_files)
    print("\nPARSED OFFENSES:")
    print(json.dumps(offenses, indent=2))
