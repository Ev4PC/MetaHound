from pathlib import Path
from typing import Dict, Any

class BaseExtractor:
    def extract(self, path: Path) -> Dict[str, Any]:
        raise NotImplementedError
