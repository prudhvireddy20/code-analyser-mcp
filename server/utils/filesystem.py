import os
from pathlib import Path

def validate_source_path(path: str) -> str:
    abs_path = Path(path).resolve()

    if not abs_path.exists():
        raise ValueError("Source path does not exist")

    if not abs_path.is_dir():
        raise ValueError("Source path must be a directory")

    return str(abs_path)
