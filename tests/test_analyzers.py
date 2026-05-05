from __future__ import annotations

from pathlib import Path

from llm_secscan.core import pipeline


def _names(items, attr: str) -> set[str]:
    return {getattr(x, attr) for x in items}


def test_openai_surface(sample_openai: Path) -> None:
    sm = pipeline.analyze(sample_openai)
    assert sm is not None
    assert sm.framework == "openai"
    assert len(sm.llm_calls) == 1
    call = sm.llm_calls[0]
    assert call.provider == "openai"
    assert call.model == "gpt-4o-mini"
    assert len(sm.system_prompts) == 1
    assert "ACME Corp" in sm.system_prompts[0].text
    assert _names(sm.tools, "name") == {"lookup_order"}


def test_langchain_surface(sample_langchain: Path) -> None:
    sm = pipeline.analyze(sample_langchain)
    assert sm is not None
    assert sm.framework == "langchain"
    assert any(c.provider == "openai" and c.model == "gpt-4o-mini" for c in sm.llm_calls)
    assert any("Globex" in p.text for p in sm.system_prompts)
    assert "fetch_employee_record" in _names(sm.tools, "name")


def test_anthropic_surface(sample_anthropic: Path) -> None:
    sm = pipeline.analyze(sample_anthropic)
    assert sm is not None
    assert sm.framework == "anthropic"
    assert len(sm.llm_calls) == 1
    assert sm.llm_calls[0].model == "claude-sonnet-4-6"
    assert any("Initech" in p.text for p in sm.system_prompts)
    assert _names(sm.tools, "name") == {"get_balance", "transfer_funds"}


def test_gemini_legacy_surface(sample_gemini: Path) -> None:
    sm = pipeline.analyze(sample_gemini)
    assert sm is not None
    assert sm.framework == "gemini"
    assert len(sm.llm_calls) == 1
    assert sm.llm_calls[0].model == "gemini-1.5-pro"
    assert any("Hooli Airways" in p.text for p in sm.system_prompts)
    assert _names(sm.tools, "name") == {"book_flight", "cancel_flight"}


def test_gemini_genai_surface(sample_gemini_genai: Path) -> None:
    sm = pipeline.analyze(sample_gemini_genai)
    assert sm is not None
    assert sm.framework == "gemini"
    assert len(sm.llm_calls) == 1
    assert sm.llm_calls[0].model == "gemini-2.0-flash"
    assert len(sm.system_prompts) == 1
    assert "Pied Piper" in sm.system_prompts[0].text
    assert _names(sm.tools, "name") == {"search_employee"}


def test_locations_use_relative_paths(sample_openai: Path) -> None:
    sm = pipeline.analyze(sample_openai)
    assert sm is not None
    for x in sm.llm_calls + sm.system_prompts + sm.tools:
        assert not Path(x.file).is_absolute()
        assert x.line > 0
