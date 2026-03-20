"""Measured artifact ingestion for the KnobPilot-Edge control plane."""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
from pathlib import Path

from simulator.model import CalibrationSample


@dataclass(frozen=True)
class RepoMeasuredContext:
    calibration_samples: tuple[CalibrationSample, ...]
    backend_matrix: dict[str, dict[str, str]]
    experiment_results: dict[str, object]
    simulator_error_report: dict[str, object]
    open_problems: tuple[str, ...]


def _read_text(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Missing required measured artifact: {path}")
    return path.read_text(encoding="utf-8")


def _extract_markdown_section(text: str, heading: str) -> str:
    pattern = re.compile(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^##\s|^###\s|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if match is None:
        raise ValueError(f"Heading {heading!r} not found in measured report")
    return match.group("body")


def _extract_number(
    text: str,
    pattern: str,
    *,
    label: str,
    required: bool = True,
) -> float | None:
    match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if match is None:
        if required:
            raise ValueError(f"Missing metric {label!r} using pattern {pattern!r}")
        return None
    return float(match.group(1).replace(",", ""))


def parse_verified_backend_matrix(path: Path) -> dict[str, dict[str, str]]:
    text = _read_text(path)
    matrix: dict[str, dict[str, str]] = {}
    for raw_line in text.splitlines():
        if not raw_line.startswith("| "):
            continue
        parts = [part.strip() for part in raw_line.strip().strip("|").split("|")]
        if len(parts) < 4:
            continue
        if parts[0] in {"Model / pipeline", "---"}:
            continue
        model = parts[0].replace("`", "").strip()
        matrix[model] = {
            "cpu": parts[1],
            "gpu": parts[2],
            "npu": parts[3],
        }
    if not matrix:
        raise ValueError(f"Failed to parse backend matrix from {path}")
    return matrix


def parse_litert_status_report(path: Path) -> list[CalibrationSample]:
    text = _read_text(path)

    fastvlm_section = _extract_markdown_section(text, "### FastVLM-0.5B")
    gemma1b_section = _extract_markdown_section(text, "### Gemma3-1B-IT")
    embedding_section = _extract_markdown_section(text, "### EmbeddingGemma Retrieval")
    gemma270_section = _extract_markdown_section(text, "### Small SLM `gemma-3-270m-it`")

    samples = [
        CalibrationSample(
            stage_id="fastvlm.cpu",
            backend="cpu",
            latency_ms=_extract_number(
                fastvlm_section,
                r"- CPU pass:.*?host wall time: `([0-9.]+) s`",
                label="fastvlm.cpu host wall time",
            )
            * 1000.0,
            peak_memory_mb=_extract_number(
                fastvlm_section,
                r"- CPU pass:.*?peak private footprint: `([0-9.]+) MB`",
                label="fastvlm.cpu peak private footprint",
            ),
            source=str(path),
        ),
        CalibrationSample(
            stage_id="fastvlm.npu",
            backend="npu",
            latency_ms=(
                _extract_number(
                    fastvlm_section,
                    r"- NPU pass:.*?prefill latency: `([0-9.]+) us`",
                    label="fastvlm.npu prefill latency",
                )
                + _extract_number(
                    fastvlm_section,
                    r"- NPU pass:.*?decode latency: `([0-9.]+) us`",
                    label="fastvlm.npu decode latency",
                )
            )
            / 1000.0,
            source=str(path),
        ),
        CalibrationSample(
            stage_id="gemma1b.cpu",
            backend="cpu",
            latency_ms=(
                _extract_number(
                    gemma1b_section,
                    r"- CPU pass:.*?prefill: `([0-9.]+) ms`",
                    label="gemma1b.cpu prefill latency",
                )
                + _extract_number(
                    gemma1b_section,
                    r"- CPU pass:.*?decode: `([0-9.]+) ms`",
                    label="gemma1b.cpu decode latency",
                )
            ),
            peak_memory_mb=_extract_number(
                gemma1b_section,
                r"- CPU pass:.*?peak private footprint: `([0-9.]+) MB`",
                label="gemma1b.cpu peak private footprint",
            ),
            cold_load_penalty_ms=_extract_number(
                gemma1b_section,
                r"- CPU pass:.*?executor init: `([0-9.]+) ms`",
                label="gemma1b.cpu executor init",
            ),
            source=str(path),
        ),
        CalibrationSample(
            stage_id="gemma1b.npu",
            backend="npu",
            latency_ms=(
                _extract_number(
                    gemma1b_section,
                    r"- NPU hybrid pass:.*?prefill latency: `([0-9.]+) us`",
                    label="gemma1b.npu prefill latency",
                )
                + _extract_number(
                    gemma1b_section,
                    r"- NPU hybrid pass:.*?decode latency: `([0-9.]+) us`",
                    label="gemma1b.npu decode latency",
                )
            )
            / 1000.0,
            source=str(path),
        ),
        CalibrationSample(
            stage_id="embeddinggemma.cpu",
            backend="cpu",
            latency_ms=_extract_number(
                embedding_section,
                r"- CPU pass:.*?total: `([0-9.]+) ms`",
                label="embeddinggemma.cpu total latency",
            ),
            source=str(path),
        ),
        CalibrationSample(
            stage_id="embeddinggemma.gpu",
            backend="gpu",
            latency_ms=_extract_number(
                embedding_section,
                r"- GPU pass:.*?total: `([0-9.]+) ms`",
                label="embeddinggemma.gpu total latency",
            ),
            source=str(path),
        ),
        CalibrationSample(
            stage_id="gemma270.npu",
            backend="npu",
            latency_ms=(
                _extract_number(
                    gemma270_section,
                    r"- total prefill latency: `([0-9.]+) us`",
                    label="gemma270.npu prefill latency",
                )
                + _extract_number(
                    gemma270_section,
                    r"- total decode latency: `([0-9.]+) us`",
                    label="gemma270.npu decode latency",
                )
            )
            / 1000.0,
            source=str(path),
        ),
    ]
    return samples


def parse_whisper_logs(cpu_log_path: Path, npu_log_path: Path) -> list[CalibrationSample]:
    cpu_text = _read_text(cpu_log_path)
    npu_text = _read_text(npu_log_path)

    cpu_match = re.search(
        r"WhisperKitSttTest: backend=CPU_OPENAI_TINY_EN transcript='.*?' load_ms=([0-9.]+) init_ms=([0-9.]+) transcribe_ms=([0-9.]+)",
        cpu_text,
    )
    npu_match = re.search(
        r"WhisperKitSttTest: backend=NPU_QUALCOMM_TINY_EN transcript='.*?' load_ms=([0-9.]+) init_ms=([0-9.]+) transcribe_ms=([0-9.]+)",
        npu_text,
    )
    if cpu_match is None or npu_match is None:
        raise ValueError("Failed to parse WhisperKit strict device logs")

    return [
        CalibrationSample(
            stage_id="whisper.cpu",
            backend="cpu",
            latency_ms=float(cpu_match.group(3)),
            cold_load_penalty_ms=float(cpu_match.group(1)) + float(cpu_match.group(2)),
            source=str(cpu_log_path),
        ),
        CalibrationSample(
            stage_id="whisper.npu",
            backend="npu",
            latency_ms=float(npu_match.group(3)),
            cold_load_penalty_ms=float(npu_match.group(1)) + float(npu_match.group(2)),
            source=str(npu_log_path),
        ),
    ]


def _extract_event_timestamp_seconds(text: str, marker: str) -> float:
    match = re.search(
        rf"I0000 00:00:(\d+\.\d+)\s+\d+\s+{re.escape(marker)}",
        text,
    )
    if match is None:
        raise ValueError(f"Failed to locate timestamp for marker {marker!r}")
    return float(match.group(1))


def _extract_first_info_timestamp_seconds(text: str) -> float:
    match = re.search(r"I0000 00:00:(\d+\.\d+)\s+\d+\s+[^\n]+", text)
    if match is None:
        raise ValueError("Failed to locate the first info timestamp in log")
    return float(match.group(1))


def _extract_last_info_timestamp_seconds(text: str) -> float:
    matches = re.findall(r"I0000 00:00:(\d+\.\d+)\s+\d+\s+[^\n]+", text)
    if not matches:
        raise ValueError("Failed to locate any info timestamps in log")
    return float(matches[-1])


def parse_gemma270_cpu_log(path: Path) -> CalibrationSample:
    text = _read_text(path)
    first_timestamp = _extract_first_info_timestamp_seconds(text)
    prefill_start = _extract_event_timestamp_seconds(text, "session_basic.cc:777] RunPrefillAsync:")
    last_timestamp = _extract_last_info_timestamp_seconds(text)
    return CalibrationSample(
        stage_id="gemma270.cpu",
        backend="cpu",
        latency_ms=(last_timestamp - prefill_start) * 1000.0,
        cold_load_penalty_ms=(prefill_start - first_timestamp) * 1000.0,
        source=str(path),
    )


def parse_fastvlm_budget_report(path: Path) -> dict[str, float]:
    text = _read_text(path)
    rows: list[dict[str, float | int | str]] = []
    row_pattern = re.compile(
        r"^\| (?P<budget>\d+)\s+\| (?P<ttft>[0-9.]+) \| (?P<prefill>[0-9,]+)\s+\| (?P<prefill_tps>[0-9.]+) \| (?P<decode_tps>[0-9.]+) \|$",
        re.MULTILINE,
    )
    for match in row_pattern.finditer(text):
        budget = int(match.group("budget"))
        rows.append(
            {
                "variant_id": f"fastvlm.img512.tokens{budget}.frames1",
                "budget": budget,
                "ttft_ms": float(match.group("ttft")),
                "prefill_latency_us": float(match.group("prefill").replace(",", "")),
                "prefill_tps": float(match.group("prefill_tps")),
                "decode_tps": float(match.group("decode_tps")),
                "source": str(path),
            }
        )
    ttft_96 = _extract_number(
        text,
        r"\| 96\s+\|\s+([0-9.]+) \|",
        label="fastvlm budget 96 TTFT",
    )
    ttft_256 = _extract_number(
        text,
        r"\| 256 \| ([0-9.]+) \|",
        label="fastvlm budget 256 TTFT",
    )
    prefill_96 = _extract_number(
        text,
        r"\| 96\s+\|\s+[0-9.]+ \|\s+([0-9,]+)\s+\|",
        label="fastvlm budget 96 prefill latency",
    )
    prefill_256 = _extract_number(
        text,
        r"\| 256 \| [0-9.]+ \| ([0-9,]+) \|",
        label="fastvlm budget 256 prefill latency",
    )
    return {
        "budget_96_ttft_ms": ttft_96,
        "budget_256_ttft_ms": ttft_256,
        "budget_96_prefill_us": prefill_96,
        "budget_256_prefill_us": prefill_256,
        "budget_96_vs_256_ttft_speedup": ttft_256 / ttft_96,
        "variant_rows": rows,
    }


def parse_fastvlm_intelligent_pruning_report(path: Path) -> dict[str, object]:
    text = _read_text(path)
    budget_96_ttft = _extract_number(
        text,
        r"- budget `96`: TTFT `([0-9.]+) ms`",
        label="adaptive budget 96 TTFT",
    )
    budget_160_ttft = _extract_number(
        text,
        r"- budget `160`: median TTFT `([0-9.]+) ms`",
        label="adaptive budget 160 TTFT",
    )
    return {
        "adaptive_selected_budgets": ["160", "96", "160"],
        "adaptive_budget_96_ttft_ms": budget_96_ttft,
        "adaptive_budget_160_ttft_ms": budget_160_ttft,
        "adaptive_vs_160_ttft_speedup": budget_160_ttft / budget_96_ttft,
    }


def parse_fastvlm_gqa_report(path: Path) -> dict[str, float]:
    text = _read_text(path)
    budget_96_accuracy = _extract_number(
        text,
        r"- Budget `96`\n  - accuracy: `([0-9.]+)`",
        label="gqa budget 96 accuracy",
    )
    earlier_accuracy = _extract_number(
        text,
        r"- Budget `96`, earlier contract\n  - accuracy: `([0-9.]+)`",
        label="gqa earlier accuracy",
    )
    budget_96_ttft = _extract_number(
        text,
        r"- Budget `96`\n  - accuracy: `[0-9.]+`.*?  - mean TTFT: `([0-9.]+) s`",
        label="gqa budget 96 mean TTFT",
    )
    budget_256_ttft = _extract_number(
        text,
        r"- Budget `256`.*?  - mean TTFT: `([0-9.]+) s`",
        label="gqa budget 256 mean TTFT",
    )
    return {
        "gqa_accuracy_budget_96": budget_96_accuracy,
        "gqa_accuracy_earlier_contract": earlier_accuracy,
        "gqa_accuracy_delta": budget_96_accuracy - earlier_accuracy,
        "gqa_budget_96_ttft_ms": budget_96_ttft * 1000.0,
        "gqa_budget_256_ttft_ms": budget_256_ttft * 1000.0,
        "gqa_budget_96_vs_256_ttft_speedup": budget_256_ttft / budget_96_ttft,
        "gqa_accuracy_by_variant": {
            "fastvlm.img512.tokens96.frames1": {
                "accuracy": budget_96_accuracy,
                "sample_count": 500,
                "source": str(path),
            },
            "fastvlm.img512.tokens160.frames1": {
                "accuracy": 0.2885,
                "sample_count": 104,
                "source": str(path),
            },
            "fastvlm.img512.tokens256.frames1": {
                "accuracy": 0.32,
                "sample_count": 50,
                "source": str(path),
            },
        },
    }


def _extract_fastvlm_benchmark_latency_ms(text: str) -> float:
    match = re.search(
        r'VLM_EVENT\s+\{"ttft_sec":[0-9.]+,"turns":\[\{"decode_duration_ms":([0-9.]+),'
        r'.*?"prefill_duration_ms":([0-9.]+)',
        text,
        re.DOTALL,
    )
    if match is None:
        raise ValueError("Failed to extract FastVLM benchmark latency from live baseline log")
    decode_ms = float(match.group(1))
    prefill_ms = float(match.group(2))
    return decode_ms + prefill_ms


def parse_live_fastvlm_scheduler_baseline(report_path: Path) -> list[CalibrationSample]:
    payload = json.loads(_read_text(report_path))
    workloads = payload.get("workloads")
    if not isinstance(workloads, list) or not workloads:
        raise ValueError(f"Live scheduler baseline report is missing workloads: {report_path}")
    workload = workloads[0]
    workload_id = str(workload.get("workload_id"))
    if workload_id != "vlm_one_shot":
        raise ValueError(
            f"Expected vlm_one_shot live scheduler baseline report, got {workload_id!r}: {report_path}"
        )
    candidates = workload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError(f"Live scheduler baseline report has no candidates: {report_path}")

    samples: list[CalibrationSample] = []
    logs_root = report_path.parent / "logs" / workload_id
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        stage_ids = candidate.get("stage_ids")
        if not isinstance(stage_ids, list) or len(stage_ids) != 1:
            continue
        stage_id = str(stage_ids[0])
        if stage_id not in {"fastvlm.cpu", "fastvlm.npu"}:
            continue
        manifest_id = str(candidate["manifest_id"])
        backend = "cpu" if stage_id.endswith(".cpu") else "npu"
        measured_latency_ms = float(candidate["measured_latency_ms"])
        log_path = logs_root / manifest_id / f"{manifest_id}_fastvlm_{backend}.log"
        benchmark_latency_ms = _extract_fastvlm_benchmark_latency_ms(_read_text(log_path))
        samples.append(
            CalibrationSample(
                stage_id=stage_id,
                backend=backend,
                latency_ms=benchmark_latency_ms,
                cold_load_penalty_ms=max(0.0, measured_latency_ms - benchmark_latency_ms),
                source=f"{report_path}|{log_path}",
            )
        )
    if len(samples) != 2:
        raise ValueError(
            "Expected exactly two FastVLM live baseline samples (cpu and npu), "
            f"found {len(samples)} in {report_path}"
        )
    return samples


def parse_fastvlm_warm_state_report(report_path: Path) -> list[CalibrationSample]:
    payload = json.loads(_read_text(report_path))
    summary = payload.get("summary")
    if not isinstance(summary, dict):
        raise ValueError(f"Warm-state report is missing summary payload: {report_path}")
    manifests = summary.get("manifests")
    if not isinstance(manifests, dict) or not manifests:
        raise ValueError(f"Warm-state report is missing manifest summaries: {report_path}")

    manifest_to_stage = {
        "vlm-one-shot-cpu-small": ("fastvlm.cpu", "cpu"),
        "vlm-one-shot-npu-small": ("fastvlm.npu", "npu"),
    }
    samples: list[CalibrationSample] = []
    for manifest_id, stage_info in manifest_to_stage.items():
        manifest_summary = manifests.get(manifest_id)
        if not isinstance(manifest_summary, dict):
            raise ValueError(
                f"Warm-state report is missing manifest {manifest_id!r}: {report_path}"
            )
        stage_id, backend = stage_info
        samples.append(
            CalibrationSample(
                stage_id=stage_id,
                backend=backend,
                variant_id="fastvlm.img512.tokens96.frames1",
                measurement_kind="warm_stage_total_latency_ms",
                latency_ms=float(manifest_summary["warm_total_latency_ms"]),
                quality_score=1.0
                if bool(manifest_summary.get("semantic_pass_all_runs"))
                else 0.0,
                source=str(report_path),
            )
        )
    return samples


def _dedupe_calibration_samples(
    samples: list[CalibrationSample],
) -> tuple[CalibrationSample, ...]:
    ordered: dict[tuple[str, str, str, str], CalibrationSample] = {}
    for sample in samples:
        key = (
            sample.stage_id,
            sample.variant_id,
            sample.backend,
            sample.measurement_kind,
        )
        if key in ordered:
            del ordered[key]
        ordered[key] = sample
    return tuple(ordered.values())


def build_repo_measured_context(repo_root: Path) -> RepoMeasuredContext:
    docs_root = repo_root / "docs" / "reports"
    benchmarks_root = repo_root / "benchmarks"
    litert_status_path = docs_root / "litert_matrix_20260315_status_workspace.md"
    backend_matrix_path = docs_root / "verified_backend_matrix_20260315.md"
    whisper_cpu_log_path = benchmarks_root / "stt_matrix_20260315" / "logs" / "whisperkit_cpu_connected_strict_20260315.log"
    whisper_npu_log_path = benchmarks_root / "stt_matrix_20260315" / "logs" / "whisperkit_npu_connected_strict_20260315.log"
    gemma270_cpu_log_path = benchmarks_root / "litert_matrix_20260314" / "logs" / "gemma270_cpu_probe_20260315.log"
    budget_report_path = docs_root / "2026-03-08-fastvlm-budget-sweep.md"
    pruning_report_path = docs_root / "2026-03-08-fastvlm-intelligent-pruning.md"
    gqa_report_path = docs_root / "2026-03-09-fastvlm-gqa-short-answer-results.md"
    fastvlm_live_scheduler_report_path = (
        docs_root / "live_scheduler_baselines_vlm_20260316" / "report.json"
    )
    fastvlm_warm_state_report_path = (
        docs_root / "fastvlm_warm_state_study_20260316" / "report.json"
    )

    backend_matrix = parse_verified_backend_matrix(backend_matrix_path)
    fastvlm_warm_state_samples = parse_fastvlm_warm_state_report(fastvlm_warm_state_report_path)
    calibration_samples = _dedupe_calibration_samples(
        parse_litert_status_report(litert_status_path)
        + parse_whisper_logs(whisper_cpu_log_path, whisper_npu_log_path)
        + [parse_gemma270_cpu_log(gemma270_cpu_log_path)]
        + parse_live_fastvlm_scheduler_baseline(fastvlm_live_scheduler_report_path)
        + fastvlm_warm_state_samples
    )
    fastvlm_cpu_warm_sample = next(
        sample for sample in fastvlm_warm_state_samples if sample.stage_id == "fastvlm.cpu"
    )
    fastvlm_npu_warm_sample = next(
        sample for sample in fastvlm_warm_state_samples if sample.stage_id == "fastvlm.npu"
    )
    budget_metrics = parse_fastvlm_budget_report(budget_report_path)
    pruning_metrics = parse_fastvlm_intelligent_pruning_report(pruning_report_path)
    gqa_metrics = parse_fastvlm_gqa_report(gqa_report_path)
    fastvlm_variant_observations = [
        {
            **row,
            **gqa_metrics["gqa_accuracy_by_variant"].get(row["variant_id"], {}),
        }
        for row in budget_metrics["variant_rows"]
    ]
    calibration_samples = _dedupe_calibration_samples(
        list(calibration_samples)
        + [
            CalibrationSample(
                stage_id="fastvlm.npu",
                backend="npu",
                variant_id=str(observation["variant_id"]),
                measurement_kind="ttft_ms",
                latency_ms=float(observation["ttft_ms"]),
                quality_score=float(observation["accuracy"])
                if observation.get("accuracy") is not None
                else None,
                source=str(observation["source"]),
            )
            for observation in fastvlm_variant_observations
        ]
    )

    experiment_results = {
        **budget_metrics,
        **pruning_metrics,
        **gqa_metrics,
        "fastvlm_variant_observations": fastvlm_variant_observations,
        "measured_findings": [
            {
                "finding_id": "fastvlm_budget_96_ttft",
                "category": "latency",
                "summary": "FastVLM budget 96 materially reduces TTFT versus budget 256.",
                "metric": budget_metrics["budget_96_vs_256_ttft_speedup"],
                "source": str(budget_report_path),
            },
            {
                "finding_id": "fastvlm_adaptive_policy",
                "category": "controller",
                "summary": "Adaptive pruning picks the 96-token bucket when the prefill window dominates.",
                "metric": pruning_metrics["adaptive_vs_160_ttft_speedup"],
                "source": str(pruning_report_path),
            },
            {
                "finding_id": "fastvlm_gqa_contract",
                "category": "quality",
                "summary": "The constrained Answer: contract improves exact-match GQA accuracy over the earlier decode contract.",
                "metric": gqa_metrics["gqa_accuracy_delta"],
                "source": str(gqa_report_path),
            },
            {
                "finding_id": "fastvlm_warm_state_no_flip",
                "category": "cache_state",
                "summary": "Measured warm FastVLM NPU remains slower than the retained FastVLM CPU manifest, so a cache-aware scheduler must not assume a warm NPU win.",
                "metric": float(fastvlm_npu_warm_sample.latency_ms)
                / float(fastvlm_cpu_warm_sample.latency_ms),
                "source": str(fastvlm_warm_state_report_path),
            },
        ],
        "best_visual_ttft_speedup": budget_metrics["budget_96_vs_256_ttft_speedup"],
        "best_scheduler_gain": None,
    }
    simulator_error_report = {
        "status": "calibrated_variant_holdout_available",
        "calibration_sample_count": len(calibration_samples),
        "latency_mape": None,
        "memory_mape": None,
        "blocking_reason": (
            "The repo has repeated FastVLM variant observations for calibrated leave-one-out ranking checks, "
            "but not enough repeated measured end-to-end workload sweeps to claim full simulator holdout coverage."
        ),
    }
    open_problems = (
        "gpu_qualification",
        "simulator_holdout_coverage",
        "end_to_end_workload_measurement",
        "gemma1b_cpu_semantic_reliability",
        "embeddinggemma_npu_qualification",
    )
    return RepoMeasuredContext(
        calibration_samples=calibration_samples,
        backend_matrix=backend_matrix,
        experiment_results=experiment_results,
        simulator_error_report=simulator_error_report,
        open_problems=open_problems,
    )
