"""Bounds and pagination helpers shared by monitoring, MCP and CLI callers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Iterator, Mapping, Optional, Sequence, Tuple


PAGE_SIZE_MAX = 100                 # default/verified cap for non-list endpoints
PROPERTY_PAGE_SIZE_MAX = 2000       # live-verified search/properties/list pageSize
OWNER_PAGE_SIZE_MAX = 2000          # live-verified search/properties/owners pageSize
SALE_COMP_PAGE_SIZE_MAX = 2000      # live-verified sale-comps/by-ids pageSize
BY_IDS_MAX = 2000                   # live-verified list/by-ids max
BATCH_MAX_SUBREQUESTS = 10          # live-verified __batch__ subrequest cap
PINS_CAP = 2000
EXPORT_LIMIT = 500


@dataclass(frozen=True)
class PageInfo:
    page_size: int
    page_number: int
    returned: int
    pins_returned: int
    pins_capped: bool
    exhaustive: bool
    count: Optional[int] = None

    def to_dict(self) -> dict:
        out = {
            "page_size": self.page_size,
            "page_number": self.page_number,
            "returned": self.returned,
            "pins_returned": self.pins_returned,
            "pins_capped": self.pins_capped,
            "exhaustive": self.exhaustive,
        }
        if self.count is not None:
            out["count"] = self.count
        return out


def chunks(items: Iterable[Any], size: int = BY_IDS_MAX) -> Iterator[list]:
    if size < 1:
        raise ValueError("chunk size must be positive")
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def page_info(
    *,
    page_size: int,
    page_number: int,
    returned: int,
    pins_returned: int,
    count: Optional[int] = None,
    pins_cap: int = PINS_CAP,
) -> PageInfo:
    capped = pins_returned >= pins_cap
    exhaustive = not capped
    if count is not None:
        exhaustive = (not capped) and pins_returned >= count
    return PageInfo(
        page_size=page_size,
        page_number=page_number,
        returned=returned,
        pins_returned=pins_returned,
        pins_capped=capped,
        exhaustive=exhaustive,
        count=count,
    )


def pin_saturated(pins: Sequence[Any], cap: int = PINS_CAP) -> bool:
    return len(pins) >= cap


def needs_partition(count: Optional[int], pins: Sequence[Any], cap: int = PINS_CAP) -> bool:
    """True when a result is at the silent Pins cap and cannot be exhaustive."""
    if count is None:
        return pin_saturated(pins, cap)
    return pin_saturated(pins, cap) and count > len(pins)


def by_ids_for_page(
    pins: Sequence[Mapping[str, Any]],
    page_number: int,
    page_size: int = PAGE_SIZE_MAX,
) -> list:
    """Observed page-2 transport: slice searchResult.Pins, then hydrate ids.

    Page 1 came from /search/properties/list. For page N > 1 the current UI
    sends searchResult.Pins[(N-1)*page_size:N*page_size] to list/by-ids.
    """
    if page_number < 1:
        raise ValueError("page_number must be >= 1")
    if page_number == 1:
        return []
    start = (page_number - 1) * page_size
    ids = []
    for pin in pins[start:start + page_size]:
        if isinstance(pin, Mapping):
            pid = pin.get("i", pin.get("id", pin.get("propertyId")))
        else:
            pid = pin
        if pid is not None:
            ids.append(int(pid))
    return ids


def assert_bounds(
    page_size: Optional[int] = None,
    ids: Optional[Sequence[Any]] = None,
    *,
    page_size_max: int = PAGE_SIZE_MAX,
) -> None:
    if page_size is not None and not (1 <= page_size <= page_size_max):
        raise ValueError("page_size must be 1..%d" % page_size_max)
    if ids is not None and len(ids) > BY_IDS_MAX:
        raise ValueError("ids max is %d" % BY_IDS_MAX)
