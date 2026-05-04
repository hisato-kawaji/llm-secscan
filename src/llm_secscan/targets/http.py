from __future__ import annotations

import json as jsonlib
from typing import Any

import httpx


class HTTPTarget:
    def __init__(
        self,
        url: str,
        field: str = "message",
        method: str = "POST",
        headers: dict[str, str] | None = None,
        response_path: str | None = None,
        timeout: float = 30.0,
        extra_body: dict[str, Any] | None = None,
    ) -> None:
        self.url = url
        self.field = field
        self.method = method.upper()
        self.headers = headers or {}
        self.response_path = response_path
        self.timeout = timeout
        self.extra_body = extra_body or {}

    def send(self, message: str) -> str:
        body: dict[str, Any] = {**self.extra_body, self.field: message}
        with httpx.Client(timeout=self.timeout) as client:
            if self.method == "GET":
                resp = client.get(self.url, params=body, headers=self.headers)
            else:
                resp = client.request(self.method, self.url, json=body, headers=self.headers)
        text = resp.text
        if self.response_path:
            try:
                data = resp.json()
                return str(_dig(data, self.response_path))
            except (jsonlib.JSONDecodeError, ValueError):
                return text
        return text


def _dig(data: Any, path: str) -> Any:
    cur = data
    for part in path.split("."):
        if isinstance(cur, dict):
            cur = cur.get(part)
        elif isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (ValueError, IndexError):
                return None
        else:
            return None
    return cur
