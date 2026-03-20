#!/usr/bin/env python3
"""Run the bounded mixed-stream live scheduler experiment on device."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_streams import (
    StreamPolicy,
    StreamRequest,
    evaluate_live_scheduler_stream,
    run_live_scheduler_stream_holdout,
)
from executor.workloads import (
    build_candidate_workload_manifests,
    build_live_scheduler_candidate_manifests,
)


def build_stream_requests(scenario: str = "default") -> tuple[StreamRequest, ...]:
    scenarios: dict[str, tuple[StreamRequest, ...]] = {
        "default": (
            StreamRequest(
                step_id="step-001-rag-cold",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-002-vlm-after-rag",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-003-voice-after-vlm",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-004-vlm-repeat",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
        ),
        "voice_repeat_hot": (
            StreamRequest(
                step_id="step-001-voice-cold",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-002-voice-repeat",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-003-voice-repeat",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
        ),
        "voice_reset_cold": (
            StreamRequest(
                step_id="step-001-voice-cold",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-002-voice-reset",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-003-voice-reset",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
        ),
        "vlm_repeat_hot": (
            StreamRequest(
                step_id="step-001-vlm-cold",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-002-vlm-repeat",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-003-vlm-repeat",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
        ),
        "vlm_reset_cold": (
            StreamRequest(
                step_id="step-001-vlm-cold",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
                metadata={"runtime_reset_stage_ids": ["fastvlm.cpu", "fastvlm.npu"]},
            ),
            StreamRequest(
                step_id="step-002-vlm-reset",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
                metadata={"runtime_reset_stage_ids": ["fastvlm.cpu", "fastvlm.npu"]},
            ),
            StreamRequest(
                step_id="step-003-vlm-reset",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
                metadata={"runtime_reset_stage_ids": ["fastvlm.cpu", "fastvlm.npu"]},
            ),
        ),
        "rag_repeat_hot": (
            StreamRequest(
                step_id="step-001-rag-cold",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-002-rag-repeat",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-003-rag-repeat",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
        ),
        "rag_reset_cold": (
            StreamRequest(
                step_id="step-001-rag-cold",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
                metadata={
                    "runtime_reset_stage_ids": [
                        "fastvlm.npu",
                        "embeddinggemma.cpu",
                        "gemma270.npu",
                    ]
                },
            ),
            StreamRequest(
                step_id="step-002-rag-reset",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
                metadata={
                    "runtime_reset_stage_ids": [
                        "fastvlm.npu",
                        "embeddinggemma.cpu",
                        "gemma270.npu",
                    ]
                },
            ),
            StreamRequest(
                step_id="step-003-rag-reset",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
                metadata={
                    "runtime_reset_stage_ids": [
                        "fastvlm.npu",
                        "embeddinggemma.cpu",
                        "gemma270.npu",
                    ]
                },
            ),
        ),
        "mixed_cache_pressure": (
            StreamRequest(
                step_id="step-001-vlm-cold",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
                reset_hot_stage_ids=True,
            ),
            StreamRequest(
                step_id="step-002-voice-after-vlm",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-003-rag-after-voice",
                workload_id="multimodal_rag",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-004-vlm-repeat",
                workload_id="vlm_one_shot",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
            StreamRequest(
                step_id="step-005-voice-repeat",
                workload_id="voice_assistant",
                queue_depth=1,
                thermal_headroom=0.8,
            ),
        ),
    }
    return scenarios[scenario]


def build_default_stream_policies() -> tuple[StreamPolicy, ...]:
    bounded_candidates = build_live_scheduler_candidate_manifests()
    full_candidates = build_candidate_workload_manifests()
    large_voice_candidates = {
        "voice_assistant": [
            manifest
            for manifest in full_candidates["voice_assistant"]
            if manifest.manifest_id in {"voice-assistant-cpu-large", "voice-assistant-npu-large"}
        ]
    }
    large_rag_candidates = {
        "multimodal_rag": [
            manifest
            for manifest in full_candidates["multimodal_rag"]
            if manifest.manifest_id in {"multimodal-rag-large", "multimodal-rag-mixed-cpu"}
        ]
    }
    return (
        StreamPolicy(
            policy_id="scheduler_support_cache_aware",
            selection_mode="scheduler",
            candidate_manifests=bounded_candidates,
            cache_aware=True,
            description="Support-aware scheduler using bounded-quality candidates and warm-state tracking.",
        ),
        StreamPolicy(
            policy_id="scheduler_support_warmset_preload",
            selection_mode="scheduler",
            candidate_manifests=bounded_candidates,
            cache_aware=True,
            metadata={"execute_preloads": True},
            description=(
                "Support-aware scheduler with warm-state tracking and explicit serialized preload "
                "execution for predicted next-use stages."
            ),
        ),
        StreamPolicy(
            policy_id="scheduler_support_warmset_budgeted",
            selection_mode="scheduler",
            candidate_manifests=bounded_candidates,
            cache_aware=True,
            metadata={
                "execute_preloads": True,
                "preload_cost_threshold_ratio": 0.5,
                "preload_min_warm_value_ms": 500.0,
            },
            description=(
                "Support-aware scheduler with warm-state tracking and explicit preload gating; "
                "serialized preloads execute only when predicted warm benefit clears a strict cost budget."
            ),
        ),
        StreamPolicy(
            policy_id="scheduler_support_cache_oblivious",
            selection_mode="scheduler",
            candidate_manifests=bounded_candidates,
            cache_aware=False,
            description="Same bounded candidate set, but hot-stage state is ignored between requests.",
        ),
        StreamPolicy(
            policy_id="scheduler_support_oblivious",
            selection_mode="scheduler",
            candidate_manifests=full_candidates,
            cache_aware=True,
            description="Scheduler sees the broader candidate set, including quality-excluded manifests.",
        ),
        StreamPolicy(
            policy_id="static_isolated_best",
            selection_mode="static",
            candidate_manifests=bounded_candidates,
            cache_aware=True,
            static_manifest_ids={
                "vlm_one_shot": "vlm-one-shot-cpu-small",
                "voice_assistant": "voice-assistant-hybrid-small",
                "multimodal_rag": "multimodal-rag-mixed-cpu",
            },
            description="Fixed baseline using the current isolated-workload winners.",
        ),
        StreamPolicy(
            policy_id="scheduler_gemma1b_large_voice_only",
            selection_mode="scheduler",
            candidate_manifests=large_voice_candidates,
            cache_aware=True,
            description=(
                "Focused large-model voice probe: scheduler chooses only between the Gemma1B CPU and "
                "Gemma1B NPU response lanes."
            ),
        ),
        StreamPolicy(
            policy_id="scheduler_gemma1b_large_rag_probe",
            selection_mode="scheduler",
            candidate_manifests=large_rag_candidates,
            cache_aware=True,
            description=(
                "Focused large-model RAG probe: scheduler compares the large Gemma1B response lane "
                "against the retained mixed-CPU RAG winner."
            ),
        ),
        StreamPolicy(
            policy_id="static_retained_voice",
            selection_mode="static",
            candidate_manifests=build_live_scheduler_candidate_manifests(),
            cache_aware=True,
            static_manifest_ids={"voice_assistant": "voice-assistant-hybrid-small"},
            description="Current retained voice winner.",
        ),
        StreamPolicy(
            policy_id="static_retained_rag",
            selection_mode="static",
            candidate_manifests=build_live_scheduler_candidate_manifests(),
            cache_aware=True,
            static_manifest_ids={"multimodal_rag": "multimodal-rag-mixed-cpu"},
            description="Current retained RAG winner.",
        ),
        StreamPolicy(
            policy_id="static_large_gemma1b_npu",
            selection_mode="static",
            candidate_manifests=full_candidates,
            cache_aware=True,
            static_manifest_ids={"voice_assistant": "voice-assistant-npu-large"},
            description="Large Gemma1B NPU voice lane probe.",
        ),
        StreamPolicy(
            policy_id="static_large_gemma1b_cpu",
            selection_mode="static",
            candidate_manifests=full_candidates,
            cache_aware=True,
            static_manifest_ids={"voice_assistant": "voice-assistant-cpu-large"},
            description="Large Gemma1B CPU voice lane probe.",
        ),
        StreamPolicy(
            policy_id="static_large_gemma1b_rag",
            selection_mode="static",
            candidate_manifests=full_candidates,
            cache_aware=True,
            static_manifest_ids={"multimodal_rag": "multimodal-rag-large"},
            description="Large Gemma1B multimodal RAG lane probe.",
        ),
        StreamPolicy(
            policy_id="static_large_npu_mix",
            selection_mode="static",
            candidate_manifests=full_candidates,
            cache_aware=True,
            static_manifest_ids={
                "vlm_one_shot": "vlm-one-shot-npu-small",
                "voice_assistant": "voice-assistant-npu-large",
                "multimodal_rag": "multimodal-rag-large",
            },
            description="Fixed large-model NPU-heavy mix using Gemma1B-backed voice and RAG paths.",
        ),
        StreamPolicy(
            policy_id="static_large_cpu_mix",
            selection_mode="static",
            candidate_manifests=full_candidates,
            cache_aware=True,
            static_manifest_ids={
                "vlm_one_shot": "vlm-one-shot-cpu-small",
                "voice_assistant": "voice-assistant-cpu-large",
                "multimodal_rag": "multimodal-rag-cpu",
            },
            description="Fixed CPU-heavy large-model mix using Gemma1B CPU for repeated assistant turns.",
        ),
    )


def build_policy_family(family: str) -> tuple[StreamPolicy, ...]:
    policies = {policy.policy_id: policy for policy in build_default_stream_policies()}
    families: dict[str, tuple[str, ...]] = {
        "baseline_core": (
            "scheduler_support_cache_aware",
            "scheduler_support_cache_oblivious",
            "static_isolated_best",
        ),
        "mixed_sparse_search": (
            "scheduler_support_cache_aware",
            "scheduler_support_cache_oblivious",
            "scheduler_support_oblivious",
            "static_isolated_best",
        ),
        "mixed_large_static_search": (
            "scheduler_support_cache_aware",
            "scheduler_support_cache_oblivious",
            "static_isolated_best",
            "static_large_npu_mix",
            "static_large_cpu_mix",
        ),
        "rag_sparse_search": (
            "scheduler_support_cache_aware",
            "scheduler_support_cache_oblivious",
            "static_isolated_best",
        ),
        "voice_diagnostic_only": (
            "scheduler_support_cache_aware",
            "scheduler_support_cache_oblivious",
            "scheduler_support_warmset_budgeted",
            "scheduler_support_warmset_preload",
            "static_isolated_best",
        ),
        "gemma1b_large_voice_probe": (
            "scheduler_gemma1b_large_voice_only",
            "static_retained_voice",
            "static_large_gemma1b_npu",
            "static_large_gemma1b_cpu",
        ),
        "gemma1b_large_rag_probe": (
            "scheduler_gemma1b_large_rag_probe",
            "static_retained_rag",
            "static_large_gemma1b_rag",
        ),
    }
    if family not in families:
        raise ValueError(f"Unknown policy family: {family!r}")
    return tuple(policies[policy_id] for policy_id in families[family])


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--scenario",
        default="default",
        choices=(
            "default",
            "voice_repeat_hot",
            "voice_reset_cold",
            "vlm_repeat_hot",
            "vlm_reset_cold",
            "rag_repeat_hot",
            "rag_reset_cold",
            "mixed_cache_pressure",
        ),
    )
    parser.add_argument("--live-image-path", type=Path)
    parser.add_argument("--app-apk-path", type=Path)
    parser.add_argument("--test-apk-path", type=Path)
    parser.add_argument("--repeat-count", type=int, default=1)
    parser.add_argument("--cooldown-seconds", type=float, default=0.0)
    parser.add_argument("--policy-family", type=str)
    parser.add_argument(
        "--no-measure-step-oracle",
        action="store_true",
        help="Skip measuring all candidate manifests at each stream step.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    runner = (
        run_live_scheduler_stream_holdout if args.repeat_count > 1 else evaluate_live_scheduler_stream
    )
    policies = build_policy_family(args.policy_family) if args.policy_family else build_default_stream_policies()
    runner_kwargs = {
        "stream_requests": build_stream_requests(args.scenario),
        "policies": policies,
        "output_dir": args.output_dir,
        "image_host_path": args.live_image_path,
        "app_apk_path": args.app_apk_path,
        "test_apk_path": args.test_apk_path,
        "measure_step_oracle": not args.no_measure_step_oracle,
    }
    if args.repeat_count > 1:
        runner_kwargs["repeat_count"] = args.repeat_count
        runner_kwargs["cooldown_seconds"] = args.cooldown_seconds
    runner(**runner_kwargs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
