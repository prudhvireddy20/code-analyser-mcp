import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def create_sandbox(source: Path):
    temp_dir = Path(tempfile.mkdtemp(prefix="mcp-sandbox-"))
    shutil.copytree(source, temp_dir / source.name, dirs_exist_ok=True)

    try:
        yield temp_dir / source.name
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
