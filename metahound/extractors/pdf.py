from typing import Dict, Any
from pypdf import PdfReader
from .base import BaseExtractor
from pathlib import Path

class PDFExtractor(BaseExtractor):
    def extract(self, path: Path) -> Dict[str, Any]:
        reader = PdfReader(str(path))
        info = reader.metadata or {}
        meta = {k.replace("/", "").strip(): str(v) for k, v in info.items()}
        meta["pages"] = len(reader.pages)
        return meta
