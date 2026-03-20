#!/usr/bin/env python3
"""Run the autoresearch loop on a fixed interval schedule."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import shlex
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
from paper.interval_runner import run_interval_session


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--runner-cmd", nargs="+", required=True)
    parser.add_argument("--interval-minutes", type=int, required=True)
    parser.add_argument("--time-mode", choices=("simulate", "sleep"), default="simulate")
    parser.add_argument("--start-time", required=True)
    parser.add_argument("--min-loops", type=int, default=25)
    parser.add_argument("--max-loops", type=int, default=25)
    parser.add_argument("--stall-limit", type=int, default=3)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    runner_cmd = list(args.runner_cmd)
    if len(runner_cmd) == 1:
        runner_cmd = shlex.split(runner_cmd[0])
    if not runner_cmd:
        raise ValueError("runner_cmd must contain at least one executable token")
    seed = dict(load_json(args.seed_json))
    controller = AutoresearchController(
        backend=SubprocessJsonBackend(runner_cmd),
        config=AutoresearchLoopConfig(
            min_loops=args.min_loops,
            max_loops=args.max_loops,
            stall_limit=args.stall_limit,
        ),
    )
    session = run_interval_session(
        controller=controller,
        interval_minutes=args.interval_minutes,
        start_time=datetime.fromisoformat(args.start_time),
        time_mode=args.time_mode,
        current_claim=str(seed["current_claim"]),
        architecture_summary=str(seed["architecture_summary"]),
        backend_matrix=dict(seed["backend_matrix"]),
        experiment_results=dict(seed["experiment_results"]),
        simulator_error_report=dict(seed["simulator_error_report"]),
        open_problems=list(seed["open_problems"]),
    )
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(
        json.dumps(session.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
