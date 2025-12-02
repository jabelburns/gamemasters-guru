import re
from pathlib import Path

def safe_basename(path: str) -> str:
    """
    Extract a safe basename from a file path for use in filenames.
    Removes special characters and limits length to 64 chars.
    """
    name = Path(path).stem
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", name)[:64]
