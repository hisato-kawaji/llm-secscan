from __future__ import annotations

import json
from pathlib import Path

from ..core.surface import Finding, SurfaceMap


def write_report(path: Path, surface: SurfaceMap | None, findings: list[Finding]) -> None:
    payload = {
        "surface": surface.to_dict() if surface else None,
        "findings": [f.to_dict() for f in findings],
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
