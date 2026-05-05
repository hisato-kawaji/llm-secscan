from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES_ROOT = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def fixtures_root() -> Path:
    return FIXTURES_ROOT


@pytest.fixture
def sample_openai(fixtures_root: Path) -> Path:
    return fixtures_root / "sample_openai_app"


@pytest.fixture
def sample_langchain(fixtures_root: Path) -> Path:
    return fixtures_root / "sample_langchain_app"


@pytest.fixture
def sample_anthropic(fixtures_root: Path) -> Path:
    return fixtures_root / "sample_anthropic_app"


@pytest.fixture
def sample_gemini(fixtures_root: Path) -> Path:
    return fixtures_root / "sample_gemini_app"


@pytest.fixture
def sample_gemini_genai(fixtures_root: Path) -> Path:
    return fixtures_root / "sample_gemini_genai_app"
