from pathlib import Path
from typing import List, Dict, Any
import csv

def _join(xs):
    if not xs:
        return ""
    if isinstance(xs, list):
        return "; ".join(map(str, xs))
    return str(xs)

def write_csv(results: List[Dict[str, Any]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "path", "type", "hash",
        "risk_level", "risk_score", "risk_profile",
        "emails", "usernames", "paths", "ipv4", "dates"
    ]
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in results:
            risk = r.get("risk", {})
            findings = risk.get("findings", {})
            row = {
                "path": r.get("path"),
                "type": r.get("type"),
                "hash": r.get("hash"),
                "risk_level": risk.get("level"),
                "risk_score": risk.get("score"),
                "risk_profile": risk.get("profile"),
                "emails": _join(findings.get("emails")),
                "usernames": _join(findings.get("usernames")),
                "paths": _join(findings.get("paths")),
                "ipv4": _join(findings.get("ipv4")),
                "dates": _join(findings.get("dates")),
            }
            w.writerow(row)
