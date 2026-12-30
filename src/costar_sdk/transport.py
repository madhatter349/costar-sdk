"""Transport boundary: one request shape for the browser bridge and fixtures."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Optional, Protocol, Sequence, Union

from .errors import (
    AccessRefused,
    AuthRequired,
    BridgeUnavailable,
    CoStarError,
    NotFound,
    RateLimited,
    UpstreamError,
    ValidationError,
    error_for_status,
)
from .provenance import isoformat, utcnow


WEB_PREFIX = "/home/api/v1/"


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    body: Any = None
    query: Mapping[str, Any] = field(default_factory=dict)
    binary: bool = False

    def endpoint(self) -> str:
        return "%s %s" % (self.method.upper(), self.path)


@dataclass(frozen=True)
class Response:
    status: int
    data: Any
    text: str = ""
    observed_at: datetime = field(default_factory=utcnow)
    capture_id: Optional[str] = None
    elapsed_ms: Optional[float] = None
    request: Optional[Request] = None

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    def raise_for_status(self) -> "Response":
        if not self.ok:
            raise error_for_status(self.status, endpoint=self.request.endpoint()
                                   if self.request else "", body=self.data or self.text)
        return self

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "data": self.data,
            "observed_at": isoformat(self.observed_at),
            "capture_id": self.capture_id,
            "elapsed_ms": self.elapsed_ms,
        }


class Transport(Protocol):
    def request(self, request: Request) -> Response: ...


def _read_json(url: str, timeout: float, headers: Mapping[str, str]) -> Any:
    req = urllib.request.Request(url, headers=dict(headers), method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode() or "{}")


class BridgeTransport:
    """Call the local costar-cook browser bridge's new /web endpoints.

    The bridge owns the CoStar session and signed app headers. This transport
    sends only the logical /home/api/v1 request; no cookie or token ever enters
    the SDK.
    """

    def __init__(
        self,
        base_url: str,
        token: str = "",
        timeout: float = 60.0,
        auto_refresh: bool = True,
        request_path: str = "/web",
        refresh_path: str = "/web/refresh",
        batch_referrer: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.auto_refresh = auto_refresh
        self.request_path = request_path
        self.refresh_path = refresh_path
        self.batch_referrer = batch_referrer
        self._context_ready = not auto_refresh
        # Measured bridge HTTP accounting. The bridge is the local external
        # interface; these are actual request/response bytes for each POST.
        self.metrics = {
            "http_requests": 0, "request_http": 0, "refresh_http": 0,
            "request_bytes": 0, "response_bytes": 0,
            "app_context_http": 0, "app_context_response_bytes": 0,
            "failed_requests": 0,
        }

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.token:
            headers["X-Api-Token"] = self.token
        return headers

    def _post(self, path: str, payload: Mapping[str, Any], timeout: Optional[float] = None) -> Any:
        body = json.dumps(payload).encode()
        req = urllib.request.Request(
            self.base_url + path,
            data=body,
            headers=self._headers(),
            method="POST",
        )
        self.metrics["request_bytes"] += len(body)
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as resp:
                raw = resp.read()
                self.metrics["response_bytes"] += len(raw)
                out = json.loads(raw.decode() or "{}")
        except urllib.error.HTTPError as exc:
            self.metrics["failed_requests"] += 1
            raw = exc.read().decode()[:400]
            if exc.code in (401, 403):
                raise AuthRequired("bridge auth failed: HTTP %s" % exc.code,
                                   http_status=exc.code) from exc
            raise BridgeUnavailable("bridge HTTP %s: %s" % (exc.code, raw)) from exc
        except (urllib.error.URLError, OSError) as exc:
            self.metrics["failed_requests"] += 1
            raise BridgeUnavailable("bridge unreachable at %s: %s" % (self.base_url, exc)) from exc
        except ValueError as exc:
            self.metrics["failed_requests"] += 1
            raise UpstreamError("bridge returned invalid JSON") from exc
        self.metrics["http_requests"] += 1
        if path == self.request_path:
            self.metrics["request_http"] += 1
        elif path == self.refresh_path:
            self.metrics["refresh_http"] += 1
            calls = out.get("web_calls") or []
            if isinstance(calls, list):
                self.metrics["app_context_http"] += len(calls)
                for call in calls:
                    if isinstance(call, Mapping):
                        try:
                            self.metrics["app_context_response_bytes"] += int(
                                call.get("bytes") or call.get("encoded_data_length") or 0)
                        except (TypeError, ValueError):
                            pass
        return out

    def refresh_context(self) -> dict:
        out = self._post(self.refresh_path, {}, timeout=max(self.timeout, 90))
        if not out.get("ok"):
            error = str(out.get("error") or "application context not loaded")
            if "blocked" in error.lower() or "403" in error:
                raise AuthRequired(error, http_status=out.get("app_status"))
            raise BridgeUnavailable(error)
        self._context_ready = True
        return out

    def request(self, request: Request) -> Response:
        if not request.path.startswith(WEB_PREFIX):
            raise ValidationError("only /home/api/v1 paths are supported", {
                "path": request.path,
            })
        if not self._context_ready:
            self.refresh_context()
        payload = {
            "method": request.method.upper(),
            "path": request.path,
            "body": request.body,
        }
        if self.batch_referrer and request.path == "/home/api/v1/__batch__":
            payload["referrer"] = self.batch_referrer
        if request.binary:
            payload["binary"] = True
        started = time.monotonic()
        try:
            out = self._post(self.request_path, payload)
        except AuthRequired:
            raise
        elapsed = (time.monotonic() - started) * 1000.0
        status = out.get("status")
        if status is None:
            error = str(out.get("error") or "")
            if "app_context" in error or "application context" in error:
                self._context_ready = False
                if self.auto_refresh:
                    self.refresh_context()
                    out = self._post(self.request_path, payload)
                    status = out.get("status")
            if status is None:
                raise BridgeUnavailable(error or "bridge returned no HTTP status")
        data = out.get("data")
        text = out.get("text") or ""
        if data is None and text:
            try:
                data = json.loads(text)
            except ValueError:
                data = None
        return Response(
            status=int(status),
            data=data,
            text=text,
            observed_at=utcnow(),
            capture_id=None,
            elapsed_ms=round(elapsed, 1),
            request=request,
        )

    def health(self) -> dict:
        return _read_json(self.base_url + "/health", self.timeout, {})


class FixtureTransport:
    """Deterministic offline transport backed by sanitized fixture files."""

    def __init__(
        self,
        responses: Mapping[tuple, Any],
        *,
        observed_at: Optional[datetime] = None,
        capture_id: str = "fixture",
    ):
        self.responses = {k: v for k, v in responses.items()}
        self.observed_at = observed_at or utcnow()
        self.capture_id = capture_id
        self.calls = []

    @classmethod
    def from_directory(
        cls,
        directory: Union[str, Path],
        *,
        observed_at: Optional[datetime] = None,
        capture_id: str = "fixture",
    ) -> "FixtureTransport":
        directory = Path(directory)
        index_path = directory / "api_index.json"
        if not index_path.exists():
            index_path = directory.parent / "api_index.json"
        index = json.loads(index_path.read_text())
        responses = {}
        for name, endpoint in index["fixtures"].items():
            payload = json.loads((directory / name).read_text())
            method, path = endpoint.split(" ", 1)
            responses[(method.upper(), path)] = payload
        return cls(responses, observed_at=observed_at, capture_id=capture_id)

    @staticmethod
    def _normalise_path(path: str) -> str:
        path = path.split("?", 1)[0]
        parts = []
        for part in path.split("/"):
            parts.append(":id" if part.isdigit() else part)
        return "/".join(parts)

    def request(self, request: Request) -> Response:
        self.calls.append(request)
        path = self._normalise_path(request.path)
        payload = self.responses.get((request.method.upper(), request.path))
        if payload is None:
            payload = self.responses.get((request.method.upper(), path))
        if payload is None:
            raise NotFound("no fixture for %s" % request.endpoint(),
                           endpoint=request.endpoint())
        return Response(
            status=200,
            data=payload,
            observed_at=self.observed_at,
            capture_id=self.capture_id,
            request=request,
        )


class RecordingTransport:
    """Wrap another transport and retain requests/status for regression tests."""

    def __init__(self, inner: Transport):
        self.inner = inner
        self.calls = []

    def request(self, request: Request) -> Response:
        response = self.inner.request(request)
        self.calls.append((request, response.status))
        return response
