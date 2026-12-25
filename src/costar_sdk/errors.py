"""Stable CoStar SDK errors and HTTP/error-envelope mapping."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Optional


@dataclass
class CoStarError(Exception):
    code: str
    message: str
    http_status: Optional[int] = None
    endpoint: Optional[str] = None
    retryable: bool = False
    details: Mapping[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        bits = [self.code]
        if self.http_status is not None:
            bits.append(str(self.http_status))
        if self.endpoint:
            bits.append(self.endpoint)
        return ": ".join([" ".join(bits), self.message])

    def to_envelope(self) -> dict:
        error = {
            "code": self.code,
            "message": self.message,
            "retryable": self.retryable,
        }
        if self.http_status is not None:
            error["http_status"] = self.http_status
        if self.endpoint:
            error["endpoint"] = self.endpoint
        if self.details:
            error["details"] = dict(self.details)
        return {"ok": False, "error": error}


class ValidationError(CoStarError):
    def __init__(self, message: str, details: Optional[Mapping[str, Any]] = None):
        super().__init__("VALIDATION_ERROR", message, details=details or {})


class AuthRequired(CoStarError):
    def __init__(self, message: str = "CoStar session is not available", **kw):
        super().__init__("AUTH_REQUIRED", message, **kw)


class AccessRefused(CoStarError):
    def __init__(self, message: str = "CoStar refused the read-only request", **kw):
        kw.setdefault("http_status", 403)
        kw.setdefault("retryable", False)
        super().__init__("ACCESS_REFUSED", message, **kw)


class NotFound(CoStarError):
    def __init__(self, message: str = "CoStar resource not found", **kw):
        kw.setdefault("http_status", 404)
        super().__init__("NOT_FOUND", message, **kw)


class RateLimited(CoStarError):
    def __init__(self, message: str = "CoStar rate limited the request", **kw):
        kw.setdefault("http_status", 429)
        kw.setdefault("retryable", True)
        super().__init__("RATE_LIMITED", message, **kw)


class UpstreamError(CoStarError):
    def __init__(self, message: str = "CoStar upstream error", **kw):
        super().__init__("UPSTREAM_ERROR", message, **kw)


class SchemaDrift(CoStarError):
    def __init__(self, message: str = "Expected CoStar response key missing", **kw):
        super().__init__("SCHEMA_DRIFT", message, **kw)


class BridgeUnavailable(CoStarError):
    def __init__(self, message: str = "Local CoStar browser bridge unavailable", **kw):
        super().__init__("BRIDGE_UNAVAILABLE", message, **kw)


class NotSupported(CoStarError):
    def __init__(self, message: str = "Capability is not supported by this SDK path", **kw):
        super().__init__("NOT_SUPPORTED", message, **kw)


def error_for_status(status: int, *, endpoint: str = "", body: Any = None) -> CoStarError:
    """Map a CoStar HTTP status to a stable, non-retrying error by default."""
    snippet = ""
    if isinstance(body, str):
        snippet = body[:240]
    elif body is not None:
        snippet = str(body)[:240]
    if status == 400:
        return ValidationError("CoStar rejected the request", {"upstream": snippet})
    if status == 401:
        return AuthRequired("CoStar session is missing or expired", http_status=401,
                            endpoint=endpoint)
    if status == 403:
        return AccessRefused("CoStar returned 403; stop and report", endpoint=endpoint)
    if status == 404:
        return NotFound(endpoint=endpoint)
    if status == 429:
        return RateLimited(endpoint=endpoint)
    if 500 <= status <= 599:
        return UpstreamError("CoStar returned %s" % status, http_status=status,
                             endpoint=endpoint)
    return UpstreamError("Unexpected CoStar status %s" % status, http_status=status,
                         endpoint=endpoint)
