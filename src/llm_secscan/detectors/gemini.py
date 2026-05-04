from __future__ import annotations

from pathlib import Path

from ._scan import root_has_full_import


class GeminiDetector:
    framework = "gemini"

    def detect(self, source_root: Path) -> bool:
        return root_has_full_import(source_root, ("google.generativeai", "google.genai"))
