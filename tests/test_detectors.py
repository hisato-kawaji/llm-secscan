from __future__ import annotations

from pathlib import Path

import pytest

from llm_secscan.core import pipeline, registry


CASES = [
    ("sample_openai_app", "openai"),
    ("sample_langchain_app", "langchain"),
    ("sample_anthropic_app", "anthropic"),
    ("sample_gemini_app", "gemini"),
    ("sample_gemini_genai_app", "gemini"),
]


@pytest.mark.parametrize("fixture_dir,expected", CASES)
def test_pipeline_picks_expected_framework(fixtures_root: Path, fixture_dir: str, expected: str) -> None:
    assert pipeline.detect_framework(fixtures_root / fixture_dir) == expected


@pytest.mark.parametrize("fixture_dir,expected", CASES)
def test_only_expected_detector_matches(fixtures_root: Path, fixture_dir: str, expected: str) -> None:
    root = fixtures_root / fixture_dir
    matched = [d.framework for d in registry.detectors() if d.detect(root)]
    if expected == "langchain":
        assert "langchain" in matched
    else:
        assert matched == [expected], f"expected only {expected}, got {matched}"


def test_unknown_source_yields_no_framework(tmp_path: Path) -> None:
    (tmp_path / "x.py").write_text("import json\nprint(json.dumps({}))\n")
    assert pipeline.detect_framework(tmp_path) is None
