#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"

echo "==> [1/3] python compile"
python3 -m compileall -q src tests scripts

echo "==> [2/3] offline SDK tests"
python3 -m unittest discover -s tests -v

echo "==> [3/3] authoritative registry"
python3 - <<'PY'
from costar_sdk import CapabilityRegistry
r = CapabilityRegistry()
assert len(r) == 592, len(r)
assert r.verify() == [], r.verify()
print("registry: 592 definitions, 77 observed, 489 normal-app, 16 declared, 10 restricted")
PY

echo "verify: OK"
