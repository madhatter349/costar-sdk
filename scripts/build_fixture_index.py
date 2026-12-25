#!/usr/bin/env python3
"""Map sanitized API fixture files to their logical /home/api/v1 endpoints."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    fixtures = {}
    for fixture in sorted((ROOT / "data" / "fixtures" / "api").glob("*.json")):
        schema = json.loads((ROOT / "data" / "schemas" / fixture.name).read_text())
        method, endpoint = schema["endpoint"].split(" ", 1)
        if "://" in endpoint:
            endpoint = "/home/api/v1" + endpoint.split("/home/api/v1", 1)[1]
        fixtures[fixture.name] = method.upper() + " " + endpoint
    out = {
        "note": "Fixture filename -> logical /home/api/v1 endpoint. :id matches any numeric path segment.",
        "fixtures": fixtures,
    }
    (ROOT / "data" / "fixtures" / "api_index.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    print(json.dumps({"fixtures": len(fixtures)}))


if __name__ == "__main__":
    main()
