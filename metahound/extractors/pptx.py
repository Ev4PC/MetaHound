from typing import Dict, Any
from pathlib import Path
from pptx import Presentation
from .base import BaseExtractor

class PPTXExtractor(BaseExtractor):
    def extract(self, path: Path) -> Dict[str, Any]:
        prs = Presentation(str(path))
        cp = prs.core_properties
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
            "slides": len(prs.slides),
        }
        # (pptx no requiere close explícito)
        return {k: v for k, v in meta.items() if v not in (None, "None", "")}
