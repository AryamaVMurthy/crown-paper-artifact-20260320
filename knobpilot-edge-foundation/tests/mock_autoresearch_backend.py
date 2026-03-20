#!/usr/bin/env python3
"""Deterministic JSON backend for autoresearch CLI integration tests."""

from __future__ import annotations

import json
import sys


def main() -> int:
    request = json.loads(sys.stdin.read())
    role = request["role"]
    response = {
        "critique": f"{role}: critique",
        "idea": f"{role}: idea",
        "experiment": f"{role}: experiment",
        "implementation_delta": f"{role}: delta",
        "decision": "accept",
        "changed_metrics": True,
    }
    sys.stdout.write(json.dumps(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
