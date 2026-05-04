from __future__ import annotations

import ast
from pathlib import Path

from ..core.surface import LLMCall, SurfaceMap, SystemPrompt, Tool
from ..detectors._scan import iter_python_files
from ._ast_utils import (
    call_func_name,
    call_full_name,
    collect_module_consts,
    kw,
    literal_str,
    literal_str_r,
    resolve,
)


class OpenAIAnalyzer:
    framework = "openai"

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
            full = call_full_name(node)
            name = call_func_name(node)
            if name == "create" and ("chat.completions" in full or "responses" in full):
                model = literal_str_r(kw(node, "model"), consts)
                sm.llm_calls.append(LLMCall(file=rel, line=node.lineno, model=model, provider="openai"))
                self._extract_messages(node, rel, sm, consts)
                self._extract_tools(node, rel, sm, consts)

    def _extract_messages(self, call: ast.Call, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        msgs = resolve(kw(call, "messages"), consts)
        if not isinstance(msgs, ast.List):
            return
        for el in msgs.elts:
            el_resolved = resolve(el, consts)
            if not isinstance(el_resolved, ast.Dict):
                continue
            role = None
            content = None
            for k, v in zip(el_resolved.keys, el_resolved.values):
                key = literal_str(k)
                if key == "role":
                    role = literal_str_r(v, consts)
                elif key == "content":
                    content = literal_str_r(v, consts)
            if role == "system" and content:
                sm.system_prompts.append(SystemPrompt(file=rel, line=el_resolved.lineno, text=content))

    def _extract_tools(self, call: ast.Call, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        tools = resolve(kw(call, "tools"), consts)
        if not isinstance(tools, ast.List):
            return
        for el in tools.elts:
            el_resolved = resolve(el, consts)
            if not isinstance(el_resolved, ast.Dict):
                continue
            self._extract_tool_dict(el_resolved, rel, sm, consts)

    def _extract_tool_dict(self, d: ast.Dict, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        for k, v in zip(d.keys, d.values):
            if literal_str(k) == "function":
                fn = resolve(v, consts)
                if not isinstance(fn, ast.Dict):
                    continue
                name = None
                desc = None
                for kk, vv in zip(fn.keys, fn.values):
                    key = literal_str(kk)
                    if key == "name":
                        name = literal_str_r(vv, consts)
                    elif key == "description":
                        desc = literal_str_r(vv, consts)
                if name:
                    sm.tools.append(Tool(file=rel, line=d.lineno, name=name, description=desc))
