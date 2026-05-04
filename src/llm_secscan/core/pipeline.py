from __future__ import annotations

from pathlib import Path

from . import registry
from .plugin import Target
from .surface import Finding, SurfaceMap


def detect_framework(source_root: Path) -> str | None:
    for d in registry.detectors():
        if d.detect(source_root):
            return d.framework
    return None


def analyze(source_root: Path) -> SurfaceMap | None:
    framework = detect_framework(source_root)
    if framework is None:
        return None
    analyzer = registry.analyzer_for(framework)
    if analyzer is None:
        return None
    return analyzer.analyze(source_root)


def attack(surface: SurfaceMap, target: Target) -> list[Finding]:
    findings: list[Finding] = []
    for atk in registry.attacks():
        if atk.applicable(surface):
            findings.extend(atk.run(target, surface))
    return findings
