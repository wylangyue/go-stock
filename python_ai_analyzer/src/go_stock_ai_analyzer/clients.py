from __future__ import annotations

import json
from typing import Any
from urllib import parse, request


class HTTPClient:
    def __init__(self, timeout: int = 20, user_agent: str | None = None):
        self.timeout = timeout
        self.user_agent = user_agent or "PythonHTTPClient/1.0"

    @staticmethod
    def _build_url(url: str, params: dict[str, Any] | None = None) -> str:
        if not params:
            return url
        q = parse.urlencode(params, doseq=True)
        sep = "&" if "?" in url else "?"
        return f"{url}{sep}{q}"

    def _build_request(
        self,
        url: str,
        method: str = "GET",
        payload: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ):
        raw_headers = {"User-Agent": self.user_agent}
        if headers:
            raw_headers.update(headers)
        data = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            raw_headers.setdefault("Content-Type", "application/json")
        return request.Request(url=url, method=method, headers=raw_headers, data=data)

    def get_json(self, url: str, headers: dict[str, str] | None = None, params: dict[str, Any] | None = None) -> Any:
        req = self._build_request(self._build_url(url, params), headers=headers)
        with request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get_text(
        self,
        url: str,
        encoding: str = "utf-8",
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
    ) -> str:
        req = self._build_request(self._build_url(url, params), headers=headers)
        with request.urlopen(req, timeout=self.timeout) as resp:
            return resp.read().decode(encoding, errors="ignore")

    def post_json(self, url: str, payload: dict[str, Any], headers: dict[str, str] | None = None) -> Any:
        req = self._build_request(url, method="POST", payload=payload, headers=headers)
        with request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
