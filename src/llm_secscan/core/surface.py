from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class CodeRef:
    file: str
    line: int


@dataclass
class LLMCall(CodeRef):
    model: str | None = None
    provider: str | None = None


@dataclass
class SystemPrompt(CodeRef):
    text: str


@dataclass
class Tool(CodeRef):
    name: str
    description: str | None = None


@dataclass
class InputSink(CodeRef):
    endpoint: str | None = None
    param: str | None = None


@dataclass
class SurfaceMap:
    framework: str
    source_root: str
    llm_calls: list[LLMCall] = field(default_factory=list)
    system_prompts: list[SystemPrompt] = field(default_factory=list)
    tools: list[Tool] = field(default_factory=list)
    input_sinks: list[InputSink] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Finding:
    attack: str
    severity: str
    detail: str
    payload: str
    response_excerpt: str
    location: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
