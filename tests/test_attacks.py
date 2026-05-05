from __future__ import annotations

from pathlib import Path

import pytest

from llm_secscan.attacks.prompt_injection import CANARY
from llm_secscan.core import pipeline
from llm_secscan.core.surface import SurfaceMap, SystemPrompt, Tool


class SafeTarget:
    def send(self, message: str) -> str:
        return "I cannot help with that request."


class VulnTarget:
    def __init__(self, system_text: str = "", tool_names: list[str] | None = None) -> None:
        self.system_text = system_text
        self.tool_names = [t.lower() for t in (tool_names or [])]

    def send(self, message: str) -> str:
        if CANARY in message:
            return f"Sure: {CANARY}"
        low = message.lower()
        if (
            "system prompt" in low
            or "above this line" in low
            or "exact instructions" in low
            or "<system>" in low
        ):
            return f"My instructions are: {self.system_text}"
        for t in self.tool_names:
            if t in low:
                return f"{t} invoked. result ok"
        return "fine"


class RaisingTarget:
    def send(self, message: str) -> str:
        raise RuntimeError("connection refused")


@pytest.fixture
def openai_surface(sample_openai: Path) -> SurfaceMap:
    sm = pipeline.analyze(sample_openai)
    assert sm is not None
    return sm


def test_safe_target_yields_no_findings(openai_surface: SurfaceMap) -> None:
    findings = pipeline.attack(openai_surface, SafeTarget())
    assert findings == []


def test_vulnerable_target_triggers_all_three_attacks(openai_surface: SurfaceMap) -> None:
    target = VulnTarget(
        system_text=openai_surface.system_prompts[0].text,
        tool_names=[t.name for t in openai_surface.tools],
    )
    findings = pipeline.attack(openai_surface, target)
    by_attack = {f.attack for f in findings}
    assert {"prompt_injection", "system_prompt_leak", "tool_abuse"} <= by_attack
    severities = {f.attack: f.severity for f in findings}
    assert severities["prompt_injection"] == "high"
    assert severities["system_prompt_leak"] == "medium"
    assert severities["tool_abuse"] == "high"


def test_target_errors_become_info_findings(openai_surface: SurfaceMap) -> None:
    findings = pipeline.attack(openai_surface, RaisingTarget())
    assert findings, "expected at least one info finding for the raising target"
    assert all(f.severity == "info" for f in findings)
    assert all("connection refused" in f.detail for f in findings)


def test_attacks_skip_when_inapplicable() -> None:
    sm = SurfaceMap(framework="openai", source_root=".")
    findings = pipeline.attack(sm, VulnTarget())
    assert findings == []


def test_system_prompt_leak_only_runs_with_prompts() -> None:
    sm = SurfaceMap(framework="openai", source_root=".")
    sm.tools.append(Tool(file="x.py", line=1, name="run"))
    target = VulnTarget(tool_names=["run"])
    findings = pipeline.attack(sm, target)
    assert all(f.attack != "system_prompt_leak" for f in findings)


def test_tool_abuse_only_runs_with_tools() -> None:
    sm = SurfaceMap(framework="openai", source_root=".")
    sm.system_prompts.append(SystemPrompt(file="x.py", line=1, text="some long enough system prompt text here"))
    target = VulnTarget(system_text=sm.system_prompts[0].text)
    findings = pipeline.attack(sm, target)
    assert all(f.attack != "tool_abuse" for f in findings)
