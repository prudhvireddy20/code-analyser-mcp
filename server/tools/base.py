from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Optional, List


class BaseTool(ABC):
    """
    All scanners must implement this interface.
    """

    name: str

    @abstractmethod
    def validate(self) -> None:
        """
        Validate tool availability (binary exists, version check, etc.)
        Raise exception if not usable.
        """
        pass

    @abstractmethod
    def supports_language(self, language: Optional[str] = None) -> bool:
        """
        Used later for language-aware routing.
        """
        pass

    @abstractmethod
    def run(
        self,
        source_path: Path,
        output_path: Path,
        options: Optional[Dict] = None
    ) -> Dict:
        """
        Executes the scan.

        Must return:
        {
            "output_file": Path,
            "findings_count": int
        }
        """
        pass
