#!/usr/bin/env python3
"""Scan docs/reports and emit a master benchmark catalog."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


def _classify_family(report_dir: Path) -> str:
    name = report_dir.name
    if "cache_sweep" in name:
        return "cache_sweep"
    if "preload" in name:
        return "preload"
    if "warm_state" in name:
        return "warm_state"
    if "reset_state" in name:
        return "reset_state"
    if "gqa" in name:
        return "gqa"
    if "live_scheduler" in name:
        return "live_scheduler"
    if "hardware_profile" in name:
        return "hardware_profile"
    if "knob_sweep" in name:
        return "knob_sweep"
    if "measured_bundle" in name:
        return "measured_bundle"
    if "end_to_end" in name:
        return "end_to_end_status"
    return "other"


def _parse_status_md(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    pattern = re.compile(r"^- ([^:]+): `(.*)`$")
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line.strip())
        if match:
            result[match.group(1)] = match.group(2)
    return result


def _extract_summary(report_dir: Path) -> dict[str, object]:
    report_json = report_dir / "report.json"
    summary_json = report_dir / "summary.json"
    status_md = report_dir / "status.md"
    if report_json.is_file():
        payload = json.loads(report_json.read_text(encoding="utf-8"))
        summary = payload.get("summary")
        if isinstance(summary, dict):
            return {"source": "report.json", "summary": summary}
        return {"source": "report.json", "keys": sorted(payload.keys())}
    if summary_json.is_file():
        payload = json.loads(summary_json.read_text(encoding="utf-8"))
        return {"source": "summary.json", "summary": payload}
    if status_md.is_file():
        return {"source": "status.md", "summary": _parse_status_md(status_md)}
    nested_assets: list[dict[str, object]] = []
    recognized_names = {
        "report.json",
        "summary.json",
        "status.md",
        "acceptance_report.json",
        "simulator_verification.json",
        "workload_comparisons.json",
        "acceptance_report.md",
        "report.md",
    }
    for candidate in sorted(report_dir.rglob("*")):
        if not candidate.is_file():
            continue
        if candidate.name not in recognized_names:
            continue
        relative_path = str(candidate.relative_to(report_dir))
        if candidate.name == "status.md":
            nested_summary: object = _parse_status_md(candidate)
        elif candidate.suffix == ".md":
            nested_summary = {"markdown": True}
        else:
            payload = json.loads(candidate.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                nested_summary = payload.get("summary", payload)
            elif isinstance(payload, list):
                nested_summary = {"list_length": len(payload)}
            else:
                nested_summary = {"type": type(payload).__name__}
        nested_assets.append(
            {
                "relative_path": relative_path,
                "source": candidate.name,
                "summary": nested_summary,
            }
        )
    if nested_assets:
        return {
            "source": "nested",
            "asset_count": len(nested_assets),
            "nested_assets": nested_assets,
        }
    return {"source": "none", "asset_count": 0, "nested_assets": []}


def build_catalog(reports_root: Path) -> dict[str, object]:
    entries: list[dict[str, object]] = []
    family_counts: dict[str, int] = {}
    for report_dir in sorted(path for path in reports_root.iterdir() if path.is_dir()):
        family = _classify_family(report_dir)
        family_counts[family] = family_counts.get(family, 0) + 1
        entries.append(
            {
                "report_id": report_dir.name,
                "family": family,
                "path": str(report_dir),
                **_extract_summary(report_dir),
            }
        )
    return {
        "report_count": len(entries),
        "families": family_counts,
        "entries": entries,
    }


def write_catalog(output_dir: Path, payload: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Master Benchmark Catalog",
        "",
        f"- report count: `{payload['report_count']}`",
        "",
        "## Families",
        "",
    ]
    for family, count in sorted(payload["families"].items()):
        lines.append(f"- `{family}`: `{count}`")
    lines.extend(["", "## Reports", ""])
    for entry in payload["entries"]:
        lines.append(
            f"- `{entry['report_id']}` family=`{entry['family']}` source=`{entry['source']}` path=`{entry['path']}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reports-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    payload = build_catalog(args.reports_root)
    write_catalog(args.output_dir, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
