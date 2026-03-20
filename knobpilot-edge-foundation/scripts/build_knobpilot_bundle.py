#!/usr/bin/env python3
"""Emit the default KnobPilot-Edge control-plane bundle."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.workloads import build_default_workload_manifests
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


def _stage_to_dict(stage: object) -> dict[str, object]:
    return {
        "stage_id": stage.stage_id,
        "family": stage.family,
        "backend": stage.backend,
        "description": stage.description,
        "hybrid_allowed": stage.hybrid_allowed,
        "verified": stage.verified,
        "notes": stage.notes,
    }


def _variant_to_dict(variant: object) -> dict[str, object]:
    return {
        "variant_id": variant.variant_id,
        "family": variant.family,
        "knobs": variant.knobs,
        "quality_prior": variant.quality_prior,
    }


def _manifest_to_dict(manifest: object) -> dict[str, object]:
    return {
        "manifest_id": manifest.manifest_id,
        "workload_id": manifest.workload_id,
        "dataset_slice": manifest.dataset_slice,
        "seed": manifest.seed,
        "warmup_runs": manifest.warmup_runs,
        "measured_runs": manifest.measured_runs,
        "stages": [
            {"stage_id": stage.stage_id, "variant_id": stage.variant_id}
            for stage in manifest.stages
        ],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Directory where the bundle files will be written.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    workloads = build_default_workload_manifests()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    (args.output_dir / "registry.json").write_text(
        json.dumps(
            {stage_id: _stage_to_dict(stage) for stage_id, stage in sorted(registry.items())},
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "variants.json").write_text(
        json.dumps(
            [_variant_to_dict(variant) for variant in catalog.all()],
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "workloads.json").write_text(
        json.dumps(
            [_manifest_to_dict(manifest) for manifest in workloads],
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    autoresearch_seed = {
        "current_claim": (
            "We build a support-aware heterogeneous runtime for multimodal agent pipelines "
            "on LiteRT/QNN, using a calibrated simulator to jointly optimize stage placement "
            "and inference knobs under latency, memory, and energy constraints."
        ),
        "architecture_summary": "KnobPilot-Edge control-plane seed bundle generated from repo defaults.",
        "backend_matrix": {
            "fastvlm": ["cpu", "npu"],
            "gemma1b": ["cpu", "npu_hybrid"],
            "gemma270": ["cpu", "npu_hybrid"],
            "embeddinggemma": ["cpu", "gpu"],
            "whisper": ["cpu", "npu_hybrid"],
        },
        "experiment_results": {"best_scheduler_gain": None},
        "simulator_error_report": {"latency_mape": None, "memory_mape": None},
        "open_problems": [
            "gpu_qualification",
            "simulator_calibration",
            "support_aware_scheduler_evaluation",
        ],
        "min_autoresearch_loops": 25,
    }
    (args.output_dir / "autoresearch_seed.json").write_text(
        json.dumps(autoresearch_seed, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "backend_matrix.json").write_text(
        json.dumps(autoresearch_seed["backend_matrix"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "experiment_results.json").write_text(
        json.dumps(autoresearch_seed["experiment_results"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "simulator_error.json").write_text(
        json.dumps(autoresearch_seed["simulator_error_report"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "open_problems.json").write_text(
        json.dumps(autoresearch_seed["open_problems"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
