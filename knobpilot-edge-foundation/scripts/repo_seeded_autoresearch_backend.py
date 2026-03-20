#!/usr/bin/env python3
"""Evidence-backed JSON backend for the KnobPilot autoresearch controller."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper.repo_seeded_backend import generate_loop_output


def main() -> int:
    payload = json.loads(sys.stdin.read())
    output = generate_loop_output(
        role=str(payload["role"]),
        context=dict(payload["context"]),
        loop_index=int(payload.get("loop_index", 1)),
        prior_loops=list(payload.get("prior_loops", [])),
    )
    sys.stdout.write(
        json.dumps(
            {
                "critique": output.critique,
                "idea": output.idea,
                "experiment": output.experiment,
                "implementation_delta": output.implementation_delta,
                "decision": output.decision,
                "changed_metrics": output.changed_metrics,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
