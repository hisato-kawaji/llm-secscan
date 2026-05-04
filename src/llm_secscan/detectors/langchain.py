from __future__ import annotations

from pathlib import Path

from ._scan import iter_python_files, imported_modules


class LangChainDetector:
    framework = "langchain"

    def detect(self, source_root: Path) -> bool:
        for f in iter_python_files(source_root):
            mods = imported_modules(f)
            if any(m in mods for m in ("langchain", "langchain_core", "langchain_openai", "langchain_anthropic", "langgraph")):
                return True
        return False
