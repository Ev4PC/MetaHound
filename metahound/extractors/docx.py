from typing import Dict, Any
from pathlib import Path
from docx import Document
from .base import BaseExtractor

class DOCXExtractor(BaseExtractor):
    def extract(self, path: Path) -> Dict[str, Any]:
        doc = Document(str(path))
        cp = doc.core_properties
        meta = {
            "title": cp.title,
            "subject": cp.subject,
            "creator": cp.author,
            "last_modified_by": cp.last_modified_by,
            "revision": cp.revision,
            "created": str(cp.created),
            "modified": str(cp.modified),
            "keywords": cp.keywords,
            "category": cp.category,
            "comments": cp.comments,
        }
        return {k: v for k, v in meta.items() if v not in (None, "None", "")}
