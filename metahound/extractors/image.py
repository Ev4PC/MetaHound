from typing import Dict, Any
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS
from .base import BaseExtractor

class ImageExtractor(BaseExtractor):
    def extract(self, path: Path) -> Dict[str, Any]:
        meta: Dict[str, Any] = {}
        with Image.open(str(path)) as img:
            meta["format"] = img.format
            meta["mode"] = img.mode
            meta["size"] = f"{img.size[0]}x{img.size[1]}"
            exif = img.getexif()
            if exif:
                for tag_id, value in exif.items():
                    tag = TAGS.get(tag_id, tag_id)
                    meta[str(tag)] = str(value)
        return meta
