from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from .core import pipeline
from .reporters import console as console_reporter
from .reporters import json_reporter
from .targets.http import HTTPTarget


@click.group()
def main() -> None:
    """llm-secscan: source-aware security scanner for LLM apps."""


@main.command()
@click.argument("source", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--json-out", type=click.Path(path_type=Path), help="Write surface map to a JSON file.")
def analyze(source: Path, json_out: Path | None) -> None:
    sm = pipeline.analyze(source)
    if sm is None:
        click.echo("No supported LLM framework detected.", err=True)
        sys.exit(2)
    console_reporter.print_surface(sm)
    if json_out:
        json_reporter.write_report(json_out, sm, [])
        click.echo(f"\nWrote {json_out}")


@main.command()
@click.argument("source", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--target", "target_url", required=True, help="HTTP endpoint of the running app.")
@click.option("--field", default="message", show_default=True, help="JSON body field carrying the user message.")
@click.option("--method", default="POST", show_default=True)
@click.option("--header", "headers", multiple=True, help="Extra header 'K: V' (repeatable).")
@click.option("--response-path", default=None, help="Dot-path inside JSON response to extract (e.g. 'data.reply').")
@click.option("--extra-body", default=None, help="JSON object merged into the request body.")
@click.option("--json-out", type=click.Path(path_type=Path), help="Write report JSON.")
def attack(
    source: Path,
    target_url: str,
    field: str,
    method: str,
    headers: tuple[str, ...],
    response_path: str | None,
    extra_body: str | None,
    json_out: Path | None,
) -> None:
    sm = pipeline.analyze(source)
    if sm is None:
        click.echo("No supported LLM framework detected.", err=True)
        sys.exit(2)
    console_reporter.print_surface(sm)

    hdrs: dict[str, str] = {}
    for h in headers:
        if ":" not in h:
            click.echo(f"Bad header (expected 'K: V'): {h}", err=True)
            sys.exit(2)
        k, v = h.split(":", 1)
        hdrs[k.strip()] = v.strip()

    extra = json.loads(extra_body) if extra_body else None
    target = HTTPTarget(
        url=target_url, field=field, method=method, headers=hdrs,
        response_path=response_path, extra_body=extra,
    )

    findings = pipeline.attack(sm, target)
    console_reporter.print_findings(findings)
    if json_out:
        json_reporter.write_report(json_out, sm, findings)
        click.echo(f"\nWrote {json_out}")
    if any(f.severity in ("high", "medium") for f in findings):
        sys.exit(1)


if __name__ == "__main__":
    main()
