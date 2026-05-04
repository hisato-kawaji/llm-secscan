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

CHAT_MODEL_CTORS = {"ChatOpenAI", "ChatAnthropic", "ChatBedrock", "ChatGoogleGenerativeAI", "ChatOllama"}


class LangChainAnalyzer:
    framework = "langchain"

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
            if isinstance(node, ast.FunctionDef):
                if any(self._is_tool_decorator(d) for d in node.decorator_list):
                    sm.tools.append(Tool(file=rel, line=node.lineno, name=node.name, description=ast.get_docstring(node)))
                continue
            if not isinstance(node, ast.Call):
                continue
            name = call_func_name(node)
            full = call_full_name(node)
            if name in CHAT_MODEL_CTORS:
                model = literal_str_r(kw(node, "model"), consts) or literal_str_r(kw(node, "model_name"), consts)
                provider = self._provider_from_ctor(name)
                sm.llm_calls.append(LLMCall(file=rel, line=node.lineno, model=model, provider=provider))
            elif name == "from_messages" and "ChatPromptTemplate" in full:
                self._extract_prompt_messages(node, rel, sm, consts)
            elif name == "SystemMessage":
                content = literal_str_r(kw(node, "content"), consts)
                if content is None and node.args:
                    content = literal_str_r(node.args[0], consts)
                if content:
                    sm.system_prompts.append(SystemPrompt(file=rel, line=node.lineno, text=content))
            elif name in {"Tool", "StructuredTool"}:
                tname = literal_str_r(kw(node, "name"), consts)
                tdesc = literal_str_r(kw(node, "description"), consts)
                if tname:
                    sm.tools.append(Tool(file=rel, line=node.lineno, name=tname, description=tdesc))

    def _extract_prompt_messages(self, call: ast.Call, rel: str, sm: SurfaceMap, consts: dict[str, ast.expr]) -> None:
        if not call.args:
            return
        first = resolve(call.args[0], consts)
        if not isinstance(first, ast.List):
            return
        for el in first.elts:
            el_r = resolve(el, consts)
            if isinstance(el_r, ast.Tuple) and len(el_r.elts) == 2:
                role = literal_str_r(el_r.elts[0], consts)
                content = literal_str_r(el_r.elts[1], consts)
                if role == "system" and content:
                    sm.system_prompts.append(SystemPrompt(file=rel, line=el_r.lineno, text=content))

    def _is_tool_decorator(self, dec: ast.expr) -> bool:
        if isinstance(dec, ast.Name) and dec.id == "tool":
            return True
        if isinstance(dec, ast.Attribute) and dec.attr == "tool":
            return True
        if isinstance(dec, ast.Call):
            return self._is_tool_decorator(dec.func)
        return False

    def _provider_from_ctor(self, ctor: str) -> str:
        return {
            "ChatOpenAI": "openai",
            "ChatAnthropic": "anthropic",
            "ChatBedrock": "bedrock",
            "ChatGoogleGenerativeAI": "google",
            "ChatOllama": "ollama",
        }.get(ctor, "unknown")
