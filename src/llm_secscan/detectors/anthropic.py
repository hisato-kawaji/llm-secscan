from __future__ import annotations

from pathlib import Path

from ._scan import root_has_import


class AnthropicDetector:
    framework = "anthropic"

    def detect(self, source_root: Path) -> bool:
        return root_has_import(source_root, "anthropic")
