from __future__ import annotations

import ast
from pathlib import Path

from ..core.surface import LLMCall, SurfaceMap, SystemPrompt, Tool
from ..detectors._scan import iter_python_files
from ._ast_utils import (
    call_func_name,
    collect_module_consts,
    kw,
    literal_str_r,
)


class GeminiAnalyzer:
    framework = "gemini"

    def analyze(self, source_root: Path) -> SurfaceMap:
        sm = SurfaceMap(framework=self.framework, source_root=str(source_root))
        for f in iter_python_files(source_root):
            try:
                tree = ast.parse(f.read_text(encoding="utf-8", errors="ignore"))
            except SyntaxError:
                continue
            rel = str(f.relative_to(source_root))
            consts = collect_module_consts(tree)
            self._walk(tree, rel, sm, consts)
        return sm

    def _walk(self, tree: ast.AST, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = call_func_name(node)
            if name == "GenerativeModel":
                model = (
                    literal_str_r(kw(node, "model_name"), consts)
                    or literal_str_r(kw(node, "model"), consts)
                    or (literal_str_r(node.args[0], consts) if node.args else None)
                )
                sm.llm_calls.append(LLMCall(file=rel, line=node.lineno, model=model, provider="gemini"))
                sysinst = literal_str_r(kw(node, "system_instruction"), consts)
                if sysinst:
                    sm.system_prompts.append(SystemPrompt(file=rel, line=node.lineno, text=sysinst))
            elif name == "generate_content" and kw(node, "model") is not None:
                model = literal_str_r(kw(node, "model"), consts)
                sm.llm_calls.append(LLMCall(file=rel, line=node.lineno, model=model, provider="gemini"))
            elif name in {"GenerateContentConfig", "GenerationConfig"}:
                sysinst = literal_str_r(kw(node, "system_instruction"), consts)
                if sysinst:
                    sm.system_prompts.append(SystemPrompt(file=rel, line=node.lineno, text=sysinst))
            elif name == "FunctionDeclaration":
                tname = literal_str_r(kw(node, "name"), consts)
                tdesc = literal_str_r(kw(node, "description"), consts)
                if tname:
                    sm.tools.append(Tool(file=rel, line=node.lineno, name=tname, description=tdesc))
