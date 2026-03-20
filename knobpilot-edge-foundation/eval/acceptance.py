"""Acceptance reporting for KnobPilot measured and end-to-end bundles."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
from typing import Any

from simulator.model import CalibrationSample
from simulator.verification import SimulatorVerificationReport


EXPECTED_STAGE_IDS = (
    "fastvlm.cpu",
    "fastvlm.npu",
    "gemma1b.cpu",
    "gemma1b.npu",
    "gemma270.cpu",
    "gemma270.npu",
    "embeddinggemma.cpu",
    "embeddinggemma.gpu",
    "whisper.cpu",
    "whisper.npu",
)

EXPECTED_FASTVLM_VARIANT_IDS = tuple(
    f"fastvlm.img512.tokens{budget}.frames1" for budget in (96, 128, 160, 192, 224, 256)
)
EXPECTED_WORKLOAD_IDS = ("vlm_one_shot", "voice_assistant", "multimodal_rag")
EXPECTED_BACKEND_MATRIX_MODELS = (
    "FastVLM-0.5B",
    "Gemma3-1B-IT",
    "gemma-3-270m-it",
    "embeddinggemma-300m retrieval",
    "Whisper Tiny STT",
)
EXPECTED_LIVE_STAGE_PROBE_IDS = (
    "fastvlm.npu",
    "gemma270.cpu",
    "gemma270.npu",
    "embeddinggemma.cpu",
    "embeddinggemma.gpu",
    "whisper.cpu",
    "whisper.npu",
)
EXPECTED_LIVE_QUALITY_CASE_IDS = (
    "vlm_one_shot.caption_mentions_man",
    "vlm_one_shot.caption_mentions_dog",
    "vlm_one_shot.caption_mentions_suit",
    "vlm_one_shot.caption_shirt_color",
    "voice_assistant.statement_ends_with_fella",
    "voice_assistant.contains_begin",
    "multimodal_rag.caption_mentions_man",
    "multimodal_rag.caption_mentions_dog",
    "multimodal_rag.vision_encoder_hardware",
)
EXPECTED_LIVE_GQA_SLICE_CASE_IDS = (
    "gqa.07429187",
    "gqa.10579961",
    "gqa.001017606",
    "gqa.11734253",
    "gqa.16648936",
)
EXPECTED_LIVE_GQA_STUDY_CASE_IDS = (
    "gqa_study.02112498",
    "gqa_study.14146980",
    "gqa_study.02497729",
    "gqa_study.07429187",
    "gqa_study.10579961",
    "gqa_study.06460482",
    "gqa_study.03993870",
    "gqa_study.16648936",
    "gqa_study.00803712",
    "gqa_study.02813110",
    "gqa_study.13326990",
    "gqa_study.001017606",
    "gqa_study.11734253",
    "gqa_study.14195512",
    "gqa_study.00581491",
    "gqa_study.07877676",
    "gqa_study.18396952",
    "gqa_study.12278875",
    "gqa_study.01109414",
    "gqa_study.12603227",
)
EXPECTED_LIVE_GQA_STUDY_MINIMUM_ACCURACY = 0.55


@dataclass(frozen=True)
class AcceptanceCheck:
    check_id: str
    status: str
    observed: Any
    expected: Any
    detail: str


@dataclass(frozen=True)
class AcceptanceReport:
    scope: str
    overall_status: str
    pass_count: int
    fail_count: int
    checks: tuple[AcceptanceCheck, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "scope": self.scope,
            "overall_status": self.overall_status,
            "pass_count": self.pass_count,
            "fail_count": self.fail_count,
            "checks": [asdict(check) for check in self.checks],
        }


def acceptance_report_from_dict(payload: dict[str, object]) -> AcceptanceReport:
    checks = tuple(
        AcceptanceCheck(
            check_id=str(item["check_id"]),
            status=str(item["status"]),
            observed=item.get("observed"),
            expected=item.get("expected"),
            detail=str(item["detail"]),
        )
        for item in payload.get("checks", [])
        if isinstance(item, dict)
    )
    return AcceptanceReport(
        scope=str(payload["scope"]),
        overall_status=str(payload["overall_status"]),
        pass_count=int(payload["pass_count"]),
        fail_count=int(payload["fail_count"]),
        checks=checks,
    )


def _build_check(
    *,
    check_id: str,
    passed: bool,
    observed: Any,
    expected: Any,
    detail: str,
) -> AcceptanceCheck:
    return AcceptanceCheck(
        check_id=check_id,
        status="pass" if passed else "fail",
        observed=observed,
        expected=expected,
        detail=detail,
    )


def build_measured_bundle_acceptance_report(
    *,
    calibration_samples: tuple[CalibrationSample, ...],
    backend_matrix: dict[str, dict[str, str]],
    experiment_results: dict[str, object],
    simulator_verification: SimulatorVerificationReport,
    scored_workloads: list[dict[str, object]],
    comparisons: list[dict[str, object]],
) -> AcceptanceReport:
    checks: list[AcceptanceCheck] = []

    stage_ids = sorted({sample.stage_id for sample in calibration_samples})
    expected_stage_ids = sorted(EXPECTED_STAGE_IDS)
    missing_stage_ids = sorted(set(expected_stage_ids) - set(stage_ids))
    checks.append(
        _build_check(
            check_id="stage_calibration_coverage",
            passed=not missing_stage_ids,
            observed=stage_ids,
            expected=expected_stage_ids,
            detail=(
                "All expected verified stage lanes must be present in calibration samples."
                if not missing_stage_ids
                else f"Missing calibration stage ids: {', '.join(missing_stage_ids)}"
            ),
        )
    )

    observed_variants = sorted(
        str(row["variant_id"])
        for row in experiment_results.get("fastvlm_variant_observations", [])
        if isinstance(row, dict) and "variant_id" in row
    )
    missing_variants = sorted(set(EXPECTED_FASTVLM_VARIANT_IDS) - set(observed_variants))
    checks.append(
        _build_check(
            check_id="fastvlm_variant_observation_coverage",
            passed=not missing_variants,
            observed=observed_variants,
            expected=list(EXPECTED_FASTVLM_VARIANT_IDS),
            detail=(
                "All expected FastVLM visual-token sweep variants are present."
                if not missing_variants
                else f"Missing FastVLM variant observations: {', '.join(missing_variants)}"
            ),
        )
    )

    checks.append(
        _build_check(
            check_id="backend_matrix_model_coverage",
            passed=set(EXPECTED_BACKEND_MATRIX_MODELS).issubset(set(backend_matrix)),
            observed=sorted(backend_matrix),
            expected=list(EXPECTED_BACKEND_MATRIX_MODELS),
            detail="The verified backend matrix includes every retained model family.",
        )
    )

    checks.append(
        _build_check(
            check_id="simulator_status_scope",
            passed=simulator_verification.status != "analytic_stage_backtest_only",
            observed=simulator_verification.status,
            expected="calibrated_variant_holdout_or_better",
            detail=(
                "The measured bundle must include variant holdout evidence, not only analytic stage backtests."
            ),
        )
    )

    checks.append(
        _build_check(
            check_id="simulator_stage_verification_rows",
            passed=len(simulator_verification.stage_results) >= len(EXPECTED_STAGE_IDS),
            observed=len(simulator_verification.stage_results),
            expected=len(EXPECTED_STAGE_IDS),
            detail="Stage verification rows cover all retained stage lanes.",
        )
    )

    variant_holdout_rows = sum(
        len(result.get("rows", [])) for result in simulator_verification.variant_holdout_results
    )
    checks.append(
        _build_check(
            check_id="simulator_variant_holdout_rows",
            passed=variant_holdout_rows >= len(EXPECTED_FASTVLM_VARIANT_IDS),
            observed=variant_holdout_rows,
            expected=len(EXPECTED_FASTVLM_VARIANT_IDS),
            detail="The simulator holdout includes the full current FastVLM variant sweep.",
        )
    )

    checks.append(
        _build_check(
            check_id="simulator_variant_best_match_rate",
            passed=simulator_verification.variant_best_match_rate == 1.0,
            observed=simulator_verification.variant_best_match_rate,
            expected=1.0,
            detail="The best predicted FastVLM variant matches the best observed variant.",
        )
    )
    checks.append(
        _build_check(
            check_id="simulator_variant_latency_mape",
            passed=simulator_verification.variant_latency_mape is not None
            and simulator_verification.variant_latency_mape <= 0.35,
            observed=simulator_verification.variant_latency_mape,
            expected="<= 0.35",
            detail="Leave-one-out FastVLM variant holdout stays within the current latency error budget.",
        )
    )
    checks.append(
        _build_check(
            check_id="simulator_variant_top3_recall",
            passed=simulator_verification.variant_top3_recall is not None
            and simulator_verification.variant_top3_recall >= 1.0,
            observed=simulator_verification.variant_top3_recall,
            expected=">= 1.0",
            detail="The calibrated holdout recovers the full observed FastVLM top-3 variant set.",
        )
    )

    scored_workload_ids = sorted(
        str(row["workload_id"]) for row in scored_workloads if "workload_id" in row
    )
    checks.append(
        _build_check(
            check_id="scored_workload_coverage",
            passed=set(scored_workload_ids) == set(EXPECTED_WORKLOAD_IDS),
            observed=scored_workload_ids,
            expected=list(EXPECTED_WORKLOAD_IDS),
            detail="All retained workloads have selected manifests and scores.",
        )
    )
    fully_calibrated_selected = [
        row
        for row in scored_workloads
        if isinstance(row, dict) and row.get("estimate", {}).get("fully_calibrated") is True
    ]
    checks.append(
        _build_check(
            check_id="selected_manifests_fully_calibrated",
            passed=len(fully_calibrated_selected) == len(scored_workloads),
            observed=len(fully_calibrated_selected),
            expected=len(scored_workloads),
            detail="Each selected workload manifest remains fully calibrated with no analytic-only stage fallback.",
        )
    )

    checks.append(
        _build_check(
            check_id="workload_comparison_coverage",
            passed=len(comparisons) == len(EXPECTED_WORKLOAD_IDS),
            observed=len(comparisons),
            expected=len(EXPECTED_WORKLOAD_IDS),
            detail="Each retained workload has a before/after comparison row.",
        )
    )

    positive_speedups = all(float(row["latency_speedup"]) > 0.0 for row in comparisons)
    zero_failures = all(
        int(row["baseline_failure_count"]) == 0 and int(row["candidate_failure_count"]) == 0
        for row in comparisons
    )
    checks.append(
        _build_check(
            check_id="workload_comparison_sanity",
            passed=positive_speedups and zero_failures,
            observed={
                "all_speedups_positive": positive_speedups,
                "all_failure_counts_zero": zero_failures,
            },
            expected={
                "all_speedups_positive": True,
                "all_failure_counts_zero": True,
            },
            detail="Workload comparisons keep positive speedup math and zero counted failures.",
        )
    )
    calibrated_comparisons = [
        row
        for row in comparisons
        if row.get("comparison_type") == "calibrated_stage_composed_from_measured_lanes"
        and row.get("evidence_sources")
    ]
    checks.append(
        _build_check(
            check_id="workload_comparison_evidence_binding",
            passed=len(calibrated_comparisons) == len(comparisons),
            observed=len(calibrated_comparisons),
            expected=len(comparisons),
            detail=(
                "Every retained workload comparison is composed from measured stage evidence and exposes its provenance sources."
            ),
        )
    )

    robustness_scenarios = experiment_results.get("robustness_scenarios", [])
    checks.append(
        _build_check(
            check_id="scheduler_robustness_scenarios",
            passed=isinstance(robustness_scenarios, list) and len(robustness_scenarios) >= 4,
            observed=len(robustness_scenarios) if isinstance(robustness_scenarios, list) else None,
            expected=4,
            detail="The measured bundle includes the four configured robustness scenarios.",
        )
    )

    pass_count = sum(check.status == "pass" for check in checks)
    fail_count = len(checks) - pass_count
    return AcceptanceReport(
        scope="measured_bundle",
        overall_status="pass" if fail_count == 0 else "fail",
        pass_count=pass_count,
        fail_count=fail_count,
        checks=tuple(checks),
    )


def build_end_to_end_acceptance_report(
    *,
    measured_report: AcceptanceReport,
    ledger: dict[str, object],
    interval_schedule: dict[str, object],
    device_execution_report: dict[str, object] | None = None,
    device_holdout_report: dict[str, object] | None = None,
) -> AcceptanceReport:
    checks = list(measured_report.checks)
    loops = list(ledger.get("loops", []))
    interval_loops = list(interval_schedule.get("loops", []))

    checks.append(
        _build_check(
            check_id="autoresearch_loop_budget",
            passed=len(loops) >= 25,
            observed=len(loops),
            expected=25,
            detail="The bounded autoresearch ledger preserves the requested minimum 25 loops.",
        )
    )
    checks.append(
        _build_check(
            check_id="autoresearch_measurement_required_budget",
            passed=sum(1 for loop in loops if loop.get("measurement_required")) == 0,
            observed=sum(1 for loop in loops if loop.get("measurement_required")),
            expected=0,
            detail="The current repo-seeded measured run stays evidence-backed for every bounded loop.",
        )
    )
    checks.append(
        _build_check(
            check_id="autoresearch_evidence_binding",
            passed=_count_non_evidence_bound_loops(loops) == 0,
            observed=_count_non_evidence_bound_loops(loops),
            expected=0,
            detail="Every non-paused autoresearch loop cites explicit evidence in idea, experiment, and implementation delta.",
        )
    )
    checks.append(
        _build_check(
            check_id="interval_schedule_loop_budget",
            passed=len(interval_loops) >= 25,
            observed=len(interval_loops),
            expected=25,
            detail="The 10-minute interval schedule preserves the requested minimum 25 loops.",
        )
    )
    checks.append(
        _build_check(
            check_id="interval_schedule_measurement_required_budget",
            passed=sum(1 for loop in interval_loops if loop.get("measurement_required")) == 0,
            observed=sum(1 for loop in interval_loops if loop.get("measurement_required")),
            expected=0,
            detail="The current interval schedule remains evidence-backed for every scheduled loop.",
        )
    )
    checks.append(
        _build_check(
            check_id="interval_schedule_evidence_binding",
            passed=_count_non_evidence_bound_loops(interval_loops) == 0,
            observed=_count_non_evidence_bound_loops(interval_loops),
            expected=0,
            detail="Every scheduled research loop cites explicit evidence in idea, experiment, and implementation delta.",
        )
    )
    interval_minutes = interval_schedule.get("interval_minutes")
    spacing_ok = _validate_interval_spacing(interval_loops, int(interval_minutes))
    checks.append(
        _build_check(
            check_id="interval_schedule_spacing",
            passed=spacing_ok,
            observed=int(interval_minutes),
            expected=int(interval_minutes),
            detail="Scheduled interval timestamps stay aligned to the configured minute spacing.",
        )
    )
    if device_execution_report is not None:
        workloads = [
            row for row in device_execution_report.get("workloads", []) if isinstance(row, dict)
        ]
        workload_ids = sorted(str(row.get("workload_id")) for row in workloads)
        checks.append(
            _build_check(
                check_id="live_device_workload_coverage",
                passed=set(workload_ids) == set(EXPECTED_WORKLOAD_IDS),
                observed=workload_ids,
                expected=list(EXPECTED_WORKLOAD_IDS),
                detail="Live device execution covers each retained workload once.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_workload_passes",
                passed=all(str(row.get("status")) == "pass" for row in workloads),
                observed=[str(row.get("status")) for row in workloads],
                expected=["pass"] * len(EXPECTED_WORKLOAD_IDS),
                detail="Every live workload execution finished successfully.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_workload_semantic_passes",
                passed=all(
                    bool(row.get("metadata", {}).get("semantic_pass"))
                    for row in workloads
                    if isinstance(row.get("metadata"), dict)
                ),
                observed=[
                    {
                        "workload_id": row.get("workload_id"),
                        "semantic_pass": row.get("metadata", {}).get("semantic_pass"),
                    }
                    for row in workloads
                ],
                expected="all workloads semantic_pass=true",
                detail="Every live workload report records a passing semantic validity check.",
            )
        )
        stage_probes = [
            row for row in device_execution_report.get("stage_probes", []) if isinstance(row, dict)
        ]
        stage_probe_ids = sorted(str(row.get("stage_id")) for row in stage_probes)
        checks.append(
            _build_check(
                check_id="live_device_stage_probe_coverage",
                passed=set(EXPECTED_LIVE_STAGE_PROBE_IDS).issubset(set(stage_probe_ids)),
                observed=stage_probe_ids,
                expected=list(EXPECTED_LIVE_STAGE_PROBE_IDS),
                detail="The live report includes the expected device stage probes.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_stage_probe_passes",
                passed=all(str(row.get("status")) == "pass" for row in stage_probes),
                observed=[str(row.get("status")) for row in stage_probes],
                expected=["pass"] * len(stage_probes),
                detail="Every live device stage probe finished successfully.",
            )
        )
        quality_suite = device_execution_report.get("quality_suite", {})
        quality_cases = [
            row for row in quality_suite.get("cases", []) if isinstance(row, dict)
        ] if isinstance(quality_suite, dict) else []
        quality_case_ids = sorted(str(row.get("case_id")) for row in quality_cases)
        checks.append(
            _build_check(
                check_id="live_device_quality_suite_coverage",
                passed=set(quality_case_ids) == set(EXPECTED_LIVE_QUALITY_CASE_IDS),
                observed=quality_case_ids,
                expected=list(EXPECTED_LIVE_QUALITY_CASE_IDS),
                detail="The live report includes the expected grounded quality-suite cases.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_quality_suite_passes",
                passed=all(str(row.get("status")) == "pass" for row in quality_cases)
                and bool(quality_cases),
                observed=[str(row.get("status")) for row in quality_cases],
                expected=["pass"] * len(EXPECTED_LIVE_QUALITY_CASE_IDS),
                detail="Every live quality-suite case finished successfully.",
            )
        )
        gqa_slice = device_execution_report.get("gqa_slice", {})
        gqa_cases = [
            row for row in gqa_slice.get("cases", []) if isinstance(row, dict)
        ] if isinstance(gqa_slice, dict) else []
        gqa_case_ids = sorted(str(row.get("case_id")) for row in gqa_cases)
        checks.append(
            _build_check(
                check_id="live_device_gqa_slice_coverage",
                passed=set(gqa_case_ids) == set(EXPECTED_LIVE_GQA_SLICE_CASE_IDS),
                observed=gqa_case_ids,
                expected=list(EXPECTED_LIVE_GQA_SLICE_CASE_IDS),
                detail="The live report includes the expected curated GQA slice cases.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_gqa_slice_passes",
                passed=all(str(row.get("status")) == "pass" for row in gqa_cases)
                and bool(gqa_cases),
                observed=[str(row.get("status")) for row in gqa_cases],
                expected=["pass"] * len(EXPECTED_LIVE_GQA_SLICE_CASE_IDS),
                detail="Every live GQA slice case finished successfully.",
            )
        )
        gqa_study = device_execution_report.get("gqa_study", {})
        gqa_study_cases = [
            row for row in gqa_study.get("cases", []) if isinstance(row, dict)
        ] if isinstance(gqa_study, dict) else []
        gqa_study_case_ids = sorted(str(row.get("case_id")) for row in gqa_study_cases)
        checks.append(
            _build_check(
                check_id="live_device_gqa_study_coverage",
                passed=set(gqa_study_case_ids) == set(EXPECTED_LIVE_GQA_STUDY_CASE_IDS),
                observed=gqa_study_case_ids,
                expected=list(EXPECTED_LIVE_GQA_STUDY_CASE_IDS),
                detail="The live report includes the expected broader GQA study cases.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_gqa_study_minimum_accuracy",
                passed=str(gqa_study.get("status")) == "pass"
                and float(gqa_study.get("accuracy", 0.0)) >= EXPECTED_LIVE_GQA_STUDY_MINIMUM_ACCURACY,
                observed={
                    "status": gqa_study.get("status"),
                    "accuracy": gqa_study.get("accuracy"),
                    "minimum_accuracy": gqa_study.get("minimum_accuracy"),
                },
                expected={
                    "status": "pass",
                    "accuracy": f">= {EXPECTED_LIVE_GQA_STUDY_MINIMUM_ACCURACY}",
                },
                detail="The broader live GQA study meets the measured minimum accuracy floor.",
            )
        )
    if device_holdout_report is not None:
        repeat_count = int(device_holdout_report.get("repeat_count", 0))
        runs = [row for row in device_holdout_report.get("runs", []) if isinstance(row, dict)]
        holdout_workloads = [
            row for row in device_holdout_report.get("workloads", []) if isinstance(row, dict)
        ]
        holdout_stage_probes = [
            row for row in device_holdout_report.get("stage_probes", []) if isinstance(row, dict)
        ]
        checks.append(
            _build_check(
                check_id="live_device_holdout_run_budget",
                passed=repeat_count >= 2,
                observed=repeat_count,
                expected=">= 2",
                detail="The repeated live-device holdout includes at least two sequential runs.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_holdout_run_passes",
                passed=all(str(row.get("status")) == "pass" for row in runs)
                and str(device_holdout_report.get("status")) == "pass",
                observed=[str(row.get("status")) for row in runs],
                expected=["pass"] * len(runs),
                detail="Every repeated live-device run finished successfully.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_holdout_workload_stability",
                passed=all(
                    bool(row.get("all_pass")) and bool(row.get("stable_output"))
                    for row in holdout_workloads
                ),
                observed=[
                    {
                        "workload_id": row.get("workload_id"),
                        "all_pass": row.get("all_pass"),
                        "stable_output": row.get("stable_output"),
                    }
                    for row in holdout_workloads
                ],
                expected="all workloads all_pass=true and stable_output=true",
                detail="Repeated live-device workload outputs remain stable across the holdout runs.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_holdout_workload_semantic_passes",
                passed=all(bool(row.get("all_semantic_pass")) for row in holdout_workloads),
                observed=[
                    {
                        "workload_id": row.get("workload_id"),
                        "all_semantic_pass": row.get("all_semantic_pass"),
                        "semantic_pass_count": row.get("semantic_pass_count"),
                    }
                    for row in holdout_workloads
                ],
                expected="all workloads all_semantic_pass=true",
                detail="Repeated live-device workload reports remain semantically valid across the holdout runs.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_holdout_stage_probe_stability",
                passed=all(
                    bool(row.get("all_pass")) and bool(row.get("stable_output"))
                    for row in holdout_stage_probes
                ),
                observed=[
                    {
                        "stage_id": row.get("stage_id"),
                        "all_pass": row.get("all_pass"),
                        "stable_output": row.get("stable_output"),
                    }
                    for row in holdout_stage_probes
                ],
                expected="all stage probes all_pass=true and stable_output=true",
                detail="Repeated live-device stage probes remain stable across the holdout runs.",
            )
        )
        quality_suite = device_holdout_report.get("quality_suite", {})
        quality_cases = [
            row for row in quality_suite.get("cases", []) if isinstance(row, dict)
        ] if isinstance(quality_suite, dict) else []
        checks.append(
            _build_check(
                check_id="live_device_holdout_quality_suite_stability",
                passed=all(
                    bool(row.get("all_pass")) and bool(row.get("stable_output"))
                    for row in quality_cases
                )
                and len(quality_cases) == len(EXPECTED_LIVE_QUALITY_CASE_IDS),
                observed=[
                    {
                        "case_id": row.get("case_id"),
                        "all_pass": row.get("all_pass"),
                        "stable_output": row.get("stable_output"),
                    }
                    for row in quality_cases
                ],
                expected="all quality cases all_pass=true and stable_output=true",
                detail="Repeated live-device quality-suite cases remain stable across the holdout runs.",
            )
        )
        gqa_slice = device_holdout_report.get("gqa_slice", {})
        gqa_cases = [
            row for row in gqa_slice.get("cases", []) if isinstance(row, dict)
        ] if isinstance(gqa_slice, dict) else []
        checks.append(
            _build_check(
                check_id="live_device_holdout_gqa_slice_stability",
                passed=all(
                    bool(row.get("all_pass")) and bool(row.get("stable_output"))
                    for row in gqa_cases
                )
                and len(gqa_cases) == len(EXPECTED_LIVE_GQA_SLICE_CASE_IDS),
                observed=[
                    {
                        "case_id": row.get("case_id"),
                        "all_pass": row.get("all_pass"),
                        "stable_output": row.get("stable_output"),
                    }
                    for row in gqa_cases
                ],
                expected="all GQA slice cases all_pass=true and stable_output=true",
                detail="Repeated live-device GQA slice cases remain stable across the holdout runs.",
            )
        )
        gqa_study = device_holdout_report.get("gqa_study", {})
        gqa_study_cases = [
            row for row in gqa_study.get("cases", []) if isinstance(row, dict)
        ] if isinstance(gqa_study, dict) else []
        gqa_study_runs = [
            row for row in gqa_study.get("runs", []) if isinstance(row, dict)
        ] if isinstance(gqa_study, dict) else []
        checks.append(
            _build_check(
                check_id="live_device_holdout_gqa_study_minimum_accuracy",
                passed=bool(gqa_study_runs)
                and str(gqa_study.get("status")) == "pass"
                and float(gqa_study.get("accuracy_min", 0.0)) >= EXPECTED_LIVE_GQA_STUDY_MINIMUM_ACCURACY,
                observed={
                    "status": gqa_study.get("status"),
                    "accuracy_min": gqa_study.get("accuracy_min"),
                    "accuracy_mean": gqa_study.get("accuracy_mean"),
                    "minimum_accuracy": gqa_study.get("minimum_accuracy"),
                },
                expected={
                    "status": "pass",
                    "accuracy_min": f">= {EXPECTED_LIVE_GQA_STUDY_MINIMUM_ACCURACY}",
                },
                detail="Repeated live-device GQA study runs stay above the measured minimum accuracy floor.",
            )
        )
        checks.append(
            _build_check(
                check_id="live_device_holdout_gqa_study_stability",
                passed=all(
                    bool(row.get("stable_output")) and bool(row.get("stable_correctness"))
                    for row in gqa_study_cases
                )
                and len(gqa_study_cases) == len(EXPECTED_LIVE_GQA_STUDY_CASE_IDS),
                observed=[
                    {
                        "case_id": row.get("case_id"),
                        "stable_output": row.get("stable_output"),
                        "stable_correctness": row.get("stable_correctness"),
                    }
                    for row in gqa_study_cases
                ],
                expected="all GQA study cases stable_output=true and stable_correctness=true",
                detail="Repeated live-device GQA study cases remain output-stable and correctness-stable across the holdout runs.",
            )
        )

    pass_count = sum(check.status == "pass" for check in checks)
    fail_count = len(checks) - pass_count
    return AcceptanceReport(
        scope="end_to_end",
        overall_status="pass" if fail_count == 0 else "fail",
        pass_count=pass_count,
        fail_count=fail_count,
        checks=tuple(checks),
    )


def write_acceptance_report(report: AcceptanceReport, output_dir: Path) -> None:
    (output_dir / "acceptance_report.json").write_text(
        json.dumps(report.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "acceptance_report.md").write_text(
        render_acceptance_markdown(report),
        encoding="utf-8",
    )
    (output_dir / "acceptance_report.html").write_text(
        render_acceptance_html(report),
        encoding="utf-8",
    )


def render_acceptance_markdown(report: AcceptanceReport) -> str:
    lines = [
        f"# KnobPilot {report.scope.replace('_', ' ').title()} Acceptance Report",
        "",
        f"- overall status: `{report.overall_status}`",
        f"- pass count: `{report.pass_count}`",
        f"- fail count: `{report.fail_count}`",
        "",
        "## Checks",
        "",
    ]
    for check in report.checks:
        lines.extend(
            [
                f"### {check.check_id}",
                "",
                f"- status: `{check.status}`",
                f"- expected: `{check.expected}`",
                f"- observed: `{check.observed}`",
                f"- detail: {check.detail}",
                "",
            ]
        )
    return "\n".join(lines)


def render_acceptance_html(report: AcceptanceReport) -> str:
    rows = []
    for check in report.checks:
        rows.append(
            "      <tr>"
            f"<td><code>{check.check_id}</code></td>"
            f"<td>{check.status}</td>"
            f"<td><code>{json.dumps(check.expected, sort_keys=True)}</code></td>"
            f"<td><code>{json.dumps(check.observed, sort_keys=True)}</code></td>"
            f"<td>{check.detail}</td>"
            "</tr>"
        )
    return "\n".join(
        [
            "<!doctype html>",
            "<html lang=\"en\">",
            "<head>",
            "  <meta charset=\"utf-8\">",
            f"  <title>KnobPilot {report.scope} acceptance</title>",
            "  <style>",
            "    body { font-family: sans-serif; margin: 2rem; line-height: 1.4; }",
            "    table { border-collapse: collapse; width: 100%; }",
            "    th, td { border: 1px solid #ccc; padding: 0.5rem; text-align: left; vertical-align: top; }",
            "    th { background: #f2f2f2; }",
            "    code { background: #f7f7f7; padding: 0.1rem 0.25rem; }",
            "  </style>",
            "</head>",
            "<body>",
            f"  <h1>KnobPilot {report.scope.replace('_', ' ').title()} Acceptance Report</h1>",
            f"  <p>Overall status: <strong>{report.overall_status}</strong></p>",
            f"  <p>Pass count: <strong>{report.pass_count}</strong> | Fail count: <strong>{report.fail_count}</strong></p>",
            "  <table>",
            "    <thead><tr><th>Check</th><th>Status</th><th>Expected</th><th>Observed</th><th>Detail</th></tr></thead>",
            "    <tbody>",
            *rows,
            "    </tbody>",
            "  </table>",
            "</body>",
            "</html>",
            "",
        ]
    )


def _count_non_evidence_bound_loops(loops: list[dict[str, object]]) -> int:
    count = 0
    for loop in loops:
        if loop.get("measurement_required"):
            continue
        output = loop.get("output", {})
        if not isinstance(output, dict):
            count += 1
            continue
        required_fields = ("idea", "experiment", "implementation_delta")
        if not all(str(output.get(field, "")).startswith("evidence:") for field in required_fields):
            count += 1
    return count


def _validate_interval_spacing(loops: list[dict[str, object]], interval_minutes: int) -> bool:
    previous_timestamp: datetime | None = None
    for loop in loops:
        timestamp = loop.get("scheduled_at")
        if not isinstance(timestamp, str):
            return False
        current = datetime.fromisoformat(timestamp)
        if previous_timestamp is not None:
            spacing_minutes = (current - previous_timestamp).total_seconds() / 60.0
            if abs(spacing_minutes - interval_minutes) > 1e-6:
                return False
        previous_timestamp = current
    return True
