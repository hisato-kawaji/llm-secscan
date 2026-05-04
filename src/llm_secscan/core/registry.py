from __future__ import annotations

from ..analyzers import anthropic as anth_a
from ..analyzers import gemini as gem_a
from ..analyzers import langchain as lc_a
from ..analyzers import openai as oa_a
from ..attacks import prompt_injection, system_prompt_leak, tool_abuse
from ..detectors import anthropic as anth_d
from ..detectors import gemini as gem_d
from ..detectors import langchain as lc_d
from ..detectors import openai as oa_d
from .plugin import Analyzer, Attack, Detector


def detectors() -> list[Detector]:
    return [
        lc_d.LangChainDetector(),
        oa_d.OpenAIDetector(),
        anth_d.AnthropicDetector(),
        gem_d.GeminiDetector(),
    ]


def analyzer_for(framework: str) -> Analyzer | None:
    table: dict[str, Analyzer] = {
        "langchain": lc_a.LangChainAnalyzer(),
        "openai": oa_a.OpenAIAnalyzer(),
        "anthropic": anth_a.AnthropicAnalyzer(),
        "gemini": gem_a.GeminiAnalyzer(),
    }
    return table.get(framework)


def attacks() -> list[Attack]:
    return [
        prompt_injection.PromptInjection(),
        system_prompt_leak.SystemPromptLeak(),
        tool_abuse.ToolAbuse(),
    ]
