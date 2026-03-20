#!/usr/bin/env python3
"""Run a broader FastVLM GQA benchmark directly on the connected SM8750 device."""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from statistics import fmean


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import (  # noqa: E402
    _FASTVLM_DEVICE_IMAGE,
    _load_gqa_answer_matcher,
    _run_fastvlm_npu,
    DEFAULT_GQA_IMAGES_DIR,
    DEFAULT_GQA_QUESTIONS_JSON,
)
from run_fastvlm_litert_gqa_eval import load_gqa_questions  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--sample-n", type=int, default=50)
    parser.add_argument("--sample-ids", type=str, default="")
    parser.add_argument("--minimum-accuracy", type=float, default=0.55)
    return parser.parse_args()


def load_dataset_samples() -> list[dict[str, object]]:
    samples = load_gqa_questions(DEFAULT_GQA_QUESTIONS_JSON)
    dataset_rows: list[dict[str, object]] = []
    for sample in samples:
        image_path = DEFAULT_GQA_IMAGES_DIR / f"{sample.image_id}.jpg"
        if not image_path.is_file():
            raise FileNotFoundError(
                f"Missing GQA image for sample_id={sample.question_id}: {image_path}"
            )
        dataset_rows.append(
            {
                "sample_id": sample.question_id,
                "image_id": sample.image_id,
                "question": sample.question,
                "answer": sample.answer,
                "image_path": image_path,
            }
        )
    return dataset_rows


def parse_sample_ids(raw: str) -> list[str] | None:
    sample_ids = [item.strip() for item in raw.split(",") if item.strip()]
    return sample_ids or None


def select_samples(
    samples: list[dict[str, object]],
    *,
    sample_n: int | None,
    sample_ids: list[str] | None,
) -> list[dict[str, object]]:
    if sample_ids:
        sample_by_id = {str(sample["sample_id"]): sample for sample in samples}
        selected: list[dict[str, object]] = []
        missing: list[str] = []
        for sample_id in sample_ids:
            sample = sample_by_id.get(sample_id)
            if sample is None:
                missing.append(sample_id)
            else:
                selected.append(sample)
        if missing:
            raise KeyError(f"Unknown GQA sample ids: {missing}")
        return selected
    if sample_n is None or sample_n <= 0:
        raise ValueError(f"--sample-n must be >= 1, got {sample_n}")
    return samples[:sample_n]


def build_summary(rows: list[dict[str, object]], minimum_accuracy: float) -> dict[str, object]:
    correct_count = sum(bool(row["correct"]) for row in rows)
    case_count = len(rows)
    accuracy = correct_count / case_count if case_count else 0.0
    latencies = [float(row["latency_ms"]) for row in rows]
    return {
        "status": "pass" if case_count > 0 and accuracy >= minimum_accuracy else "fail",
        "case_count": case_count,
        "correct_count": correct_count,
        "incorrect_count": case_count - correct_count,
        "accuracy": accuracy,
        "minimum_accuracy": minimum_accuracy,
        "latency_mean_ms": fmean(latencies) if latencies else 0.0,
        "latency_min_ms": min(latencies) if latencies else 0.0,
        "latency_max_ms": max(latencies) if latencies else 0.0,
    }


def write_report(output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]) -> None:
    payload = {
        "summary": summary,
        "rows": rows,
    }
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# FastVLM Live Device GQA Benchmark",
        "",
        f"- status: `{summary['status']}`",
        f"- case count: `{summary['case_count']}`",
        f"- correct count: `{summary['correct_count']}`",
        f"- incorrect count: `{summary['incorrect_count']}`",
        f"- accuracy: `{summary['accuracy']}`",
        f"- minimum accuracy: `{summary['minimum_accuracy']}`",
        f"- latency mean ms: `{summary['latency_mean_ms']}`",
        "",
        "## Cases",
        "",
    ]
    for row in rows:
        lines.append(
            f"- `{row['case_id']}`: correct=`{row['correct']}` "
            f"expected=`{row['expected_output']}` observed=`{row['observed_output']}` "
            f"latency_ms=`{row['latency_ms']}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    html_rows = []
    for row in rows:
        html_rows.append(
            "<tr>"
            f"<td><code>{html.escape(str(row['case_id']))}</code></td>"
            f"<td>{html.escape(str(row['correct']))}</td>"
            f"<td><code>{html.escape(str(row['expected_output']))}</code></td>"
            f"<td><code>{html.escape(str(row['observed_output']))}</code></td>"
            f"<td>{html.escape(str(row['latency_ms']))}</td>"
            "</tr>"
        )
    doc = "\n".join(
        [
            "<!doctype html>",
            "<html lang=\"en\">",
            "<head>",
            "<meta charset=\"utf-8\">",
            "<title>FastVLM Live Device GQA Benchmark</title>",
            "<style>body{font-family:sans-serif;margin:2rem;}table{border-collapse:collapse;width:100%;}th,td{border:1px solid #ccc;padding:0.4rem;text-align:left;}th{background:#f2f2f2;}</style>",
            "</head>",
            "<body>",
            "<h1>FastVLM Live Device GQA Benchmark</h1>",
            f"<p>Status: <strong>{html.escape(str(summary['status']))}</strong></p>",
            f"<p>Accuracy: <strong>{html.escape(str(summary['accuracy']))}</strong> (minimum {html.escape(str(summary['minimum_accuracy']))})</p>",
            "<table>",
            "<thead><tr><th>Case</th><th>Correct</th><th>Expected</th><th>Observed</th><th>Latency ms</th></tr></thead>",
            "<tbody>",
            *html_rows,
            "</tbody>",
            "</table>",
            "</body>",
            "</html>",
            "",
        ]
    )
    (output_dir / "report.html").write_text(doc, encoding="utf-8")


def main() -> int:
    parsed = parse_args()
    parsed.output_dir.mkdir(parents=True, exist_ok=True)
    (parsed.output_dir / "logs").mkdir(parents=True, exist_ok=True)

    samples = load_dataset_samples()
    selected = select_samples(
        samples,
        sample_n=parsed.sample_n,
        sample_ids=parse_sample_ids(parsed.sample_ids),
    )
    matcher_name, matcher = _load_gqa_answer_matcher()
    rows = []
    for sample in selected:
        question = str(sample["question"])
        expected = str(sample["answer"]).strip().lower()
        result = _run_fastvlm_npu(
            log_path=parsed.output_dir / "logs" / f"gqa_study_{sample['sample_id']}.log",
            image_host_path=Path(sample["image_path"]),
            prompt=(
                f"Question: {question} [image:{_FASTVLM_DEVICE_IMAGE}] "
                "Answer with one or two words only."
            ),
            max_output_tokens=6,
        )
        observed = (result.response_text or "").strip()
        rows.append(
            {
                "case_id": f"gqa_study.{sample['sample_id']}",
                "sample_id": str(sample["sample_id"]),
                "image_id": str(sample["image_id"]),
                "question": question,
                "expected_output": expected,
                "observed_output": observed,
                "correct": bool(matcher(observed, expected)),
                "latency_ms": float(result.latency_ms or 0.0),
                "backend": result.backend,
                "log_path": result.log_path,
            }
        )
    summary = build_summary(rows, parsed.minimum_accuracy)
    summary["matcher"] = matcher_name
    summary["sample_selection"] = {
        "sample_n": parsed.sample_n,
        "sample_ids": parse_sample_ids(parsed.sample_ids) or [],
    }
    write_report(parsed.output_dir, summary, rows)
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
