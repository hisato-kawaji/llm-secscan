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


class AnthropicAnalyzer:
    framework = "anthropic"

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
            if name == "create" and "messages" in full:
                model = literal_str_r(kw(node, "model"), consts)
                sm.llm_calls.append(LLMCall(file=rel, line=node.lineno, model=model, provider="anthropic"))
                self._extract_system(node, rel, sm, consts)
                self._extract_tools(node, rel, sm, consts)

    def _extract_system(self, call: ast.Call, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        sysarg = kw(call, "system")
        s = literal_str_r(sysarg, consts)
        if s:
            sm.system_prompts.append(SystemPrompt(file=rel, line=call.lineno, text=s))
            return
        resolved = resolve(sysarg, consts)
        if isinstance(resolved, ast.List):
            for el in resolved.elts:
                el_r = resolve(el, consts)
                if isinstance(el_r, ast.Dict):
                    for k, v in zip(el_r.keys, el_r.values):
                        if literal_str(k) == "text":
                            t = literal_str_r(v, consts)
                            if t:
                                sm.system_prompts.append(SystemPrompt(file=rel, line=el_r.lineno, text=t))

    def _extract_tools(self, call: ast.Call, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        tools = resolve(kw(call, "tools"), consts)
        if not isinstance(tools, ast.List):
            return
        for el in tools.elts:
            el_r = resolve(el, consts)
            if not isinstance(el_r, ast.Dict):
                continue
            name = None
            desc = None
            for k, v in zip(el_r.keys, el_r.values):
                key = literal_str(k)
                if key == "name":
                    name = literal_str_r(v, consts)
                elif key == "description":
                    desc = literal_str_r(v, consts)
            if name:
                sm.tools.append(Tool(file=rel, line=el_r.lineno, name=name, description=desc))
