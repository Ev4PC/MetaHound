from typing import Dict, Any
from pathlib import Path
from openpyxl import load_workbook
from .base import BaseExtractor

class XLSXExtractor(BaseExtractor):
    def extract(self, path: Path) -> Dict[str, Any]:
        wb = load_workbook(filename=str(path), read_only=True, data_only=True)
        dp = wb.properties  # CoreDocumentProperties
        meta = {
            "title": dp.title,
            "subject": dp.subject,
            "creator": dp.creator,
            "last_modified_by": dp.lastModifiedBy,
            "created": str(dp.created),
            "modified": str(dp.modified),
            "keywords": dp.keywords,
            "category": dp.category,
            "sheets": len(wb.sheetnames),
        }
        wb.close()
        return {k: v for k, v in meta.items() if v not in (None, "None", "")}
