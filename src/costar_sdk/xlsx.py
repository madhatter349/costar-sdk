"""Small stdlib-only XLSX reader for the CoStar export workbook."""

from __future__ import annotations

import io
import re
import zipfile
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Tuple


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _col_index(ref: str) -> int:
    letters = re.match(r"([A-Z]+)", ref or "")
    if not letters:
        return 0
    n = 0
    for ch in letters.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def parse_xlsx(content: bytes) -> Tuple[List[str], List[Dict[str, Any]]]:
    """Return (headers, row dicts) from the first worksheet in an XLSX file."""
    z = zipfile.ZipFile(io.BytesIO(content))
    shared: List[str] = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root:
            shared.append("".join(t.text or "" for t in si.iter() if _local(t.tag) == "t"))
    sheets = sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
    if not sheets:
        raise ValueError("XLSX has no worksheet")
    root = ET.fromstring(z.read(sheets[0]))
    matrix: List[List[Any]] = []
    for row in root.iter():
        if _local(row.tag) != "row":
            continue
        values: Dict[int, Any] = {}
        for cell in row:
            if _local(cell.tag) != "c":
                continue
            idx = _col_index(cell.attrib.get("r", ""))
            ctype = cell.attrib.get("t", "")
            val = None
            for child in cell:
                if _local(child.tag) == "v":
                    val = child.text or ""
                elif _local(child.tag) == "is":
                    val = "".join(t.text or "" for t in child.iter() if _local(t.tag) == "t")
            if ctype == "s" and val not in (None, ""):
                val = shared[int(val)]
            elif ctype == "b":
                val = (str(val) == "1")
            elif ctype == "inlineStr":
                pass
            elif isinstance(val, str) and val == "":
                val = ""
            values[idx] = val
        if values:
            width = max(values) + 1
            matrix.append([values.get(i) for i in range(width)])
    if not matrix:
        return [], []
    headers = ["" if v is None else str(v) for v in matrix[0]]
    rows = []
    for values in matrix[1:]:
        rows.append({headers[i]: (values[i] if i < len(values) else None)
                     for i in range(len(headers)) if headers[i]})
    return headers, rows
