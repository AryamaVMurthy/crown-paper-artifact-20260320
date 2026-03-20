"""Repo-seeded evidence backend for bounded autoresearch loops."""

from __future__ import annotations

from dataclasses import dataclass
import re

from .autoresearch import LoopOutput


EVIDENCE_ID_RE = re.compile(r"evidence:([A-Za-z0-9_.-]+)")


@dataclass(frozen=True)
class EvidenceItem:
    evidence_id: str
    category: str
    summary: str
    metric: float | None = None


def _normalize_backend_matrix(context: dict[str, object]) -> list[EvidenceItem]:
    matrix = context.get("backend_matrix", {})
    if not isinstance(matrix, dict):
        return []
    items: list[EvidenceItem] = []
    for model_name, statuses in matrix.items():
        if not isinstance(statuses, dict):
            continue
        failing = [backend for backend, status in statuses.items() if "FAIL" in str(status) or "BLOCKED" in str(status)]
        if not failing:
            continue
        items.append(
            EvidenceItem(
                evidence_id=f"backend.{model_name}",
                category="support_gap",
                summary=f"{model_name} is still unsupported on: {', '.join(sorted(failing))}.",
            )
        )
    return items


def _build_evidence_items(context: dict[str, object]) -> list[EvidenceItem]:
    items: list[EvidenceItem] = []
    experiment_results = context.get("experiment_results", {})
    if isinstance(experiment_results, dict):
        for finding in experiment_results.get("measured_findings", []):
            if not isinstance(finding, dict):
                continue
            items.append(
                EvidenceItem(
                    evidence_id=str(finding.get("finding_id", "finding.unknown")),
                    category=str(finding.get("category", "finding")),
                    summary=str(finding.get("summary", "")),
                    metric=float(finding["metric"]) if finding.get("metric") is not None else None,
                )
            )
        for observation in experiment_results.get("fastvlm_variant_observations", []):
            if not isinstance(observation, dict):
                continue
            variant_id = str(observation.get("variant_id", "fastvlm.variant.unknown"))
            ttft_ms = observation.get("ttft_ms")
            accuracy = observation.get("accuracy")
            if ttft_ms is not None:
                items.append(
                    EvidenceItem(
                        evidence_id=f"variant_ttft.{variant_id}",
                        category="variant_observation",
                        summary=f"{variant_id} observed TTFT is {float(ttft_ms):.3f} ms.",
                        metric=float(ttft_ms),
                    )
                )
            if accuracy is not None:
                items.append(
                    EvidenceItem(
                        evidence_id=f"variant_accuracy.{variant_id}",
                        category="variant_quality",
                        summary=f"{variant_id} observed accuracy is {float(accuracy):.4f}.",
                        metric=float(accuracy),
                    )
                )
        gqa_accuracy_by_variant = experiment_results.get("gqa_accuracy_by_variant", {})
        if isinstance(gqa_accuracy_by_variant, dict):
            for variant_id, payload in gqa_accuracy_by_variant.items():
                if not isinstance(payload, dict):
                    continue
                accuracy = payload.get("accuracy")
                sample_count = payload.get("sample_count")
                if accuracy is None:
                    continue
                items.append(
                    EvidenceItem(
                        evidence_id=f"gqa_accuracy.{variant_id}",
                        category="variant_quality",
                        summary=(
                            f"{variant_id} exact-match GQA accuracy is {float(accuracy):.4f} "
                            f"over {int(sample_count) if sample_count is not None else 'unknown'} samples."
                        ),
                        metric=float(accuracy),
                    )
                )
        for comparison in experiment_results.get("workload_comparisons", []):
            if not isinstance(comparison, dict):
                continue
            items.append(
                EvidenceItem(
                    evidence_id=str(comparison.get("workload_id", "workload.unknown")),
                    category="workload_comparison",
                    summary=(
                        f"{comparison.get('workload_id')} baseline {comparison.get('baseline_label')} "
                        f"to {comparison.get('candidate_label')} speedup "
                        f"{comparison.get('latency_speedup'):.3f}x."
                    ),
                    metric=float(comparison["latency_speedup"]),
                )
            )
        for scenario in experiment_results.get("robustness_scenarios", []):
            if not isinstance(scenario, dict):
                continue
            scenario_id = str(scenario.get("scenario_id", "scenario.unknown"))
            for decision in scenario.get("decisions", []):
                if not isinstance(decision, dict):
                    continue
                workload_id = str(decision.get("workload_id", "workload.unknown"))
                selected_manifest_id = str(
                    decision.get("selected_manifest_id", "manifest.unknown")
                )
                latency_ms = decision.get("latency_ms")
                score = decision.get("score")
                items.append(
                    EvidenceItem(
                        evidence_id=f"robustness.{scenario_id}.{workload_id}",
                        category="robustness",
                        summary=(
                            f"Under {scenario_id}, {workload_id} selects {selected_manifest_id} "
                            f"at {float(latency_ms):.4f} ms."
                        )
                        if latency_ms is not None
                        else (
                            f"Under {scenario_id}, {workload_id} selects {selected_manifest_id}."
                        ),
                        metric=float(score) if score is not None else None,
                    )
                )
    items.extend(_normalize_backend_matrix(context))
    for open_problem in context.get("open_problems", []):
        items.append(
            EvidenceItem(
                evidence_id=f"problem.{open_problem}",
                category="open_problem",
                summary=f"Open problem remains: {open_problem}.",
            )
        )
    simulator_error_report = context.get("simulator_error_report", {})
    if isinstance(simulator_error_report, dict) and simulator_error_report.get("status"):
        items.append(
            EvidenceItem(
                evidence_id="simulator.error_status",
                category="simulator",
                summary=(
                    f"Simulator calibration status: {simulator_error_report.get('status')} "
                    f"because {simulator_error_report.get('blocking_reason', 'no blocking reason recorded')}."
                ),
            )
        )
    if not items:
        items.append(
            EvidenceItem(
                evidence_id="fallback.no_evidence",
                category="fallback",
                summary="No measured evidence items were provided to the autoresearch backend.",
            )
        )
    return items


def _used_evidence_ids(prior_loops: list[dict[str, object]]) -> set[str]:
    used: set[str] = set()
    for loop in prior_loops:
        if not isinstance(loop, dict):
            continue
        output = loop.get("output", {})
        if not isinstance(output, dict):
            continue
        for field in ("idea", "implementation_delta", "experiment"):
            match = EVIDENCE_ID_RE.search(str(output.get(field, "")))
            if match is not None:
                used.add(match.group(1))
    return used


def generate_loop_output(
    *,
    role: str,
    context: dict[str, object],
    loop_index: int,
    prior_loops: list[dict[str, object]],
) -> LoopOutput:
    evidence_items = _build_evidence_items(context)
    selected = evidence_items[(loop_index - 1) % len(evidence_items)]
    used_ids = _used_evidence_ids(prior_loops)
    changed_metrics = selected.evidence_id not in used_ids and selected.category != "fallback"

    if role == "novelty_critic":
        critique = (
            f"The paper claim must stay anchored to measured evidence. {selected.summary}"
        )
        idea = (
            f"evidence:{selected.evidence_id} Tighten the novelty statement around measured support-aware control, "
            "not around unsupported GPU claims."
        )
        experiment = (
            f"evidence:{selected.evidence_id} Re-run the decisive comparison that best supports this claim and keep "
            "the unsupported backends explicit."
        )
        implementation_delta = (
            f"evidence:{selected.evidence_id} Update the abstract/contribution text to cite this evidence item directly."
        )
        decision = "tighten_claim"
    elif role == "bottleneck_finder":
        critique = f"The dominant current bottleneck is: {selected.summary}"
        idea = (
            f"evidence:{selected.evidence_id} Rank this issue above lower-leverage tuning until its artifact path is closed."
        )
        experiment = (
            f"evidence:{selected.evidence_id} Collect one bounded measurement that isolates this bottleneck from the rest of the pipeline."
        )
        implementation_delta = (
            f"evidence:{selected.evidence_id} Promote this bottleneck into the top-level open-problems report ordering."
        )
        decision = "prioritize_bottleneck"
    elif role == "experiment_designer":
        critique = f"The next decisive experiment should target: {selected.summary}"
        idea = (
            f"evidence:{selected.evidence_id} Use a matched before/after manifest pair so the comparison is defensible."
        )
        experiment = (
            f"evidence:{selected.evidence_id} Run the minimal experiment that can falsify the expected speedup or quality claim."
        )
        implementation_delta = (
            f"evidence:{selected.evidence_id} Add this experiment to the measured bundle report as a required next run."
        )
        decision = "accept"
    elif role == "simulator_improver":
        critique = (
            f"The simulator remains limited by evidence coverage. {selected.summary}"
        )
        idea = (
            f"evidence:{selected.evidence_id} Add more repeated variant sweeps before tuning the simulator model family."
        )
        experiment = (
            f"evidence:{selected.evidence_id} Collect at least one holdout-calibration sweep for the stage family implicated by this evidence."
        )
        implementation_delta = (
            f"evidence:{selected.evidence_id} Keep simulator error status explicit until holdout data exists."
        )
        decision = "collect_holdout"
    elif role == "integration_planner":
        critique = f"Integrate only one change at a time. Current anchor: {selected.summary}"
        idea = (
            f"evidence:{selected.evidence_id} Accept the next delta only if it improves the measured bundle or closes a named blocker."
        )
        experiment = (
            f"evidence:{selected.evidence_id} Validate the integration with the same artifact path that produced this evidence."
        )
        implementation_delta = (
            f"evidence:{selected.evidence_id} Wire this evidence item into the canonical bundle instead of creating a parallel report."
        )
        decision = "accept"
    else:
        critique = f"The paper narrative must not outrun the artifacts. {selected.summary}"
        idea = (
            f"evidence:{selected.evidence_id} Draft the evaluation story around measured speedups and explicit unsupported lanes."
        )
        experiment = (
            f"evidence:{selected.evidence_id} Cite the strongest corroborating artifact in the paper outline and keep the caveat alongside it."
        )
        implementation_delta = (
            f"evidence:{selected.evidence_id} Update the paper bundle summary to reference this measured evidence item."
        )
        decision = "draft_update"

    return LoopOutput(
        critique=critique,
        idea=idea,
        experiment=experiment,
        implementation_delta=implementation_delta,
        decision=decision,
        changed_metrics=changed_metrics,
    )
