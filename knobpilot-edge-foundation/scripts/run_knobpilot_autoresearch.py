#!/usr/bin/env python3
"""Run the bounded KnobPilot-Edge autoresearch controller."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper.autoresearch import (
    AutoresearchController,
    AutoresearchLoopConfig,
    SubprocessJsonBackend,
)


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current-claim", required=True)
    parser.add_argument("--architecture-summary", required=True)
    parser.add_argument("--backend-matrix-json", type=Path, required=True)
    parser.add_argument("--experiment-results-json", type=Path, required=True)
    parser.add_argument("--simulator-error-json", type=Path, required=True)
    parser.add_argument("--open-problems-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--runner-cmd", nargs="+", required=True)
    parser.add_argument("--min-loops", type=int, default=25)
    parser.add_argument("--max-loops", type=int, default=25)
    parser.add_argument("--stall-limit", type=int, default=3)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    controller = AutoresearchController(
        backend=SubprocessJsonBackend(args.runner_cmd),
        config=AutoresearchLoopConfig(
            min_loops=args.min_loops,
            max_loops=args.max_loops,
            stall_limit=args.stall_limit,
        ),
    )
    ledger = controller.run(
        current_claim=args.current_claim,
        architecture_summary=args.architecture_summary,
        backend_matrix=load_json(args.backend_matrix_json),
        experiment_results=load_json(args.experiment_results_json),
        simulator_error_report=load_json(args.simulator_error_json),
        open_problems=list(load_json(args.open_problems_json)),
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(
        json.dumps(ledger.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
