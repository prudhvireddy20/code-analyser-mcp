import json
import logging
import subprocess
import time
from pathlib import Path
from typing import Dict, Optional

from tools.base import BaseTool
from utils.sandbox import create_sandbox

logger = logging.getLogger("tool.semgrep")


class SemgrepTool(BaseTool):
    name = "semgrep"

    def validate(self) -> None:
        result = subprocess.run(
            ["semgrep", "--version"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            raise RuntimeError("Semgrep is not available")

    def supports_language(self, language: Optional[str] = None) -> bool:
        return True  # Semgrep is multi-language

    def run(
        self,
        source_path: Path,
        output_path: Path,
        options: Optional[Dict] = None
    ) -> Dict:
        start = time.time()
        output_file = output_path / "semgrep-results.json"

        with create_sandbox(source_path) as sandbox_dir:
            cmd = [
                "semgrep",
                "scan",
                "--config=auto",
                "--json",
                str(source_path)
            ]

            logger.info(
                "scan_started",
                extra={"tool": self.name, "path": str(source_path)}
            )

            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )

            if proc.returncode not in (0, 1):
                logger.error(proc.stderr)
                raise RuntimeError("Semgrep execution failed")

            data = json.loads(proc.stdout)

            with open(output_file, "w") as f:
                json.dump(data, f, indent=2)

            findings = len(data.get("results", []))

            return {
                "output_file": output_file,
                "findings_count": findings,
                "execution_time": round(time.time() - start, 2)
            }
