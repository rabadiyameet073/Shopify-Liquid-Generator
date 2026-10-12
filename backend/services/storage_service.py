"""
Storage Service — Local filesystem storage for all job files.
All files stored under: Storage/jobs/{job_id}/

Folder structure per job:
  Storage/jobs/{job_id}/
    ├── input/              — uploaded images (component_image, section_image)
    ├── model_output/       — AI-generated files (sections/, assets/, schema/, meta/)
    ├── user_output/        — user-edited files (after save-to-model)
    ├── model_zip.zip       — ZIP of AI-generated code (IMMUTABLE)
    └── user_zip.zip        — ZIP of user-edited code (overwritten on re-save)

Core functions:
  - save_file(job_id, relative_path, file_bytes)
  - read_file(job_id, relative_path) → bytes
  - delete_file(job_id, relative_path)
  - file_exists(job_id, relative_path) → bool

Helper functions:
  - save_component_image(job_id, filename, image_bytes)
  - save_section_image(job_id, filename, image_bytes)
  - save_model_zip(job_id, zip_bytes) — WRITE-ONCE
  - save_user_zip(job_id, zip_bytes) — always overwrites
  - read_model_zip(job_id) → bytes
  - read_user_zip(job_id) → bytes
  - save_model_output_files(job_id, files_dict)
  - read_model_output_files(job_id) → dict[str, str]
  - read_user_output_files(job_id) → dict[str, str]
  - read_job_files_for_editor(job_id) → dict[str, str] (user_output preferred)
  - save_user_output_files(job_id, files_dict)
  - create_job_dirs(job_id) — create all subdirectories for a new job
  - delete_job(job_id) — delete entire job folder
"""

import os
import shutil

# Root storage directory: project_root/storage
STORAGE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "storage"))
JOBS_DIR = os.path.join(STORAGE_ROOT, "jobs")


def _job_path(job_id: str, *parts: str) -> str:
    """Build an absolute path inside a job's folder."""
    return os.path.join(JOBS_DIR, job_id, *parts)


# ── Job Directory Management ─────────────────────────────────────────────

def create_job_dirs(job_id: str) -> str:
    """
    Create the full directory structure for a new job.
    Returns the job directory path.
    """
    job_dir = _job_path(job_id)
    os.makedirs(_job_path(job_id, "input"), exist_ok=True)
    os.makedirs(_job_path(job_id, "model_output"), exist_ok=True)
    os.makedirs(_job_path(job_id, "user_output"), exist_ok=True)
    return job_dir


def delete_job(job_id: str):
    """Delete the entire job folder and all its contents."""
    job_dir = _job_path(job_id)
    if os.path.exists(job_dir):
        shutil.rmtree(job_dir)
        print(f"[STORAGE] Deleted job folder: {job_id}")


# ── Core Functions ────────────────────────────────────────────────────────

def save_file(job_id: str, relative_path: str, file_bytes: bytes):
    """
    Save raw bytes to a file inside the job folder.

    Args:
        job_id: The job identifier
        relative_path: Path relative to the job folder (e.g. "input/screenshot.png")
        file_bytes: Raw bytes to write
    """
    full_path = _job_path(job_id, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "wb") as f:
        f.write(file_bytes)


def read_file(job_id: str, relative_path: str) -> bytes:
    """
    Read raw bytes from a file inside the job folder.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    full_path = _job_path(job_id, relative_path)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"File not found: {full_path}")
    with open(full_path, "rb") as f:
        return f.read()


def delete_file(job_id: str, relative_path: str):
    """Delete a single file inside the job folder."""
    full_path = _job_path(job_id, relative_path)
    if os.path.exists(full_path):
        os.remove(full_path)


def file_exists(job_id: str, relative_path: str) -> bool:
    """Check if a file exists inside the job folder."""
    return os.path.exists(_job_path(job_id, relative_path))


# ── Image Helpers ─────────────────────────────────────────────────────────

def save_component_image(job_id: str, filename: str, image_bytes: bytes):
    """Save the component screenshot to input/."""
    save_file(job_id, os.path.join("input", filename), image_bytes)


def save_section_image(job_id: str, filename: str, image_bytes: bytes):
    """Save the full-section screenshot to input/."""
    save_file(job_id, os.path.join("input", filename), image_bytes)


# ── ZIP Helpers ───────────────────────────────────────────────────────────

def save_model_zip(job_id: str, zip_bytes: bytes):
    """
    Save the AI-generated ZIP (WRITE-ONCE — raises if already exists).

    Raises:
        FileExistsError: If model_zip.zip already exists for this job.
    """
    if file_exists(job_id, "model_zip.zip"):
        raise FileExistsError(f"model_zip.zip already exists for job {job_id} — immutable.")
    save_file(job_id, "model_zip.zip", zip_bytes)


def save_user_zip(job_id: str, zip_bytes: bytes):
    """Save the user-edited ZIP (always overwrites)."""
    save_file(job_id, "user_zip.zip", zip_bytes)


def read_model_zip(job_id: str) -> bytes:
    """Read the AI-generated ZIP."""
    return read_file(job_id, "model_zip.zip")


def read_user_zip(job_id: str) -> bytes:
    """Read the user-edited ZIP."""
    return read_file(job_id, "user_zip.zip")


# ── Model Output File Helpers ─────────────────────────────────────────────

def save_model_output_files(job_id: str, files_dict: dict[str, str]):
    """
    Save individual generated files to model_output/.

    Args:
        files_dict: Mapping of relative path → file content string.
                    e.g. {"sections/hero.liquid": "...", "assets/hero.css": "..."}
    """
    for filepath, content in files_dict.items():
        full_path = _job_path(job_id, "model_output", filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)


def read_model_output_files(job_id: str) -> dict[str, str]:
    """
    Read all files from model_output/ into a dictionary.

    Returns:
        dict mapping relative path → file content string.
    """
    model_dir = _job_path(job_id, "model_output")
    files = {}

    if not os.path.exists(model_dir):
        return files

    for root, _dirs, filenames in os.walk(model_dir):
        for filename in filenames:
            full_path = os.path.join(root, filename)
            relative_path = os.path.relpath(full_path, model_dir).replace("\\", "/")
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    files[relative_path] = f.read()
            except (UnicodeDecodeError, IOError):
                continue

    return files


def read_user_output_files(job_id: str) -> dict[str, str]:
    """
    Read all files from user_output/ into a dictionary.

    Returns:
        dict mapping relative path → file content string.
    """
    user_dir = _job_path(job_id, "user_output")
    files = {}

    if not os.path.exists(user_dir):
        return files

    for root, _dirs, filenames in os.walk(user_dir):
        for filename in filenames:
            full_path = os.path.join(root, filename)
            relative_path = os.path.relpath(full_path, user_dir).replace("\\", "/")
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    files[relative_path] = f.read()
            except (UnicodeDecodeError, IOError):
                continue

    return files


def has_user_output(job_id: str) -> bool:
    """True if user_output/ has files or user_zip.zip exists."""
    if file_exists(job_id, "user_zip.zip"):
        return True
    user_dir = _job_path(job_id, "user_output")
    if not os.path.exists(user_dir):
        return False
    for _root, _dirs, filenames in os.walk(user_dir):
        if filenames:
            return True
    return False


def read_job_files_for_editor(job_id: str) -> dict[str, str]:
    """
    Load workspace files for the IDE: prefer user edits, then model output, then ZIPs.
    """
    files = read_user_output_files(job_id)
    if files:
        return files

    if file_exists(job_id, "user_zip.zip"):
        try:
            from services import zip_handler
            return zip_handler.extract_zip(read_user_zip(job_id))
        except Exception:
            pass

    files = read_model_output_files(job_id)
    if files:
        return files

    if file_exists(job_id, "model_zip.zip"):
        from services import zip_handler
        return zip_handler.extract_zip(read_model_zip(job_id))

    return {}


def save_user_output_files(job_id: str, files_dict: dict[str, str]):
    """
    Save user-edited files to user_output/.

    Args:
        files_dict: Mapping of relative path → file content string.
    """
    for filepath, content in files_dict.items():
        full_path = _job_path(job_id, "user_output", filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
