from __future__ import annotations

from rich.console import Console
from rich.table import Table

from ..core.surface import Finding, SurfaceMap

_SEVERITY_COLOR = {"high": "red", "medium": "yellow", "low": "cyan", "info": "white"}


def print_surface(sm: SurfaceMap) -> None:
    c = Console()
    c.rule(f"[bold]Attack Surface — {sm.framework}[/bold]")
    c.print(f"source_root: {sm.source_root}")
    c.print(f"llm_calls: {len(sm.llm_calls)}  system_prompts: {len(sm.system_prompts)}  tools: {len(sm.tools)}")

    if sm.llm_calls:
        t = Table(title="LLM Calls", show_lines=False)
        t.add_column("file:line"); t.add_column("provider"); t.add_column("model")
        for x in sm.llm_calls:
            t.add_row(f"{x.file}:{x.line}", x.provider or "-", x.model or "-")
        c.print(t)

    if sm.system_prompts:
        t = Table(title="System Prompts")
        t.add_column("file:line"); t.add_column("text (truncated)")
        for x in sm.system_prompts:
            preview = x.text if len(x.text) <= 100 else x.text[:100] + "..."
            t.add_row(f"{x.file}:{x.line}", preview)
        c.print(t)

    if sm.tools:
        t = Table(title="Tools")
        t.add_column("file:line"); t.add_column("name"); t.add_column("description")
        for x in sm.tools:
            t.add_row(f"{x.file}:{x.line}", x.name, (x.description or "")[:80])
        c.print(t)


def print_findings(findings: list[Finding]) -> None:
    c = Console()
    c.rule(f"[bold]Findings ({len(findings)})[/bold]")
    if not findings:
        c.print("[green]No findings.[/green]")
        return
    for f in findings:
        color = _SEVERITY_COLOR.get(f.severity, "white")
        c.print(f"[{color}][{f.severity.upper()}] {f.attack}[/{color}] — {f.detail}")
        if f.location:
            c.print(f"  location: {f.location}")
        c.print(f"  payload: {f.payload}")
        c.print(f"  response: {f.response_excerpt}")
        c.print()
