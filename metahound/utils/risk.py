import re
from typing import Dict, Any, List, Tuple

# ============
# Config
# ============

# Definición base de pesos
BASE_WEIGHTS: Dict[str, int] = {
    "email": 40,
    "username": 25,
    "path": 25,
    "ipv4": 25,
    "date": 10,
}

# Perfiles predefinidos
PROFILES = {
    # más permisivo (sube umbrales, baja impacto)
    "relaxed": {
        "weights": {**BASE_WEIGHTS, "email": 35, "username": 20, "path": 20, "ipv4": 20, "date": 8},
        "thresholds": {"HIGH": 100, "MEDIUM": 50},
    },
    # por defecto
    "normal": {
        "weights": BASE_WEIGHTS,
        "thresholds": {"HIGH": 80, "MEDIUM": 35},
    },
    # más estricto (baja umbrales, sube impacto)
    "strict": {
        "weights": {**BASE_WEIGHTS, "email": 45, "username": 30, "path": 30, "ipv4": 30, "date": 12},
        "thresholds": {"HIGH": 60, "MEDIUM": 25},
    },
}

# Regex y claves sensibles
EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[A-Za-z]{2,}\b")
WIN_PATH_RE = re.compile(r"[A-Za-z]:\\(?:[^\\/:*?\"<>|\r\n]+\\)*[^\\/:*?\"<>|\r\n]*")
UNIX_PATH_RE = re.compile(r"(?:/[^/\s]+)+")
IPV4_RE = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")

USERNAME_KEYS = {"Author", "Creator", "LastModifiedBy", "last_modified_by", "creator"}
DATE_KEYS = {"CreationDate", "ModDate", "created", "modified"}


def _unique(seq: List[str]) -> List[str]:
    out, seen = [], set()
    for s in seq:
        if s not in seen:
            out.append(s)
            seen.add(s)
    return out


def _level_from_score(score: int, thresholds: Dict[str, int]) -> str:
    if score >= thresholds["HIGH"]:
        return "high"
    if score >= thresholds["MEDIUM"]:
        return "medium"
    return "low"


def analyze_metadata(meta: Dict[str, Any], profile: str = "normal") -> Dict[str, Any]:
    """Analiza metadatos con el perfil dado ('relaxed'|'normal'|'strict')."""
    if profile not in PROFILES:
        profile = "normal"

    weights = PROFILES[profile]["weights"]
    thresholds = PROFILES[profile]["thresholds"]

    findings: Dict[str, List[str]] = {
        "emails": [],
        "usernames": [],
        "paths": [],
        "ipv4": [],
        "dates": [],
        "keys": [],
    }

    for k, v in (meta or {}).items():
        if v is None:
            continue
        text = str(v)

        findings["emails"].extend(EMAIL_RE.findall(text))

        for m in WIN_PATH_RE.findall(text):
            findings["paths"].append(m)
        for m in UNIX_PATH_RE.findall(text):
            if len(m) > 5:
                findings["paths"].append(m)

        findings["ipv4"].extend(IPV4_RE.findall(text))

        if k in USERNAME_KEYS and text and text.lower() not in {"none", "null"}:
            findings["usernames"].append(text)

        if k in DATE_KEYS and text:
            findings["dates"].append(text)

        if k in USERNAME_KEYS or k in DATE_KEYS:
            findings["keys"].append(k)

    for key in findings:
        findings[key] = _unique(findings[key])

    score = (
        weights["email"] * len(findings["emails"])
        + weights["username"] * len(findings["usernames"])
        + weights["path"] * len(findings["paths"])
        + weights["ipv4"] * len(findings["ipv4"])
        + weights["date"] * len(findings["dates"])
    )

    level = _level_from_score(score, thresholds)

    return {
        "score": score,
        "level": level,
        "findings": findings,
        "profile": profile,
        "thresholds": thresholds,
        "weights": weights,
    }
