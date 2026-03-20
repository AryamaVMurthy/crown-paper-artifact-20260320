#!/usr/bin/env python3
"""Build a consolidated inventory of large end-to-end workloads centered on Gemma1B."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
REPORT_SOURCES = (
    "docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.json",
    "docs/reports/mixed_default_large_static_search_20260318/runs/run_001/static_large_cpu_mix/report.json",
    "docs/reports/mixed_default_large_static_search_20260318/runs/run_001/static_large_npu_mix/report.json",
    "docs/reports/mixed_default_large_static_search_20260318/runs/run_001/static_isolated_best/report.json",
    "docs/reports/mixed_default_large_static_search_20260318/runs/run_001/scheduler_support_cache_aware/report.json",
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args(argv)


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _classify_model_family(stage_tokens: list[str]) -> str:
    if any("gemma1b" in token for token in stage_tokens):
        return "gemma1b"
    if any("gemma270" in token for token in stage_tokens):
        return "gemma270"
    return "other"


def _parse_manifest_id(manifest_id: str) -> dict[str, object]:
    parts = manifest_id.split("__")
    workload_id = parts[0]
    stage_specs = parts[1:]
    stage_ids = [spec.split("@", 1)[0] for spec in stage_specs]
    backend_pattern = " -> ".join(stage.split(".")[-1] for stage in stage_ids)
    stage_count = len(stage_ids)
    response_stage_id = stage_ids[-1] if stage_ids else ""
    response_model_family = _classify_model_family(stage_ids[-1:])
    return {
        "workload_id": workload_id,
        "manifest_id": manifest_id,
        "stage_ids": stage_ids,
        "stage_count": stage_count,
        "backend_pattern": backend_pattern,
        "response_stage_id": response_stage_id,
        "response_model_family": response_model_family,
        "is_multi_model": stage_count > 1,
        "is_large_workload": stage_count >= 2 and response_model_family == "gemma1b",
    }


def _iter_manifest_ids(payload: dict[str, object]) -> list[tuple[str, str]]:
    manifests: list[tuple[str, str]] = []
    if isinstance(payload.get("rows"), list):
        for row in payload["rows"]:
            manifest_id = row.get("manifest_id")
            if isinstance(manifest_id, str):
                manifests.append(("rows", manifest_id))
    if isinstance(payload.get("summary"), list):
        for row in payload["summary"]:
            manifest_id = row.get("manifest_id")
            if isinstance(manifest_id, str):
                manifests.append(("summary", manifest_id))
    elif isinstance(payload.get("summary"), dict):
        scenarios = payload["summary"].get("scenarios")
        if isinstance(scenarios, dict):
            for scenario_id, scenario_payload in scenarios.items():
                workloads = scenario_payload.get("workloads", {})
                if not isinstance(workloads, dict):
                    continue
                for workload_id, workload_payload in workloads.items():
                    best_profile = workload_payload.get("best_profile", {})
                    manifest_id = best_profile.get("manifest_id")
                    if isinstance(manifest_id, str):
                        manifests.append((f"summary.scenarios.{scenario_id}.{workload_id}", manifest_id))
    if isinstance(payload.get("steps"), list):
        for row in payload["steps"]:
            manifest_id = row.get("selected_manifest_id")
            if isinstance(manifest_id, str):
                manifests.append(("steps", manifest_id))
    if isinstance(payload.get("policies"), list):
        for policy in payload["policies"]:
            for row in policy.get("steps", []):
                manifest_id = row.get("selected_manifest_id")
                if isinstance(manifest_id, str):
                    manifests.append((f"policies.{policy.get('policy_id', 'unknown')}", manifest_id))
    return manifests


def build_inventory(*, repo_root: Path, output_dir: Path) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_rows: list[dict[str, object]] = []
    workload_rollup: dict[str, dict[str, object]] = defaultdict(
        lambda: {
            "workload_id": "",
            "gemma1b_manifest_count": 0,
            "multi_model_manifest_count": 0,
            "backend_patterns": set(),
            "response_stage_ids": set(),
            "sources": set(),
        }
    )

    seen: set[tuple[str, str]] = set()
    for relative_path in REPORT_SOURCES:
        report_path = repo_root / relative_path
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        for source_kind, manifest_id in _iter_manifest_ids(payload):
            key = (relative_path, manifest_id)
            if key in seen:
                continue
            seen.add(key)
            parsed = _parse_manifest_id(manifest_id)
            if not parsed["is_large_workload"]:
                continue
            row = {
                "report_path": relative_path,
                "source_kind": source_kind,
                "workload_id": parsed["workload_id"],
                "manifest_id": parsed["manifest_id"],
                "stage_count": parsed["stage_count"],
                "stage_ids": "|".join(parsed["stage_ids"]),
                "backend_pattern": parsed["backend_pattern"],
                "response_stage_id": parsed["response_stage_id"],
                "response_model_family": parsed["response_model_family"],
                "is_multi_model": parsed["is_multi_model"],
            }
            manifest_rows.append(row)
            rollup = workload_rollup[parsed["workload_id"]]
            rollup["workload_id"] = parsed["workload_id"]
            rollup["gemma1b_manifest_count"] += 1
            rollup["multi_model_manifest_count"] += int(bool(parsed["is_multi_model"]))
            rollup["backend_patterns"].add(parsed["backend_pattern"])
            rollup["response_stage_ids"].add(parsed["response_stage_id"])
            rollup["sources"].add(relative_path)

    if not manifest_rows:
        raise ValueError("No Gemma1B large workloads found in configured sources.")

    summary_rows: list[dict[str, object]] = []
    for workload_id in sorted(workload_rollup):
        rollup = workload_rollup[workload_id]
        summary_rows.append(
            {
                "workload_id": workload_id,
                "gemma1b_manifest_count": rollup["gemma1b_manifest_count"],
                "multi_model_manifest_count": rollup["multi_model_manifest_count"],
                "backend_patterns": " || ".join(sorted(rollup["backend_patterns"])),
                "response_stage_ids": " || ".join(sorted(rollup["response_stage_ids"])),
                "sources": " || ".join(sorted(rollup["sources"])),
            }
        )

    payload = {
        "summary": summary_rows,
        "rows": sorted(manifest_rows, key=lambda row: (row["workload_id"], row["manifest_id"], row["report_path"])),
    }
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _write_csv(output_dir / "summary.csv", summary_rows)
    _write_csv(output_dir / "rows.csv", payload["rows"])
    (output_dir / "report.md").write_text(_render_markdown(summary_rows, payload["rows"]), encoding="utf-8")
    return payload


def _render_markdown(summary_rows: list[dict[str, object]], detail_rows: list[dict[str, object]]) -> str:
    lines = [
        "# Gemma1B Large Workload Inventory",
        "",
        "## Summary",
        "",
        "| workload_id | gemma1b_manifest_count | multi_model_manifest_count | backend_patterns | response_stage_ids | sources |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in summary_rows:
        lines.append(
            f"| {row['workload_id']} | {row['gemma1b_manifest_count']} | {row['multi_model_manifest_count']} | {row['backend_patterns']} | {row['response_stage_ids']} | {row['sources']} |"
        )
    lines.extend(
        [
            "",
            "## Detailed Manifests",
            "",
            "| workload_id | manifest_id | stage_count | backend_pattern | response_stage_id | report_path |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in detail_rows:
        lines.append(
            f"| {row['workload_id']} | `{row['manifest_id']}` | {row['stage_count']} | {row['backend_pattern']} | `{row['response_stage_id']}` | {row['report_path']} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    build_inventory(repo_root=args.repo_root, output_dir=args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
