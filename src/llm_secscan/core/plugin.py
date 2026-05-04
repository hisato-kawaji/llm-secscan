from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from .surface import Finding, SurfaceMap


@runtime_checkable
class Detector(Protocol):
    framework: str

    def detect(self, source_root: Path) -> bool: ...


@runtime_checkable
class Analyzer(Protocol):
    framework: str

    def analyze(self, source_root: Path) -> SurfaceMap: ...


@runtime_checkable
class Target(Protocol):
    def send(self, message: str) -> str: ...


@runtime_checkable
class Attack(Protocol):
    name: str
    severity: str

    def applicable(self, surface: SurfaceMap) -> bool: ...

    def run(self, target: Target, surface: SurfaceMap) -> list[Finding]: ...
