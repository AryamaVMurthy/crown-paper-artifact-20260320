"""Live device workload execution for the current verified SM8750 surface."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import fcntl
import importlib.util
import json
import os
import re
import shlex
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from executor.manifests import BenchmarkRunManifest

# ── Energy measurement primitives ──────────────────────────────────────────
import statistics as _statistics

_POWER_SYSFS_CMD = (
    "cat /sys/class/power_supply/battery/current_now "
    "&& cat /sys/class/power_supply/battery/voltage_now"
)
_IDLE_BASELINE: "tuple[float, float] | None" = None
_IDLE_BASELINE_CAPTURED: bool = False


def _read_power_sample() -> "tuple[float, float] | None":
    """Read (|current_uA|, voltage_uV) from device sysfs. Returns None on any failure."""
    try:
        result = subprocess.run(
            ["adb", "shell", _POWER_SYSFS_CMD],
            capture_output=True, text=True, timeout=5, check=False,
        )
        if result.returncode != 0:
            return None
        lines = result.stdout.strip().split()
        if len(lines) < 2:
            return None
        current_uA = abs(float(lines[0]))
        voltage_uV = abs(float(lines[1]))
        if current_uA == 0.0 or voltage_uV == 0.0:
            return None
        return (current_uA, voltage_uV)
    except Exception:
        return None


def _ensure_idle_baseline() -> None:
    """Capture idle power baseline once per process. Safe to call multiple times."""
    global _IDLE_BASELINE, _IDLE_BASELINE_CAPTURED
    if _IDLE_BASELINE_CAPTURED:
        return
    _IDLE_BASELINE_CAPTURED = True
    samples: "list[tuple[float, float]]" = []
    for _ in range(3):
        s = _read_power_sample()
        if s is not None:
            samples.append(s)
        time.sleep(0.5)
    if len(samples) >= 2:
        _IDLE_BASELINE = (
            _statistics.mean(s[0] for s in samples),
            _statistics.mean(s[1] for s in samples),
        )


def _compute_energy_meta(
    pre: "tuple[float, float] | None",
    post: "tuple[float, float] | None",
    duration_s: float,
    idle: "tuple[float, float] | None" = None,
) -> "dict[str, object]":
    """Compute energy metadata dict from bookend power samples.

    Returns dict with: energy_available (bool), energy_mj (float|None), mean_power_mw (float|None).
    """
    if pre is None or post is None:
        return {"energy_available": False, "energy_mj": None, "mean_power_mw": None}
    current_uA = (pre[0] + post[0]) / 2.0
    voltage_uV = (pre[1] + post[1]) / 2.0
    gross_mw = current_uA * voltage_uV * 1e-9
    if idle is not None:
        idle_mw = idle[0] * idle[1] * 1e-9
        net_mw = max(0.0, gross_mw - idle_mw)
    else:
        net_mw = gross_mw
    energy_mj = net_mw * duration_s
    if energy_mj < 0.0 or energy_mj > 100_000.0:
        return {"energy_available": False, "energy_mj": None, "mean_power_mw": None}
    return {
        "energy_available": True,
        "energy_mj": round(energy_mj, 3),
        "mean_power_mw": round(net_mw, 3),
    }
# ── End energy primitives ───────────────────────────────────────────────────


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FASTVLM_IMAGE = (
    REPO_ROOT
    / "third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg"
)
DEFAULT_FASTVLM_APP_APK = Path(
    "/home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/app-debug.apk"
)
DEFAULT_FASTVLM_TEST_APK = Path(
    "/home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk"
)
DEFAULT_GQA_QUESTIONS_JSON = Path(
    "/home/aryamavmurthy/work/Liquid_benchmarking_image tokens pruning/bench_data/gqa/questions/val_balanced_questions_quick500_local_seed42.json"
)
DEFAULT_GQA_IMAGES_DIR = Path(
    "/home/aryamavmurthy/work/Liquid_benchmarking_image tokens pruning/bench_data/gqa/images"
)
DEFAULT_GQA_EVALUATOR_PATH = Path(
    "/home/aryamavmurthy/work/Liquid_benchmarking_image tokens pruning/src/lfm2vl_bench/eval_gqa.py"
)
LIVE_DEVICE_EXECUTION_LOCK_PATH = REPO_ROOT / ".runtime" / "locks" / "live_device_execution.lock"
_ACTIVE_DEVICE_LOCKS: set[str] = set()


def _device_execution_lock_info_path(lock_path: Path) -> Path:
    suffix = f"{lock_path.suffix}.json" if lock_path.suffix else ".json"
    return lock_path.with_suffix(suffix)


@contextmanager
def _acquire_device_execution_lock(
    *,
    manifest_id: str,
    workload_id: str,
    logs_dir: Path,
    lock_path: Path = LIVE_DEVICE_EXECUTION_LOCK_PATH,
):
    resolved_lock_path = lock_path.resolve()
    lock_key = str(resolved_lock_path)
    info_path = _device_execution_lock_info_path(resolved_lock_path)
    resolved_lock_path.parent.mkdir(parents=True, exist_ok=True)
    if lock_key in _ACTIVE_DEVICE_LOCKS:
        raise RuntimeError(
            "Live device execution lock is already held by this process. "
            f"lock_path={resolved_lock_path}. "
            f"manifest_id={manifest_id}. workload_id={workload_id}. logs_dir={logs_dir}. "
            "Remediation: serialize live-device runs on the shared adb target."
        )

    with resolved_lock_path.open("a+", encoding="utf-8") as lock_file:
        try:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            holder_summary = "holder metadata unavailable"
            if info_path.exists():
                try:
                    holder = json.loads(info_path.read_text(encoding="utf-8"))
                    holder_summary = (
                        f"holder_pid={holder.get('pid')} "
                        f"holder_manifest_id={holder.get('manifest_id')} "
                        f"holder_workload_id={holder.get('workload_id')} "
                        f"holder_logs_dir={holder.get('logs_dir')}"
                    )
                except (OSError, json.JSONDecodeError):
                    holder_summary = f"holder metadata unreadable at {info_path}"
            raise RuntimeError(
                "Live device execution lock is already held by another process. "
                f"lock_path={resolved_lock_path}. {holder_summary}. "
                f"requested_manifest_id={manifest_id}. requested_workload_id={workload_id}. "
                f"requested_logs_dir={logs_dir}. "
                "Remediation: serialize live-device runs on the shared adb target."
            ) from exc

        _ACTIVE_DEVICE_LOCKS.add(lock_key)
        holder_payload = {
            "pid": os.getpid(),
            "manifest_id": manifest_id,
            "workload_id": workload_id,
            "logs_dir": str(logs_dir),
            "lock_path": str(resolved_lock_path),
            "acquired_unix_s": time.time(),
        }
        info_path.write_text(
            json.dumps(holder_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        try:
            yield
        finally:
            _ACTIVE_DEVICE_LOCKS.discard(lock_key)
            if info_path.exists():
                try:
                    holder = json.loads(info_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    holder = None
                if not holder or holder.get("pid") == os.getpid():
                    info_path.unlink(missing_ok=True)
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

EXPECTED_LIVE_DEVICE_STAGE_PROBES = (
    "fastvlm.npu",
    "gemma270.cpu",
    "gemma270.npu",
    "embeddinggemma.cpu",
    "embeddinggemma.gpu",
    "whisper.cpu",
    "whisper.npu",
)

_FASTVLM_DEVICE_DIR = "/data/local/tmp/vlm_phase1"
_FASTVLM_DEVICE_IMAGE = f"{_FASTVLM_DEVICE_DIR}/image.jpg"
_FASTVLM_DEVICE_MODEL = (
    f"{_FASTVLM_DEVICE_DIR}/FastVLM-0.5B.qualcomm.sm8750.auxmaskrope_runtime.litertlm"
)
_FASTVLM_DISPATCH_DIR = f"{_FASTVLM_DEVICE_DIR}/dispatch_libs"
_FASTVLM_HEXAGON_DIR = f"{_FASTVLM_DEVICE_DIR}/hexagon-v79"

_GEMMA_MATRIX_ROOT = "/data/local/tmp/litert_matrix_20260314"
_GEMMA_MATRIX_BIN = f"{_GEMMA_MATRIX_ROOT}/bin/litert_lm_advanced_main"
_GEMMA_MATRIX_RUNTIME = f"{_GEMMA_MATRIX_ROOT}/runtime_clean/dispatch_libs"
_GEMMA_MATRIX_HEXAGON = f"{_GEMMA_MATRIX_ROOT}/runtime_clean/hexagon-v79"
_GEMMA270_CPU_MODEL = f"{_GEMMA_MATRIX_ROOT}/models/gemma3-270m-it-q8.litertlm"
_GEMMA270_NPU_MODEL = f"{_GEMMA_MATRIX_ROOT}/models/gemma3-270m-it-q8.qualcomm.sm8750.litertlm"
_GEMMA1B_ROOT = "/data/local/tmp/graphpilot_edge"
_GEMMA1B_CPU_MODEL = f"{_GEMMA1B_ROOT}/gemma3-1b-it-int4.litertlm"
_GEMMA1B_NPU_MODEL = f"{_GEMMA1B_ROOT}/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm"

_RETRIEVAL_ROOT = "/data/local/tmp/graphpilot_edge"
_RETRIEVAL_BINARY = f"{_RETRIEVAL_ROOT}/graphpilot_retrieval_main"
_RETRIEVAL_MODEL = f"{_RETRIEVAL_ROOT}/embeddinggemma-300M_seq512_mixed-precision.tflite"
_RETRIEVAL_TOKENIZER = f"{_RETRIEVAL_ROOT}/tokenizer.model"
_RETRIEVAL_KB = f"{_RETRIEVAL_ROOT}/retrieval_kb.json"
_RETRIEVAL_GPU_LIBS = f"{_RETRIEVAL_ROOT}/gpu_libs"

_WHISPER_TEST_CLASS = "com.qidk.fastvlm.speech.WhisperKitSttInstrumentedTest"
_WHISPER_INSTRUMENTATION = "com.qidk.fastvlm.test/androidx.test.runner.AndroidJUnitRunner"
_WHISPER_APP_PACKAGE = "com.qidk.fastvlm"
CURATED_GQA_SAMPLE_IDS = (
    "07429187",
    "10579961",
    "001017606",
    "11734253",
    "16648936",
)
GQA_STUDY_SAMPLE_IDS = (
    "02112498",
    "14146980",
    "02497729",
    "07429187",
    "10579961",
    "06460482",
    "03993870",
    "16648936",
    "00803712",
    "02813110",
    "13326990",
    "001017606",
    "11734253",
    "14195512",
    "00581491",
    "07877676",
    "18396952",
    "12278875",
    "01109414",
    "12603227",
)
DEFAULT_GQA_STUDY_MINIMUM_ACCURACY = 0.55


@dataclass(frozen=True)
class DeviceStageResult:
    stage_id: str
    status: str
    backend: str
    latency_ms: float | None
    response_text: str | None
    log_path: str
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DeviceWorkloadResult:
    workload_id: str
    manifest_id: str
    status: str
    total_latency_ms: float
    output_text: str
    stages: tuple[DeviceStageResult, ...]
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "workload_id": self.workload_id,
            "manifest_id": self.manifest_id,
            "status": self.status,
            "total_latency_ms": self.total_latency_ms,
            "output_text": self.output_text,
            "stages": [stage.to_dict() for stage in self.stages],
            "metadata": self.metadata,
        }


@dataclass(frozen=True)
class DeviceQualityCaseResult:
    case_id: str
    workload_id: str
    status: str
    expected_output: str
    observed_output: str
    latency_ms: float | None
    backend: str | None
    log_path: str | None
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _run_semantic_probe(
    *,
    check_id: str,
    log_path: Path,
    prompt: str,
    expected_output: str,
    max_num_tokens: int,
    max_output_tokens: int,
) -> tuple[DeviceStageResult, dict[str, Any]]:
    result = _run_gemma270_npu(
        log_path=log_path,
        prompt=prompt,
        max_num_tokens=max_num_tokens,
        max_output_tokens=max_output_tokens,
        expected_output=expected_output,
    )
    observed = (result.response_text or "").strip().lower()
    expected = expected_output.strip().lower()
    return result, {
        "check_id": check_id,
        "expected_output": expected,
        "observed_output": observed,
        "pass": observed == expected,
        "log_path": result.log_path,
    }


def _stage_by_log_path(stages: tuple[DeviceStageResult, ...]) -> dict[str, DeviceStageResult]:
    return {
        str(stage.log_path): stage
        for stage in stages
        if stage.log_path
    }


def _quality_case_from_semantic_check(
    *,
    workload_id: str,
    semantic_check: dict[str, Any],
    stage_by_log_path: dict[str, DeviceStageResult],
) -> DeviceQualityCaseResult:
    log_path = str(semantic_check.get("log_path") or "")
    stage = stage_by_log_path.get(log_path)
    return DeviceQualityCaseResult(
        case_id=f"{workload_id}.{semantic_check['check_id']}",
        workload_id=workload_id,
        status="pass" if bool(semantic_check.get("pass")) else "fail",
        expected_output=str(semantic_check.get("expected_output", "")),
        observed_output=str(semantic_check.get("observed_output", "")),
        latency_ms=float(stage.latency_ms) if stage and stage.latency_ms is not None else None,
        backend=str(stage.backend) if stage else None,
        log_path=log_path or None,
        metadata={
            "check_id": semantic_check["check_id"],
            "source": "workload_semantic_check",
        },
    )


def _semantic_check_from_stage(
    *,
    check_id: str,
    stage_result: DeviceStageResult,
    expected_output: str,
) -> dict[str, Any]:
    observed = (stage_result.response_text or "").strip().lower()
    expected = expected_output.strip().lower()
    return {
        "check_id": check_id,
        "expected_output": expected,
        "observed_output": observed,
        "pass": observed == expected,
        "log_path": stage_result.log_path,
    }


def _normalize_short_answer(text: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", " ", text.strip().lower())
    tokens = [token for token in normalized.split() if token]
    return tokens[0] if tokens else ""


def _load_gqa_samples(sample_ids: tuple[str, ...]) -> list[dict[str, Any]]:
    if not DEFAULT_GQA_QUESTIONS_JSON.is_file():
        raise FileNotFoundError(
            f"Missing curated GQA questions file: {DEFAULT_GQA_QUESTIONS_JSON}"
        )
    if not DEFAULT_GQA_IMAGES_DIR.is_dir():
        raise FileNotFoundError(
            f"Missing curated GQA images directory: {DEFAULT_GQA_IMAGES_DIR}"
        )
    raw = json.loads(DEFAULT_GQA_QUESTIONS_JSON.read_text(encoding="utf-8"))
    samples: list[dict[str, Any]] = []
    for sample_id in sample_ids:
        payload = raw.get(sample_id)
        if not isinstance(payload, dict):
            raise RuntimeError(f"Missing curated GQA sample in question set: {sample_id}")
        image_path = DEFAULT_GQA_IMAGES_DIR / f"{payload['imageId']}.jpg"
        if not image_path.is_file():
            raise FileNotFoundError(
                f"Missing curated GQA image for sample_id={sample_id}: {image_path}"
            )
        samples.append(
            {
                "sample_id": sample_id,
                "image_path": image_path,
                "question": str(payload["question"]),
                "answer": str(payload["answer"]).strip().lower(),
            }
        )
    return samples


def _load_curated_gqa_slice_samples() -> list[dict[str, Any]]:
    return _load_gqa_samples(CURATED_GQA_SAMPLE_IDS)


def _load_gqa_study_samples() -> list[dict[str, Any]]:
    return _load_gqa_samples(GQA_STUDY_SAMPLE_IDS)


def _load_gqa_answer_matcher() -> tuple[str, Any]:
    if not DEFAULT_GQA_EVALUATOR_PATH.is_file():
        raise FileNotFoundError(
            f"Missing GQA evaluator module: {DEFAULT_GQA_EVALUATOR_PATH}"
        )
    spec = importlib.util.spec_from_file_location(
        "lfm2vl_bench_eval_gqa_runtime",
        DEFAULT_GQA_EVALUATOR_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(
            f"Failed to load spec for GQA evaluator module: {DEFAULT_GQA_EVALUATOR_PATH}"
        )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    matcher = getattr(module, "is_correct_gqa_answer", None)
    if not callable(matcher):
        raise RuntimeError(
            "GQA evaluator module does not expose callable is_correct_gqa_answer. "
            f"path={DEFAULT_GQA_EVALUATOR_PATH}"
        )
    return ("lfm2vl_bench.eval_gqa.is_correct_gqa_answer", matcher)


def parse_fastvlm_log(log_text: str) -> dict[str, Any]:
    token_parts: list[str] = []
    benchmark: dict[str, Any] | None = None
    event_errors: list[str] = []
    pruning_match = re.search(
        r"Visual token pruning decision: .* kept=(?P<kept>\d+) original=(?P<original>\d+)",
        log_text,
    )
    for line in log_text.splitlines():
        if not line.startswith("VLM_EVENT "):
            continue
        payload = json.loads(line.split(" ", 1)[1])
        if payload.get("type") == "TOKEN":
            token_parts.append(str(payload["text"]))
        elif payload.get("type") == "BENCHMARK":
            benchmark = payload
        elif payload.get("type") == "ERROR":
            event_errors.append(str(payload.get("message", "")))
    if benchmark is None:
        raise ValueError("Missing FastVLM BENCHMARK event in log output")
    if not token_parts:
        event_errors.append("Missing FastVLM token stream in event output")
    turns = benchmark.get("turns", [])
    turn = turns[0] if turns else {"prefill_duration_ms": 0.0, "decode_duration_ms": 0.0}
    return {
        "response_text": "".join(token_parts).strip(),
        "token_count": len(token_parts),
        "ttft_sec": float(benchmark["ttft_sec"]),
        "benchmark": benchmark,
        "latency_ms": float(turn["prefill_duration_ms"]) + float(turn["decode_duration_ms"]),
        "error_messages": event_errors,
        "pruning": {
            "kept": int(pruning_match.group("kept")) if pruning_match else None,
            "original": int(pruning_match.group("original")) if pruning_match else None,
        },
    }


def parse_litert_lm_event_log(log_text: str) -> dict[str, Any]:
    token_parts: list[str] = []
    benchmark: dict[str, Any] | None = None
    event_errors: list[str] = []
    for line in log_text.splitlines():
        if not line.startswith("VLM_EVENT "):
            continue
        payload = json.loads(line.split(" ", 1)[1])
        event_type = payload.get("type")
        if event_type == "TOKEN":
            token_parts.append(str(payload["text"]))
        elif event_type == "BENCHMARK":
            benchmark = payload
        elif event_type == "ERROR":
            event_errors.append(str(payload.get("message", "")))
    if "Input token ids are too long." in log_text:
        event_errors.append("Input token ids are too long.")
    if "Expected output:" in log_text:
        event_errors.append("Expected output:")
    for match in re.finditer(r"RunPrefillAsync status:\s*(?P<status>[^\n]+)", log_text):
        status_text = match.group("status").strip()
        if status_text != "OK":
            event_errors.append(f"RunPrefillAsync status: {status_text}")
    response_text = "".join(token_parts).strip()
    if not response_text:
        event_errors.append("Missing token stream in LiteRT-LM event output")
    return {
        "response_text": response_text,
        "token_count": len(token_parts),
        "benchmark": benchmark,
        "error_messages": event_errors,
    }


def parse_litert_lm_cache_observability(log_text: str) -> dict[str, Any]:
    cache_dir: str | None = None
    cache_paths: set[str] = set()
    cache_messages: list[str] = []
    cache_build_detected = False
    cache_load_detected = False
    for raw_line in log_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("cache_dir:"):
            cache_dir = line.split("cache_dir:", 1)[1].strip()
        if "XNNPack weight cache build for '" in line or "XNNPack weight cache: written to '" in line:
            cache_build_detected = True
        if "XNNPack weight cache loaded from '" in line:
            cache_load_detected = True
        for match in re.finditer(r"'(?P<cache_path>[^']+\.(?:xnnpack_cache|cache|program_cache))'", line):
            cache_paths.add(match.group("cache_path"))
        if "Can't use cache:" in line:
            cache_messages.append(line.split("Can't use cache:", 1)[1].strip())
    return {
        "cache_dir": cache_dir,
        "cache_build_detected": cache_build_detected,
        "cache_load_detected": cache_load_detected,
        "cache_paths": sorted(cache_paths),
        "cache_messages": cache_messages,
    }


def parse_whisper_instrumentation_output(output_text: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    pattern = re.compile(
        r"WhisperKitSttTest(?:\(\s*\d+\))?: backend=(?P<backend>\S+) transcript='(?P<transcript>.*?)' "
        r"load_ms=(?P<load>\d+) init_ms=(?P<init>\d+) transcribe_ms=(?P<transcribe>\d+)"
    )
    for match in pattern.finditer(output_text):
        backend_name = match.group("backend")
        if backend_name == "CPU_OPENAI_TINY_EN":
            stage_id = "whisper.cpu"
        elif backend_name == "NPU_QUALCOMM_TINY_EN":
            stage_id = "whisper.npu"
        else:
            continue
        result[stage_id] = {
            "backend_name": backend_name,
            "transcript": match.group("transcript"),
            "load_ms": float(match.group("load")),
            "init_ms": float(match.group("init")),
            "transcribe_ms": float(match.group("transcribe")),
        }
    tests_match = re.search(r"OK \((?P<count>\d+) tests\)", output_text)
    result["test_count"] = int(tests_match.group("count")) if tests_match else None
    if "whisper.cpu" not in result or "whisper.npu" not in result:
        raise ValueError("Whisper instrumentation output missing CPU or NPU result")
    return result


def parse_retrieval_output(output_text: str) -> dict[str, Any]:
    payload: dict[str, Any] | None = None
    for line in output_text.splitlines():
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            payload = json.loads(line)
    if payload is None:
        raise ValueError("Missing retrieval JSON payload in command output")
    hits = payload.get("hits", [])
    top_hit = hits[0] if hits else {}
    timings = payload.get("timings_ms", {})
    return {
        "accelerator": payload.get("accelerator"),
        "query": payload.get("query"),
        "top_hit_title": top_hit.get("title"),
        "top_hit_text": top_hit.get("text"),
        "hit_count": len(hits),
        "hits": hits,
        "latency_ms": float(timings.get("total", 0.0)),
        "timings_ms": timings,
    }


def extract_plain_model_text(output_text: str) -> str:
    kept: list[str] = []
    ignored_prefixes = (
        "WARNING:",
        "INFO:",
        "ERROR:",
        "VERBOSE:",
        "I0000 ",
        "W0000 ",
        "E0000 ",
        "F0000 ",
        "VLM_EVENT ",
        "*** ",
        "Check failed:",
        "Aborted",
    )
    for raw_line in output_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(ignored_prefixes):
            continue
        if line.startswith("0.0ms [") or line.startswith("Cmdline:"):
            continue
        if re.match(r"^\d+\.\d+ms \[", line):
            continue
        if re.match(r"^[IWEF]\d{4}\s", line):
            continue
        if "<start_of_turn>" in line or "<end_of_turn>" in line:
            continue
        if line.startswith("Reply exactly with") or line.startswith("Summarize this transcript"):
            continue
        if line.startswith("Build fingerprint:") or line.startswith("Revision:"):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def run_live_device_workloads(
    *,
    manifests: list[BenchmarkRunManifest],
    output_dir: Path,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    _ensure_device_connected()

    stage_probe_results: dict[str, DeviceStageResult] = {}
    whisper_results = _run_whisper_bundle(
        log_path=logs_dir / "whisper_instrumentation.log",
        app_apk_path=app_apk_path or DEFAULT_FASTVLM_APP_APK,
        test_apk_path=test_apk_path or DEFAULT_FASTVLM_TEST_APK,
    )
    for stage_id, payload in whisper_results.items():
        if stage_id == "test_count":
            continue
        stage_probe_results[stage_id] = _build_whisper_stage_result(
            stage_id=stage_id,
            payload=payload,
            log_path=logs_dir / "whisper_instrumentation.log",
        )

    image_path = image_host_path or DEFAULT_FASTVLM_IMAGE
    stage_probe_results["fastvlm.npu"] = _run_fastvlm_npu(
        log_path=logs_dir / "fastvlm_npu.log",
        image_host_path=image_path,
    )
    stage_probe_results["gemma270.cpu"] = _run_gemma270_cpu(
        log_path=logs_dir / "gemma270_cpu.log",
        prompt="Reply exactly with OK.",
    )
    stage_probe_results["gemma270.npu"] = _run_gemma270_npu(
        log_path=logs_dir / "gemma270_npu.log",
        prompt="Reply exactly with OK.",
    )
    stage_probe_results["embeddinggemma.cpu"] = _run_retrieval_stage(
        stage_id="embeddinggemma.cpu",
        log_path=logs_dir / "embedding_retrieval_cpu.log",
        accelerator="cpu",
        query="What are the GPU and NPU roles in this system?\n",
    )
    stage_probe_results["embeddinggemma.gpu"] = _run_retrieval_stage(
        stage_id="embeddinggemma.gpu",
        log_path=logs_dir / "embedding_retrieval_gpu.log",
        accelerator="gpu",
        query="What are the GPU and NPU roles in this system?\n",
    )

    workload_results: list[DeviceWorkloadResult] = []
    for manifest in manifests:
        workload_results.append(
            run_manifest_pipeline(
                manifest=manifest,
                logs_dir=logs_dir / manifest.manifest_id,
                image_host_path=image_path,
                app_apk_path=app_apk_path,
                test_apk_path=test_apk_path,
            )
        )
    quality_suite = _run_live_device_quality_suite(
        logs_dir=logs_dir,
        workload_results=workload_results,
    )
    gqa_slice = _run_live_device_gqa_slice(logs_dir=logs_dir)
    gqa_study = _run_live_device_gqa_study(logs_dir=logs_dir)

    report = {
        "status": "pass"
        if all(result.status == "pass" for result in workload_results)
        and all(result.status == "pass" for result in stage_probe_results.values())
        and quality_suite["status"] == "pass"
        and gqa_slice["status"] == "pass"
        and gqa_study["status"] == "pass"
        else "fail",
        "device_serial": _device_serial(),
        "workloads": [result.to_dict() for result in workload_results],
        "stage_probes": [result.to_dict() for result in stage_probe_results.values()],
        "quality_suite": quality_suite,
        "gqa_slice": gqa_slice,
        "gqa_study": gqa_study,
    }
    _write_live_device_report(output_dir=output_dir, report=report)
    return report


def run_live_device_holdout(
    *,
    manifests: list[BenchmarkRunManifest],
    output_dir: Path,
    repeat_count: int,
    cooldown_seconds: float = 0.0,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    if repeat_count < 2:
        raise ValueError("repeat_count must be >= 2 for a repeated live-device holdout")

    output_dir.mkdir(parents=True, exist_ok=True)
    runs_dir = output_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    reports: list[dict[str, Any]] = []
    for run_index in range(1, repeat_count + 1):
        run_id = f"run_{run_index:03d}"
        run_dir = runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        report = run_live_device_workloads(
            manifests=manifests,
            output_dir=run_dir,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )
        report = {**report, "run_id": run_id}
        _write_live_device_report(output_dir=run_dir, report=report)
        reports.append(report)
        if cooldown_seconds > 0.0 and run_index != repeat_count:
            time.sleep(cooldown_seconds)

    aggregated = aggregate_live_device_reports(reports)
    _write_live_device_holdout_report(output_dir=output_dir, report=aggregated)
    return aggregated


def aggregate_live_device_reports(reports: list[dict[str, Any]]) -> dict[str, Any]:
    if not reports:
        raise ValueError("Cannot aggregate live-device reports: no reports were provided")

    device_serials = sorted(
        {
            str(report.get("device_serial"))
            for report in reports
            if report.get("device_serial") is not None
        }
    )
    run_rows: list[dict[str, Any]] = []
    workload_rows_by_id: dict[str, list[dict[str, Any]]] = {}
    stage_rows_by_id: dict[str, list[dict[str, Any]]] = {}
    quality_case_rows_by_id: dict[str, list[dict[str, Any]]] = {}
    gqa_case_rows_by_id: dict[str, list[dict[str, Any]]] = {}
    gqa_study_case_rows_by_id: dict[str, list[dict[str, Any]]] = {}
    gqa_study_runs: list[dict[str, Any]] = []
    gqa_study_minimum_accuracy: float | None = None

    for run_index, report in enumerate(reports, start=1):
        run_id = str(report.get("run_id") or f"run_{run_index:03d}")
        run_rows.append(
            {
                "run_id": run_id,
                "status": str(report.get("status", "fail")),
                "device_serial": report.get("device_serial"),
            }
        )
        for workload in report.get("workloads", []):
            if not isinstance(workload, dict):
                continue
            workload_id = str(workload.get("workload_id"))
            workload_rows_by_id.setdefault(workload_id, []).append(workload)
        for stage in report.get("stage_probes", []):
            if not isinstance(stage, dict):
                continue
            stage_id = str(stage.get("stage_id"))
            stage_rows_by_id.setdefault(stage_id, []).append(stage)
        quality_suite = report.get("quality_suite", {})
        if isinstance(quality_suite, dict):
            for case in quality_suite.get("cases", []):
                if not isinstance(case, dict):
                    continue
                case_id = str(case.get("case_id"))
                quality_case_rows_by_id.setdefault(case_id, []).append(case)
        gqa_slice = report.get("gqa_slice", {})
        if isinstance(gqa_slice, dict):
            for case in gqa_slice.get("cases", []):
                if not isinstance(case, dict):
                    continue
                case_id = str(case.get("case_id"))
                gqa_case_rows_by_id.setdefault(case_id, []).append(case)
        gqa_study = report.get("gqa_study", {})
        if isinstance(gqa_study, dict):
            minimum_accuracy = float(gqa_study.get("minimum_accuracy", 0.0))
            if gqa_study_minimum_accuracy is None:
                gqa_study_minimum_accuracy = minimum_accuracy
            elif abs(gqa_study_minimum_accuracy - minimum_accuracy) > 1e-9:
                raise RuntimeError(
                    "Cannot aggregate live-device GQA study reports with mismatched minimum_accuracy. "
                    f"observed={minimum_accuracy} expected={gqa_study_minimum_accuracy}"
                )
            gqa_study_runs.append(
                {
                    "run_id": run_id,
                    "status": str(gqa_study.get("status", "fail")),
                    "accuracy": float(gqa_study.get("accuracy", 0.0)),
                    "correct_count": int(gqa_study.get("correct_count", 0)),
                    "case_count": int(gqa_study.get("case_count", 0)),
                }
            )
            for case in gqa_study.get("cases", []):
                if not isinstance(case, dict):
                    continue
                case_id = str(case.get("case_id"))
                gqa_study_case_rows_by_id.setdefault(case_id, []).append(case)

    quality_cases = [
        _aggregate_device_row_group(
            row_id=case_id,
            id_key="case_id",
            latency_key="latency_ms",
            output_key="observed_output",
            rows=rows,
        )
        for case_id, rows in sorted(quality_case_rows_by_id.items())
    ]
    gqa_cases = [
        _aggregate_device_row_group(
            row_id=case_id,
            id_key="case_id",
            latency_key="latency_ms",
            output_key="observed_output",
            rows=rows,
        )
        for case_id, rows in sorted(gqa_case_rows_by_id.items())
    ]
    gqa_study_cases = [
        _aggregate_gqa_study_case_group(
            case_id=case_id,
            rows=rows,
        )
        for case_id, rows in sorted(gqa_study_case_rows_by_id.items())
    ]
    gqa_study_accuracies = [float(row["accuracy"]) for row in gqa_study_runs]

    return {
        "status": "pass" if all(row["status"] == "pass" for row in run_rows) else "fail",
        "device_serials": device_serials,
        "repeat_count": len(run_rows),
        "pass_count": sum(row["status"] == "pass" for row in run_rows),
        "fail_count": sum(row["status"] != "pass" for row in run_rows),
        "runs": run_rows,
        "workloads": [
            _aggregate_device_row_group(
                row_id=workload_id,
                id_key="workload_id",
                latency_key="total_latency_ms",
                output_key="output_text",
                rows=rows,
            )
            for workload_id, rows in sorted(workload_rows_by_id.items())
        ],
        "stage_probes": [
            _aggregate_device_row_group(
                row_id=stage_id,
                id_key="stage_id",
                latency_key="latency_ms",
                output_key="response_text",
                rows=rows,
            )
            for stage_id, rows in sorted(stage_rows_by_id.items())
        ],
        "quality_suite": {
            "status": "pass"
            if quality_cases and all(
                row["all_pass"] and row["stable_output"] for row in quality_cases
            )
            else "fail",
            "case_count": len(quality_cases),
            "pass_count": sum(row["pass_count"] for row in quality_cases),
            "fail_count": sum(
                row["repeat_count"] - row["pass_count"] for row in quality_cases
            ),
            "cases": quality_cases,
        },
        "gqa_slice": {
            "status": "pass"
            if gqa_cases and all(row["all_pass"] and row["stable_output"] for row in gqa_cases)
            else "fail",
            "case_count": len(gqa_cases),
            "pass_count": sum(row["pass_count"] for row in gqa_cases),
            "fail_count": sum(
                row["repeat_count"] - row["pass_count"] for row in gqa_cases
            ),
            "cases": gqa_cases,
        },
        "gqa_study": {
            "status": "pass"
            if gqa_study_runs
            and gqa_study_minimum_accuracy is not None
            and all(row["status"] == "pass" for row in gqa_study_runs)
            and min(gqa_study_accuracies) >= gqa_study_minimum_accuracy
            else "fail",
            "case_count": len(gqa_study_cases),
            "minimum_accuracy": gqa_study_minimum_accuracy,
            "accuracy_mean": (
                sum(gqa_study_accuracies) / len(gqa_study_accuracies)
                if gqa_study_accuracies
                else 0.0
            ),
            "accuracy_min": min(gqa_study_accuracies) if gqa_study_accuracies else 0.0,
            "accuracy_max": max(gqa_study_accuracies) if gqa_study_accuracies else 0.0,
            "runs": gqa_study_runs,
            "cases": gqa_study_cases,
        },
    }


def _aggregate_device_row_group(
    *,
    row_id: str,
    id_key: str,
    latency_key: str,
    output_key: str,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    statuses = [str(row.get("status", "fail")) for row in rows]
    outputs = [str(row.get(output_key, "")) for row in rows]
    unique_outputs = sorted(set(outputs))
    latencies = [float(row.get(latency_key, 0.0)) for row in rows]
    semantic_passes = [
        bool(row.get("metadata", {}).get("semantic_pass"))
        for row in rows
        if isinstance(row.get("metadata"), dict) and "semantic_pass" in row.get("metadata", {})
    ]
    return {
        id_key: row_id,
        "repeat_count": len(rows),
        "pass_count": sum(status == "pass" for status in statuses),
        "all_pass": all(status == "pass" for status in statuses),
        "statuses": statuses,
        "stable_output": len(unique_outputs) == 1,
        "unique_outputs": unique_outputs,
        "latency_ms": {
            "min": min(latencies),
            "max": max(latencies),
            "mean": sum(latencies) / len(latencies),
        },
        "semantic_pass_count": sum(semantic_passes),
        "all_semantic_pass": bool(semantic_passes) and all(semantic_passes),
    }


def _aggregate_gqa_study_case_group(
    *,
    case_id: str,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    outputs = [str(row.get("observed_output", "")) for row in rows]
    correctness = [bool(row.get("correct")) for row in rows]
    latencies = [float(row.get("latency_ms", 0.0)) for row in rows]
    unique_outputs = sorted(set(outputs))
    return {
        "case_id": case_id,
        "repeat_count": len(rows),
        "correct_count": sum(correctness),
        "incorrect_count": len(rows) - sum(correctness),
        "all_correct": all(correctness),
        "stable_correctness": len(set(correctness)) == 1,
        "stable_output": len(unique_outputs) == 1,
        "unique_outputs": unique_outputs,
        "latency_ms": {
            "min": min(latencies),
            "max": max(latencies),
            "mean": sum(latencies) / len(latencies),
        },
    }


def _build_whisper_stage_result(
    *,
    stage_id: str,
    payload: dict[str, Any],
    log_path: Path,
) -> DeviceStageResult:
    if not isinstance(payload, dict):
        raise RuntimeError(f"Whisper bundle payload for {stage_id} is malformed: {payload!r}")
    backend = "cpu" if stage_id.endswith(".cpu") else "npu"
    transcript = str(payload.get("transcript", "")).strip()
    if not transcript:
        raise RuntimeError(
            f"Whisper bundle for {stage_id} did not emit a transcript. See log: {log_path}"
        )
    load_ms = float(payload.get("load_ms", 0.0))
    init_ms = float(payload.get("init_ms", 0.0))
    transcribe_ms = float(payload.get("transcribe_ms", 0.0))
    latency_ms = load_ms + init_ms + transcribe_ms
    return DeviceStageResult(
        stage_id=stage_id,
        status="pass",
        backend=backend,
        latency_ms=latency_ms,
        response_text=transcript,
        log_path=str(log_path),
        metadata=payload,
    )


def _run_whisper_stage(
    *,
    stage_id: str,
    log_path: Path,
    app_apk_path: Path,
    test_apk_path: Path,
    whisper_bundle: dict[str, Any] | None = None,
) -> DeviceStageResult:
    bundle = whisper_bundle or _run_whisper_bundle(
        log_path=log_path,
        app_apk_path=app_apk_path,
        test_apk_path=test_apk_path,
    )
    payload = bundle.get(stage_id)
    if payload is None:
        raise ValueError(f"Whisper bundle did not contain requested stage {stage_id!r}")
    return _build_whisper_stage_result(stage_id=stage_id, payload=payload, log_path=log_path)


def _run_fastvlm_stage(
    *,
    stage_id: str,
    log_path: Path,
    image_host_path: Path,
    prompt: str | None = None,
    max_output_tokens: int = 16,
    stage_tuning: dict[str, Any] | None = None,
) -> DeviceStageResult:
    stage_tuning = stage_tuning or {}
    if stage_id == "fastvlm.cpu":
        return _run_fastvlm_cpu(
            log_path=log_path,
            image_host_path=image_host_path,
            prompt=prompt,
            max_output_tokens=max_output_tokens,
            cache_dir=_optional_str(stage_tuning.get("cache_dir")),
            disable_cache=bool(stage_tuning.get("disable_cache", False)),
            max_visual_tokens=_optional_int(stage_tuning.get("max_visual_tokens")) or 96,
        )
    if stage_id == "fastvlm.npu":
        return _run_fastvlm_npu(
            log_path=log_path,
            image_host_path=image_host_path,
            prompt=prompt,
            max_output_tokens=max_output_tokens,
            cache_dir=_optional_str(stage_tuning.get("cache_dir")),
            disable_cache=bool(stage_tuning.get("disable_cache", False)),
            max_visual_tokens=_optional_int(stage_tuning.get("max_visual_tokens")) or 96,
        )
    raise ValueError(f"Unsupported FastVLM stage_id for live execution: {stage_id}")


def _reset_fastvlm_runtime_state(*, log_path: Path) -> None:
    reset_command = (
        f"rm -f {_FASTVLM_DEVICE_DIR}/FastVLM-0.5B.litertlm*.xnnpack_cache "
        f"{_FASTVLM_DEVICE_DIR}/FastVLM-0.5B.litertlm*.cache "
        f"{_FASTVLM_DEVICE_DIR}/FastVLM-0.5B.litertlm*.program_cache"
    )
    _run_adb_shell(reset_command, log_path=log_path, timeout_sec=30)


def _apply_runtime_reset_stage_ids(
    *,
    runtime_reset_stage_ids: tuple[str, ...] | None,
    logs_dir: Path,
) -> None:
    if not runtime_reset_stage_ids:
        return
    stage_ids = set(runtime_reset_stage_ids)
    if stage_ids & {"fastvlm.cpu", "fastvlm.npu"}:
        _reset_fastvlm_runtime_state(log_path=logs_dir / "fastvlm_runtime_reset.log")


def _run_gemma_stage(
    *,
    stage_id: str,
    log_path: Path,
    prompt: str,
    max_num_tokens: int,
    max_output_tokens: int,
    expected_output: str | None = None,
    constraint_regex: str | None = None,
    stage_tuning: dict[str, Any] | None = None,
) -> DeviceStageResult:
    stage_tuning = stage_tuning or {}
    if stage_id == "gemma270.cpu":
        return _run_gemma270_cpu(
            log_path=log_path,
            prompt=prompt,
            max_num_tokens=max_num_tokens,
            max_output_tokens=max_output_tokens,
            expected_output=expected_output,
            constraint_regex=constraint_regex,
            num_cpu_threads=_optional_int(stage_tuning.get("num_cpu_threads")),
            cache_dir=_optional_str(stage_tuning.get("cache_dir")),
            disable_cache=bool(stage_tuning.get("disable_cache", False)),
        )
    if stage_id == "gemma270.npu":
        return _run_gemma270_npu(
            log_path=log_path,
            prompt=prompt,
            max_num_tokens=max_num_tokens,
            max_output_tokens=max_output_tokens,
            expected_output=expected_output,
            constraint_regex=constraint_regex,
            env_exports=_optional_env_exports(stage_tuning.get("env_exports")),
            cache_dir=_optional_str(stage_tuning.get("cache_dir")),
            disable_cache=bool(stage_tuning.get("disable_cache", False)),
        )
    if stage_id == "gemma1b.cpu":
        return _run_gemma1b_cpu(
            log_path=log_path,
            prompt=prompt,
            max_num_tokens=max_num_tokens,
            max_output_tokens=max_output_tokens,
            expected_output=expected_output,
            constraint_regex=constraint_regex,
            num_cpu_threads=_optional_int(stage_tuning.get("num_cpu_threads")),
            cache_dir=_optional_str(stage_tuning.get("cache_dir")),
            disable_cache=bool(stage_tuning.get("disable_cache", False)),
        )
    if stage_id == "gemma1b.npu":
        return _run_gemma1b_npu(
            log_path=log_path,
            prompt=prompt,
            max_num_tokens=max_num_tokens,
            max_output_tokens=max_output_tokens,
            expected_output=expected_output,
            constraint_regex=constraint_regex,
            env_exports=_optional_env_exports(stage_tuning.get("env_exports")),
            cache_dir=_optional_str(stage_tuning.get("cache_dir")),
            disable_cache=bool(stage_tuning.get("disable_cache", False)),
        )
    raise ValueError(f"Unsupported Gemma stage_id for live execution: {stage_id}")


def _voice_positive_prompt_spec(stage_id: str, transcript: str) -> dict[str, Any]:
    if stage_id.startswith("gemma1b."):
        return {
            "prompt": (
                f"Transcript: {transcript}\n"
                "Choose one label only: LAST_IS_FELLA or LAST_IS_NOT_FELLA."
            ),
            "expected_output": "LAST_IS_FELLA",
            "constraint_regex": "(LAST_IS_FELLA|LAST_IS_NOT_FELLA)",
            "max_output_tokens": 8,
        }
    return {
        "prompt": (
            f"Transcript: {transcript}\n"
            "Statement: the transcript ends with fella. "
            "Is this statement true? Reply exactly with yes or no."
        ),
        "expected_output": "yes",
        "max_output_tokens": 4,
    }


def _voice_negative_prompt_spec(transcript: str) -> dict[str, str]:
    return {
        "prompt": (
            f"Transcript: {transcript}\n"
            "Does the transcript contain the word begin? "
            "Reply exactly with yes or no."
        ),
        "expected_output": "no",
    }


def _rag_positive_prompt_spec(stage_id: str, caption: str) -> dict[str, str]:
    if stage_id.startswith("gemma1b."):
        return {
            "prompt": (
                f"Caption: {caption}\n"
                "Entity check: does this caption mention a man? Answer yes or no."
            ),
            "expected_output": "yes",
            "constraint_regex": "(?i)(yes|no)",
        }
    return {
        "prompt": (
            f"Caption: {caption}\n"
            "Does the caption describe a man? Reply exactly with yes or no."
        ),
        "expected_output": "yes",
    }


def _rag_negative_prompt_spec(caption: str) -> dict[str, str]:
    return {
        "prompt": (
            f"Caption: {caption}\n"
            "Does the caption describe a dog? Reply exactly with yes or no."
        ),
        "expected_output": "no",
    }


def _rag_hardware_prompt_spec(stage_id: str, retrieval_text: str) -> dict[str, str]:
    if stage_id.startswith("gemma1b."):
        return {
            "prompt": (
                f"Retrieved note:\n{retrieval_text}\n"
                "Hardware check: answer with one token, NPU or GPU. "
                "Which one does the note name for the vision encoder?"
            ),
            "expected_output": "NPU",
            "constraint_regex": "(?i)(NPU|GPU)",
        }
    return {
        "prompt": (
            f"Retrieved note:\n{retrieval_text}\n"
            "What hardware does the retrieved note say the vision encoder uses? "
            "Reply with one word only: NPU or GPU."
        ),
        "expected_output": "NPU",
    }


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError(f"Expected string tuning value, got {type(value).__name__}")
    return value


def _optional_int(value: object) -> int | None:
    if value is None:
        return None
    if not isinstance(value, int):
        raise TypeError(f"Expected integer tuning value, got {type(value).__name__}")
    return value


def _optional_env_exports(value: object) -> dict[str, str] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise TypeError(f"Expected dict env_exports tuning value, got {type(value).__name__}")
    normalized: dict[str, str] = {}
    for env_name, env_value in value.items():
        if not isinstance(env_name, str) or not isinstance(env_value, str):
            raise TypeError("env_exports tuning must map strings to strings")
        normalized[env_name] = env_value
    return normalized


def _manifest_stage_tuning(manifest: BenchmarkRunManifest, stage_id: str) -> dict[str, Any]:
    stage_tuning = manifest.metadata.get("stage_tuning", {})
    if not isinstance(stage_tuning, dict):
        raise TypeError(
            f"Manifest {manifest.manifest_id!r} has malformed stage_tuning metadata: expected dict"
        )
    tuning = stage_tuning.get(stage_id, {})
    if tuning is None:
        return {}
    if not isinstance(tuning, dict):
        raise TypeError(
            f"Manifest {manifest.manifest_id!r} has malformed tuning for stage {stage_id!r}: expected dict"
        )
    return tuning


def _format_retrieval_text(retrieval: DeviceStageResult) -> str:
    return "\n".join(
        f"- {hit['title']}: {hit['text']}"
        for hit in retrieval.metadata.get("hits", [])[:1]
        if isinstance(hit, dict)
    )


def run_manifest_pipeline(
    *,
    manifest: BenchmarkRunManifest,
    logs_dir: Path,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
    runtime_reset_stage_ids: tuple[str, ...] | None = None,
) -> DeviceWorkloadResult:
    logs_dir.mkdir(parents=True, exist_ok=True)
    _apply_runtime_reset_stage_ids(
        runtime_reset_stage_ids=runtime_reset_stage_ids,
        logs_dir=logs_dir,
    )
    with _acquire_device_execution_lock(
        manifest_id=manifest.manifest_id,
        workload_id=manifest.workload_id,
        logs_dir=logs_dir,
    ):
        return _run_manifest_pipeline_locked_body(
            manifest=manifest,
            logs_dir=logs_dir,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )


def _run_manifest_pipeline_locked_body(
    *,
    manifest: BenchmarkRunManifest,
    logs_dir: Path,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> DeviceWorkloadResult:

    if manifest.workload_id == "vlm_one_shot":
        if len(manifest.stages) != 1:
            raise ValueError("vlm_one_shot requires exactly one stage")
        fastvlm_stage_id = manifest.stages[0].stage_id
        fastvlm = _run_fastvlm_stage(
            stage_id=fastvlm_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_{fastvlm_stage_id.replace('.', '_')}.log",
            image_host_path=image_host_path or DEFAULT_FASTVLM_IMAGE,
            stage_tuning=_manifest_stage_tuning(manifest, fastvlm_stage_id),
        )
        positive_stage, positive_check = _run_semantic_probe(
            check_id="caption_mentions_man",
            log_path=logs_dir / f"{manifest.manifest_id}_semantic_caption_mentions_man.log",
            prompt=(
                f"Caption: {fastvlm.response_text}\n"
                "Does the caption describe a man? Reply exactly with yes or no."
            ),
            expected_output="yes",
            max_num_tokens=96,
            max_output_tokens=4,
        )
        negative_stage, negative_check = _run_semantic_probe(
            check_id="caption_mentions_dog",
            log_path=logs_dir / f"{manifest.manifest_id}_semantic_caption_mentions_dog.log",
            prompt=(
                f"Caption: {fastvlm.response_text}\n"
                "Does the caption describe a dog? Reply exactly with yes or no."
            ),
            expected_output="no",
            max_num_tokens=96,
            max_output_tokens=4,
        )
        semantic_checks = [positive_check, negative_check]
        semantic_pass = all(check["pass"] for check in semantic_checks)
        validation_latency_ms = float(positive_stage.latency_ms or 0.0) + float(
            negative_stage.latency_ms or 0.0
        )
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="pass"
            if fastvlm.status == "pass"
            and positive_stage.status == "pass"
            and negative_stage.status == "pass"
            and semantic_pass
            else "fail",
            total_latency_ms=float(fastvlm.latency_ms or 0.0),
            output_text=fastvlm.response_text or "",
            stages=(fastvlm, positive_stage, negative_stage),
            metadata={
                "primary_stage_ids": [fastvlm.stage_id],
                "warm_preserved_stage_ids": [fastvlm.stage_id],
                "validation_stage_ids": [positive_stage.stage_id, negative_stage.stage_id],
                "primary_latency_ms": float(fastvlm.latency_ms or 0.0),
                "validation_latency_ms": validation_latency_ms,
                "caption": fastvlm.response_text,
                "semantic_expectation": "grounded_yes_no_pair",
                "semantic_pass": semantic_pass,
                "semantic_checks": semantic_checks,
                "energy_mj": fastvlm.metadata.get("energy_mj"),
                "mean_power_mw": fastvlm.metadata.get("mean_power_mw"),
                "energy_available": fastvlm.metadata.get("energy_available", False),
            },
        )

    if manifest.workload_id == "voice_assistant":
        if len(manifest.stages) != 2:
            raise ValueError("voice_assistant requires exactly two stages")
        whisper_stage_id = manifest.stages[0].stage_id
        gemma_stage_id = manifest.stages[1].stage_id
        whisper_log_path = logs_dir / f"{manifest.manifest_id}_whisper_bundle.log"
        whisper_bundle = _run_whisper_bundle(
            log_path=whisper_log_path,
            app_apk_path=app_apk_path or DEFAULT_FASTVLM_APP_APK,
            test_apk_path=test_apk_path or DEFAULT_FASTVLM_TEST_APK,
        )
        whisper = _run_whisper_stage(
            stage_id=whisper_stage_id,
            log_path=whisper_log_path,
            app_apk_path=app_apk_path or DEFAULT_FASTVLM_APP_APK,
            test_apk_path=test_apk_path or DEFAULT_FASTVLM_TEST_APK,
            whisper_bundle=whisper_bundle,
        )
        positive_prompt = _voice_positive_prompt_spec(gemma_stage_id, whisper.response_text)
        negative_prompt = _voice_negative_prompt_spec(whisper.response_text)
        positive_stage = _run_gemma_stage(
            stage_id=gemma_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_gemma_primary.log",
            prompt=positive_prompt["prompt"],
            max_num_tokens=64,
            max_output_tokens=int(positive_prompt.get("max_output_tokens", "4")),
            expected_output=positive_prompt["expected_output"],
            constraint_regex=positive_prompt.get("constraint_regex"),
            stage_tuning=_manifest_stage_tuning(manifest, gemma_stage_id),
        )
        negative_stage = _run_gemma_stage(
            stage_id=gemma_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_gemma_negative.log",
            prompt=negative_prompt["prompt"],
            max_num_tokens=64,
            max_output_tokens=4,
            expected_output=negative_prompt["expected_output"],
            constraint_regex=negative_prompt.get("constraint_regex"),
            stage_tuning=_manifest_stage_tuning(manifest, gemma_stage_id),
        )
        positive_check = _semantic_check_from_stage(
            check_id="statement_ends_with_fella",
            stage_result=positive_stage,
            expected_output=positive_prompt["expected_output"],
        )
        negative_check = _semantic_check_from_stage(
            check_id="contains_begin",
            stage_result=negative_stage,
            expected_output=negative_prompt["expected_output"],
        )
        semantic_checks = [positive_check, negative_check]
        semantic_pass = all(check["pass"] for check in semantic_checks)
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="pass"
            if whisper.status == "pass"
            and positive_stage.status == "pass"
            and negative_stage.status == "pass"
            and semantic_pass
            else "fail",
            total_latency_ms=float(whisper.latency_ms or 0.0)
            + float(positive_stage.latency_ms or 0.0),
            output_text=positive_stage.response_text or "",
            stages=(whisper, positive_stage, negative_stage),
            metadata={
                "primary_stage_ids": [whisper.stage_id, positive_stage.stage_id],
                "warm_preserved_stage_ids": [positive_stage.stage_id],
                "validation_stage_ids": [negative_stage.stage_id],
                "primary_latency_ms": float(whisper.latency_ms or 0.0)
                + float(positive_stage.latency_ms or 0.0),
                "validation_latency_ms": float(negative_stage.latency_ms or 0.0),
                "transcript": whisper.response_text,
                "semantic_expectation": "stable_yes_no_pair",
                "semantic_pass": semantic_pass,
                "semantic_checks": semantic_checks,
            },
        )

    if manifest.workload_id == "multimodal_rag":
        if len(manifest.stages) != 3:
            raise ValueError("multimodal_rag requires exactly three stages")
        fastvlm_stage_id = manifest.stages[0].stage_id
        retrieval_stage_id = manifest.stages[1].stage_id
        gemma_stage_id = manifest.stages[2].stage_id
        fastvlm = _run_fastvlm_stage(
            stage_id=fastvlm_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_{fastvlm_stage_id.replace('.', '_')}.log",
            image_host_path=image_host_path or DEFAULT_FASTVLM_IMAGE,
            stage_tuning=_manifest_stage_tuning(manifest, fastvlm_stage_id),
        )
        if retrieval_stage_id not in {"embeddinggemma.cpu", "embeddinggemma.gpu"}:
            raise ValueError(
                "multimodal_rag retrieval stage must be embeddinggemma.cpu or embeddinggemma.gpu"
            )
        retrieval = _run_retrieval_stage(
            stage_id=retrieval_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_{retrieval_stage_id.replace('.', '_')}.log",
            accelerator="gpu" if retrieval_stage_id.endswith(".gpu") else "cpu",
            query="What hardware does the retrieved note say the vision encoder uses?\n",
        )
        retrieval_text = _format_retrieval_text(retrieval)
        hardware_prompt = _rag_hardware_prompt_spec(gemma_stage_id, retrieval_text)
        positive_prompt = _rag_positive_prompt_spec(gemma_stage_id, fastvlm.response_text)
        negative_prompt = _rag_negative_prompt_spec(fastvlm.response_text)
        primary_stage = _run_gemma_stage(
            stage_id=gemma_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_gemma_primary.log",
            prompt=hardware_prompt["prompt"],
            max_num_tokens=128,
            max_output_tokens=4,
            expected_output=hardware_prompt["expected_output"],
            constraint_regex=hardware_prompt.get("constraint_regex"),
            stage_tuning=_manifest_stage_tuning(manifest, gemma_stage_id),
        )
        positive_stage = _run_gemma_stage(
            stage_id=gemma_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_gemma_positive.log",
            prompt=positive_prompt["prompt"],
            max_num_tokens=128,
            max_output_tokens=4,
            expected_output=positive_prompt["expected_output"],
            constraint_regex=positive_prompt.get("constraint_regex"),
            stage_tuning=_manifest_stage_tuning(manifest, gemma_stage_id),
        )
        negative_stage = _run_gemma_stage(
            stage_id=gemma_stage_id,
            log_path=logs_dir / f"{manifest.manifest_id}_gemma_negative.log",
            prompt=negative_prompt["prompt"],
            max_num_tokens=128,
            max_output_tokens=4,
            expected_output=negative_prompt["expected_output"],
            constraint_regex=negative_prompt.get("constraint_regex"),
            stage_tuning=_manifest_stage_tuning(manifest, gemma_stage_id),
        )
        semantic_checks = [
            _semantic_check_from_stage(
                check_id="caption_mentions_man",
                stage_result=positive_stage,
                expected_output=positive_prompt["expected_output"],
            ),
            _semantic_check_from_stage(
                check_id="caption_mentions_dog",
                stage_result=negative_stage,
                expected_output=negative_prompt["expected_output"],
            ),
            _semantic_check_from_stage(
                check_id="vision_encoder_hardware",
                stage_result=primary_stage,
                expected_output=hardware_prompt["expected_output"],
            ),
        ]
        semantic_pass = all(check["pass"] for check in semantic_checks)
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="pass"
            if all(
                stage.status == "pass"
                for stage in (fastvlm, retrieval, primary_stage, positive_stage, negative_stage)
            )
            and semantic_pass
            else "fail",
            total_latency_ms=sum(
                float(stage.latency_ms or 0.0)
                for stage in (fastvlm, retrieval, primary_stage)
            ),
            output_text=primary_stage.response_text or "",
            stages=(fastvlm, retrieval, primary_stage, positive_stage, negative_stage),
            metadata={
                "primary_stage_ids": [fastvlm.stage_id, retrieval.stage_id, primary_stage.stage_id],
                "warm_preserved_stage_ids": [
                    fastvlm.stage_id,
                    retrieval.stage_id,
                    primary_stage.stage_id,
                ],
                "validation_stage_ids": [positive_stage.stage_id, negative_stage.stage_id],
                "primary_latency_ms": sum(
                    float(stage.latency_ms or 0.0)
                    for stage in (fastvlm, retrieval, primary_stage)
                ),
                "validation_latency_ms": float(positive_stage.latency_ms or 0.0)
                + float(negative_stage.latency_ms or 0.0),
                "caption": fastvlm.response_text,
                "retrieval_top_hit_title": retrieval.metadata.get("top_hit_title"),
                "semantic_expectation": "caption_yes_no_plus_retrieval_classification",
                "semantic_pass": semantic_pass,
                "semantic_checks": semantic_checks,
            },
        )

    raise ValueError(f"Unsupported workload_id for manifest pipeline execution: {manifest.workload_id}")


def _run_selected_workload(
    *,
    manifest: BenchmarkRunManifest,
    logs_dir: Path,
    stage_probe_results: dict[str, DeviceStageResult],
) -> DeviceWorkloadResult:
    if manifest.workload_id == "vlm_one_shot":
        fastvlm = stage_probe_results["fastvlm.npu"]
        positive_stage, positive_check = _run_semantic_probe(
            check_id="caption_mentions_man",
            log_path=logs_dir / "vlm_one_shot_gemma270_npu_positive.log",
            prompt=(
                f"Caption: {fastvlm.response_text}\n"
                "Does the caption describe a man? Reply exactly with yes or no."
            ),
            expected_output="yes",
            max_num_tokens=96,
            max_output_tokens=4,
        )
        negative_stage, negative_check = _run_semantic_probe(
            check_id="caption_mentions_dog",
            log_path=logs_dir / "vlm_one_shot_gemma270_npu_negative.log",
            prompt=(
                f"Caption: {fastvlm.response_text}\n"
                "Does the caption describe a dog? Reply exactly with yes or no."
            ),
            expected_output="no",
            max_num_tokens=96,
            max_output_tokens=4,
        )
        semantic_checks = [positive_check, negative_check]
        semantic_pass = all(check["pass"] for check in semantic_checks)
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="pass"
            if fastvlm.status == "pass"
            and positive_stage.status == "pass"
            and negative_stage.status == "pass"
            and semantic_pass
            else "fail",
            total_latency_ms=float(fastvlm.latency_ms or 0.0)
            + float(positive_stage.latency_ms or 0.0)
            + float(negative_stage.latency_ms or 0.0),
            output_text=fastvlm.response_text or "",
            stages=(fastvlm, positive_stage, negative_stage),
            metadata={
                "caption": fastvlm.response_text,
                "semantic_expectation": "grounded_yes_no_pair",
                "semantic_pass": semantic_pass,
                "semantic_checks": semantic_checks,
            },
        )

    if manifest.workload_id == "voice_assistant":
        whisper_stage_id = manifest.stages[0].stage_id
        whisper = stage_probe_results[whisper_stage_id]
        positive_stage, positive_check = _run_semantic_probe(
            check_id="statement_ends_with_fella",
            log_path=logs_dir / "voice_assistant_gemma270_npu_positive.log",
            prompt=(
                f"Transcript: {whisper.response_text}\n"
                "Statement: the transcript ends with fella. "
                "Is this statement true? Reply exactly with yes or no."
            ),
            expected_output="yes",
            max_num_tokens=64,
            max_output_tokens=4,
        )
        negative_stage, negative_check = _run_semantic_probe(
            check_id="contains_begin",
            log_path=logs_dir / "voice_assistant_gemma270_npu_negative.log",
            prompt=(
                f"Transcript: {whisper.response_text}\n"
                "Does the transcript contain the word begin? "
                "Reply exactly with yes or no."
            ),
            expected_output="no",
            max_num_tokens=64,
            max_output_tokens=4,
        )
        semantic_checks = [positive_check, negative_check]
        semantic_pass = all(check["pass"] for check in semantic_checks)
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="pass"
            if whisper.status == "pass"
            and positive_stage.status == "pass"
            and negative_stage.status == "pass"
            and semantic_pass
            else "fail",
            total_latency_ms=float(whisper.latency_ms or 0.0)
            + float(positive_stage.latency_ms or 0.0)
            + float(negative_stage.latency_ms or 0.0),
            output_text=positive_stage.response_text or "",
            stages=(whisper, positive_stage, negative_stage),
            metadata={
                "transcript": whisper.response_text,
                "semantic_expectation": "stable_yes_no_pair",
                "semantic_pass": semantic_pass,
                "semantic_checks": semantic_checks,
            },
        )

    if manifest.workload_id == "multimodal_rag":
        fastvlm = stage_probe_results["fastvlm.npu"]
        retrieval_stage_id = manifest.stages[1].stage_id
        retrieval = stage_probe_results[retrieval_stage_id]
        retrieval_text = "\n".join(
            f"- {hit['title']}: {hit['text']}"
            for hit in retrieval.metadata.get("hits", [])[:1]
            if isinstance(hit, dict)
        )
        caption_stage, caption_check = _run_semantic_probe(
            check_id="caption_mentions_man",
            log_path=logs_dir / "multimodal_rag_gemma270_npu_positive.log",
            prompt=(
                f"Caption: {fastvlm.response_text}\n"
                "Does the caption describe a man? Reply exactly with yes or no."
            ),
            expected_output="yes",
            max_num_tokens=128,
            max_output_tokens=4,
        )
        negative_stage, negative_check = _run_semantic_probe(
            check_id="caption_mentions_dog",
            log_path=logs_dir / "multimodal_rag_gemma270_npu_negative.log",
            prompt=(
                f"Caption: {fastvlm.response_text}\n"
                "Does the caption describe a dog? Reply exactly with yes or no."
            ),
            expected_output="no",
            max_num_tokens=128,
            max_output_tokens=4,
        )
        retrieval_stage, retrieval_check = _run_semantic_probe(
            check_id="vision_encoder_hardware",
            log_path=logs_dir / "multimodal_rag_gemma270_npu_hardware.log",
            prompt=(
                f"Retrieved note:\n{retrieval_text}\n"
                "What hardware does the retrieved note say the vision encoder uses? "
                "Reply with one word only: NPU or GPU."
            ),
            expected_output="NPU",
            max_num_tokens=128,
            max_output_tokens=4,
        )
        semantic_checks = [caption_check, negative_check, retrieval_check]
        semantic_pass = all(check["pass"] for check in semantic_checks)
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="pass"
            if all(
                stage.status == "pass"
                for stage in (
                    fastvlm,
                    retrieval,
                    caption_stage,
                    negative_stage,
                    retrieval_stage,
                )
            )
            and semantic_pass
            else "fail",
            total_latency_ms=sum(
                float(stage.latency_ms or 0.0)
                for stage in (
                    fastvlm,
                    retrieval,
                    caption_stage,
                    negative_stage,
                    retrieval_stage,
                )
            ),
            output_text=retrieval_stage.response_text or "",
            stages=(
                fastvlm,
                retrieval,
                caption_stage,
                negative_stage,
                retrieval_stage,
            ),
            metadata={
                "caption": fastvlm.response_text,
                "retrieval_top_hit_title": retrieval.metadata.get("top_hit_title"),
                "semantic_expectation": "caption_yes_no_plus_retrieval_classification",
                "semantic_pass": semantic_pass,
                "semantic_checks": semantic_checks,
            },
        )

    raise ValueError(f"Unsupported workload_id for live execution: {manifest.workload_id}")


def _run_live_device_quality_suite(
    *,
    logs_dir: Path,
    workload_results: list[DeviceWorkloadResult],
) -> dict[str, Any]:
    workload_by_id = {result.workload_id: result for result in workload_results}
    required_workload_ids = {"vlm_one_shot", "voice_assistant", "multimodal_rag"}
    missing = sorted(required_workload_ids - set(workload_by_id))
    if missing:
        raise RuntimeError(
            "Cannot build live-device quality suite because required workload results are missing: "
            f"{', '.join(missing)}"
        )

    cases: list[DeviceQualityCaseResult] = []
    for workload_id in ("vlm_one_shot", "voice_assistant", "multimodal_rag"):
        workload = workload_by_id[workload_id]
        stage_by_log = _stage_by_log_path(workload.stages)
        semantic_checks = workload.metadata.get("semantic_checks", [])
        if not isinstance(semantic_checks, list):
            raise RuntimeError(
                f"Workload {workload_id} is missing semantic_checks metadata required for the quality suite."
            )
        for semantic_check in semantic_checks:
            if not isinstance(semantic_check, dict):
                raise RuntimeError(
                    f"Workload {workload_id} has a malformed semantic check entry: {semantic_check!r}"
                )
            cases.append(
                _quality_case_from_semantic_check(
                    workload_id=workload_id,
                    semantic_check=semantic_check,
                    stage_by_log_path=stage_by_log,
                )
            )

    vlm = workload_by_id["vlm_one_shot"]
    extra_vlm_cases = [
        (
            "caption_mentions_suit",
            logs_dir / "vlm_quality_gemma270_npu_suit.log",
            f"Caption: {vlm.output_text}\nDoes the caption mention a suit? Reply exactly with yes or no.",
            "yes",
        ),
        (
            "caption_shirt_color",
            logs_dir / "vlm_quality_gemma270_npu_shirt_color.log",
            f"Caption: {vlm.output_text}\nWhat color shirt is mentioned? Reply with one word only: blue or red.",
            "blue",
        ),
    ]
    for check_id, log_path, prompt, expected_output in extra_vlm_cases:
        probe_stage, semantic_check = _run_semantic_probe(
            check_id=check_id,
            log_path=log_path,
            prompt=prompt,
            expected_output=expected_output,
            max_num_tokens=96,
            max_output_tokens=6,
        )
        cases.append(
            DeviceQualityCaseResult(
                case_id=f"vlm_one_shot.{check_id}",
                workload_id="vlm_one_shot",
                status=probe_stage.status if semantic_check["pass"] else "fail",
                expected_output=str(semantic_check["expected_output"]),
                observed_output=str(semantic_check["observed_output"]),
                latency_ms=probe_stage.latency_ms,
                backend=probe_stage.backend,
                log_path=probe_stage.log_path,
                metadata={"check_id": check_id, "source": "quality_suite_extra_probe"},
            )
        )

    case_dicts = [case.to_dict() for case in cases]
    workload_summary: list[dict[str, Any]] = []
    for workload_id in sorted({case.workload_id for case in cases}):
        workload_cases = [case for case in cases if case.workload_id == workload_id]
        workload_summary.append(
            {
                "workload_id": workload_id,
                "case_count": len(workload_cases),
                "pass_count": sum(case.status == "pass" for case in workload_cases),
                "all_pass": all(case.status == "pass" for case in workload_cases),
            }
        )

    return {
        "status": "pass" if all(case.status == "pass" for case in cases) else "fail",
        "case_count": len(cases),
        "pass_count": sum(case.status == "pass" for case in cases),
        "fail_count": sum(case.status != "pass" for case in cases),
        "workloads": workload_summary,
        "cases": case_dicts,
    }


def _run_live_device_gqa_slice(*, logs_dir: Path) -> dict[str, Any]:
    cases: list[dict[str, Any]] = []
    for sample in _load_curated_gqa_slice_samples():
        sample_id = str(sample["sample_id"])
        question = str(sample["question"])
        expected = str(sample["answer"]).strip().lower()
        result = _run_fastvlm_npu(
            log_path=logs_dir / f"gqa_slice_{sample_id}.log",
            image_host_path=Path(sample["image_path"]),
            prompt=(
                f"Question: {question} [image:{_FASTVLM_DEVICE_IMAGE}] "
                "Answer with one or two words only."
            ),
            max_output_tokens=6,
        )
        observed = _normalize_short_answer(result.response_text or "")
        cases.append(
            {
                "case_id": f"gqa.{sample_id}",
                "sample_id": sample_id,
                "question": question,
                "expected_output": expected,
                "observed_output": observed,
                "raw_output": result.response_text or "",
                "status": "pass" if observed == expected else "fail",
                "comparison_mode": "first_token_normalized",
                "latency_ms": result.latency_ms,
                "backend": result.backend,
                "log_path": result.log_path,
            }
        )
    return {
        "status": "pass" if all(case["status"] == "pass" for case in cases) else "fail",
        "case_count": len(cases),
        "pass_count": sum(case["status"] == "pass" for case in cases),
        "fail_count": sum(case["status"] != "pass" for case in cases),
        "cases": cases,
    }


def _run_live_device_gqa_study(*, logs_dir: Path) -> dict[str, Any]:
    matcher_name, answer_matcher = _load_gqa_answer_matcher()
    cases: list[dict[str, Any]] = []
    for sample in _load_gqa_study_samples():
        sample_id = str(sample["sample_id"])
        question = str(sample["question"])
        expected = str(sample["answer"]).strip().lower()
        result = _run_fastvlm_npu(
            log_path=logs_dir / f"gqa_study_{sample_id}.log",
            image_host_path=Path(sample["image_path"]),
            prompt=(
                f"Question: {question} [image:{_FASTVLM_DEVICE_IMAGE}] "
                "Answer with one or two words only."
            ),
            max_output_tokens=6,
        )
        observed = (result.response_text or "").strip()
        correct = bool(answer_matcher(observed, expected))
        cases.append(
            {
                "case_id": f"gqa_study.{sample_id}",
                "sample_id": sample_id,
                "question": question,
                "expected_output": expected,
                "observed_output": observed,
                "raw_output": result.response_text or "",
                "correct": correct,
                "status": "pass" if correct else "fail",
                "comparison_mode": "benchmark_gqa_matcher",
                "latency_ms": result.latency_ms,
                "backend": result.backend,
                "log_path": result.log_path,
            }
        )
    correct_count = sum(case["correct"] for case in cases)
    accuracy = correct_count / len(cases) if cases else 0.0
    return {
        "status": "pass"
        if cases and accuracy >= DEFAULT_GQA_STUDY_MINIMUM_ACCURACY
        else "fail",
        "case_count": len(cases),
        "correct_count": correct_count,
        "incorrect_count": len(cases) - correct_count,
        "accuracy": accuracy,
        "minimum_accuracy": DEFAULT_GQA_STUDY_MINIMUM_ACCURACY,
        "matcher": matcher_name,
        "cases": cases,
    }


def _run_fastvlm_npu(
    *,
    log_path: Path,
    image_host_path: Path,
    prompt: str | None = None,
    max_output_tokens: int = 16,
    max_visual_tokens: int = 96,
    cache_dir: str | None = None,
    disable_cache: bool = False,
) -> DeviceStageResult:
    if not image_host_path.is_file():
        raise FileNotFoundError(f"Missing FastVLM input image: {image_host_path}")
    _adb_push(image_host_path, _FASTVLM_DEVICE_IMAGE)
    if cache_dir is not None and not disable_cache:
        _adb_ensure_dir(cache_dir, log_path=log_path.with_name(f"{log_path.stem}_cache_dir.log"))
    resolved_prompt = prompt or f"Describe the person in one sentence. [image:{_FASTVLM_DEVICE_IMAGE}]"
    command = (
        f"cd {_FASTVLM_DEVICE_DIR} && "
        f"export LD_LIBRARY_PATH={shlex.quote(f'{_FASTVLM_DEVICE_DIR}:{_FASTVLM_DISPATCH_DIR}')} && "
        f"export ADSP_LIBRARY_PATH={shlex.quote(f'{_FASTVLM_HEXAGON_DIR};/vendor/dsp/cdsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp')} && "
        "export LITERT_LM_EVENT_MODE=1 && "
        "./litert_lm_advanced_main "
        "--backend=npu "
        "--vision_backend=npu "
        f"--model_path={shlex.quote(_FASTVLM_DEVICE_MODEL)} "
        f"--input_prompt={shlex.quote(resolved_prompt)} "
        "--max_num_tokens=256 "
        f"--max_output_tokens={max_output_tokens} "
        f"--max_visual_tokens={max_visual_tokens} "
        "--visual_token_pruning_strategy=prompt_conditioned_v1 "
        "--benchmark=1 "
        f"--litert_dispatch_lib_dir={shlex.quote(_FASTVLM_DISPATCH_DIR)}"
    )
    if cache_dir is not None:
        command += f" --cache_dir={shlex.quote(cache_dir)}"
    if disable_cache:
        command += " --disable_cache=true"
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=600)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, elapsed_ms / 1000.0, idle=_IDLE_BASELINE)
    parsed = parse_fastvlm_log(output)
    cache = parse_litert_lm_cache_observability(output)
    if parsed["error_messages"]:
        raise RuntimeError(
            "FastVLM NPU stage produced invalid output. "
            f"errors={parsed['error_messages']}. See log: {log_path}"
        )
    _validate_cache_expectation(
        cache=cache,
        cache_dir=cache_dir,
        disable_cache=disable_cache,
        log_path=log_path,
        stage_name="FastVLM NPU stage",
    )
    return DeviceStageResult(
        stage_id="fastvlm.npu",
        status="pass",
        backend="npu",
        latency_ms=elapsed_ms,
        response_text=str(parsed["response_text"]),
        log_path=str(log_path),
        metadata={
            **parsed,
            "cache": cache,
            "benchmark_latency_ms": float(parsed["latency_ms"]),
            "wall_latency_ms": elapsed_ms,
            **_energy_meta,
        },
    )


def _run_fastvlm_cpu(
    *,
    log_path: Path,
    image_host_path: Path,
    prompt: str | None = None,
    max_output_tokens: int = 16,
    max_visual_tokens: int = 96,
    cache_dir: str | None = None,
    disable_cache: bool = False,
) -> DeviceStageResult:
    if not image_host_path.is_file():
        raise FileNotFoundError(f"Missing FastVLM input image: {image_host_path}")
    _adb_push(image_host_path, _FASTVLM_DEVICE_IMAGE)
    if cache_dir is not None and not disable_cache:
        _adb_ensure_dir(cache_dir, log_path=log_path.with_name(f"{log_path.stem}_cache_dir.log"))
    resolved_prompt = prompt or f"Describe the person in one sentence. [image:{_FASTVLM_DEVICE_IMAGE}]"
    command = (
        f"cd {_FASTVLM_DEVICE_DIR} && "
        f"export LD_LIBRARY_PATH={shlex.quote(f'{_FASTVLM_DEVICE_DIR}:{_FASTVLM_DISPATCH_DIR}')} && "
        "export LITERT_LM_EVENT_MODE=1 && "
        "./litert_lm_advanced_main "
        "--backend=cpu "
        "--vision_backend=cpu "
        f"--model_path={shlex.quote(f'{_FASTVLM_DEVICE_DIR}/FastVLM-0.5B.litertlm')} "
        f"--input_prompt={shlex.quote(resolved_prompt)} "
        "--max_num_tokens=384 "
        f"--max_output_tokens={max_output_tokens} "
        f"--max_visual_tokens={max_visual_tokens} "
        "--visual_token_pruning_strategy=prompt_conditioned_v1 "
        "--benchmark=1 "
    )
    if cache_dir is not None:
        command += f" --cache_dir={shlex.quote(cache_dir)}"
    if disable_cache:
        command += " --disable_cache=true"
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=900)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, elapsed_ms / 1000.0, idle=_IDLE_BASELINE)
    parsed = parse_fastvlm_log(output)
    cache = parse_litert_lm_cache_observability(output)
    if parsed["error_messages"]:
        raise RuntimeError(
            "FastVLM CPU stage produced invalid output. "
            f"errors={parsed['error_messages']}. See log: {log_path}"
        )
    _validate_cache_expectation(
        cache=cache,
        cache_dir=cache_dir,
        disable_cache=disable_cache,
        log_path=log_path,
        stage_name="FastVLM CPU stage",
    )
    return DeviceStageResult(
        stage_id="fastvlm.cpu",
        status="pass",
        backend="cpu",
        latency_ms=elapsed_ms,
        response_text=str(parsed["response_text"]),
        log_path=str(log_path),
        metadata={
            **parsed,
            "cache": cache,
            "benchmark_latency_ms": float(parsed["latency_ms"]),
            "wall_latency_ms": elapsed_ms,
            **_energy_meta,
        },
    )


def _run_gemma1b_cpu(
    *,
    log_path: Path,
    prompt: str,
    max_num_tokens: int = 64,
    max_output_tokens: int = 4,
    expected_output: str | None = None,
    constraint_regex: str | None = None,
    num_cpu_threads: int | None = None,
    cache_dir: str | None = None,
    disable_cache: bool = False,
) -> DeviceStageResult:
    if cache_dir is not None and not disable_cache:
        _adb_ensure_dir(cache_dir, log_path=log_path.with_name(f"{log_path.stem}_cache_dir.log"))
    ld_library_path = shlex.quote(f"{_GEMMA1B_ROOT}:{_GEMMA_MATRIX_RUNTIME}")
    command = (
        f"cd {_GEMMA1B_ROOT} && "
        f"export LD_LIBRARY_PATH={ld_library_path} && "
        "export LITERT_LM_EVENT_MODE=1 && "
        "./litert_lm_advanced_main "
        "--backend=cpu "
        f"--model_path={shlex.quote(_GEMMA1B_CPU_MODEL)} "
        f"--input_prompt={shlex.quote(prompt)} "
        f"--max_num_tokens={max_num_tokens} "
        f"--max_output_tokens={max_output_tokens}"
    )
    if expected_output is not None:
        command += f" --expected_output={shlex.quote(expected_output)}"
    if constraint_regex:
        command += f" --constraint_regex={shlex.quote(constraint_regex)}"
    if num_cpu_threads is not None:
        if num_cpu_threads <= 0:
            raise ValueError(f"num_cpu_threads must be positive, got {num_cpu_threads}")
        command += f" --num_cpu_threads={num_cpu_threads}"
    if cache_dir is not None:
        command += f" --cache_dir={shlex.quote(cache_dir)}"
    if disable_cache:
        command += " --disable_cache=true"
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=900)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    parsed = parse_litert_lm_event_log(output)
    cache = parse_litert_lm_cache_observability(output)
    if parsed["error_messages"]:
        raise RuntimeError(
            "Gemma 1B CPU stage produced invalid output. "
            f"errors={parsed['error_messages']}. See log: {log_path}"
        )
    _validate_cache_expectation(
        cache=cache,
        cache_dir=cache_dir,
        disable_cache=disable_cache,
        log_path=log_path,
        stage_name="Gemma 1B CPU stage",
    )
    return DeviceStageResult(
        stage_id="gemma1b.cpu",
        status="pass",
        backend="cpu",
        latency_ms=elapsed_ms,
        response_text=str(parsed["response_text"]),
        log_path=str(log_path),
        metadata={
            "wall_latency_ms": elapsed_ms,
            "num_cpu_threads": num_cpu_threads,
            "cache": cache,
            **parsed,
        },
    )


def _run_gemma1b_npu(
    *,
    log_path: Path,
    prompt: str,
    max_num_tokens: int = 64,
    max_output_tokens: int = 4,
    expected_output: str | None = None,
    constraint_regex: str | None = None,
    env_exports: dict[str, str] | None = None,
    cache_dir: str | None = None,
    disable_cache: bool = False,
) -> DeviceStageResult:
    if cache_dir is not None and not disable_cache:
        _adb_ensure_dir(cache_dir, log_path=log_path.with_name(f"{log_path.stem}_cache_dir.log"))
    ld_library_path = shlex.quote(f"{_GEMMA_MATRIX_ROOT}/bin:{_GEMMA_MATRIX_RUNTIME}")
    adsp_library_path = shlex.quote(
        (
            f"{_GEMMA_MATRIX_HEXAGON};/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;"
            "/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp"
        )
    )
    env_export_snippet = ""
    if env_exports:
        for env_name, env_value in env_exports.items():
            env_export_snippet += f"export {env_name}={shlex.quote(env_value)} && "
    command = (
        f"cd {_GEMMA1B_ROOT} && "
        f"export LD_LIBRARY_PATH={ld_library_path} && "
        f"export ADSP_LIBRARY_PATH={adsp_library_path} && "
        "export LITERT_LM_EVENT_MODE=1 && "
        "export LITERT_LM_NPU_AUX_BACKEND=cpu && "
        "export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && "
        "export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && "
        f"{env_export_snippet}"
        f"{shlex.quote(_GEMMA_MATRIX_BIN)} "
        "--backend=npu "
        f"--model_path={shlex.quote(_GEMMA1B_NPU_MODEL)} "
        f"--litert_dispatch_lib_dir={shlex.quote(_GEMMA_MATRIX_RUNTIME)} "
        f"--input_prompt={shlex.quote(prompt)} "
        f"--max_num_tokens={max_num_tokens} "
        f"--max_output_tokens={max_output_tokens}"
    )
    if expected_output is not None:
        command += f" --expected_output={shlex.quote(expected_output)}"
    if constraint_regex:
        command += f" --constraint_regex={shlex.quote(constraint_regex)}"
    if cache_dir is not None:
        command += f" --cache_dir={shlex.quote(cache_dir)}"
    if disable_cache:
        command += " --disable_cache=true"
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=900)
    stats = _parse_npu_latency_stats(output)
    parsed = parse_litert_lm_event_log(output)
    cache = parse_litert_lm_cache_observability(output)
    if parsed["error_messages"]:
        raise RuntimeError(
            "Gemma 1B NPU stage produced invalid output. "
            f"errors={parsed['error_messages']}. See log: {log_path}"
        )
    _validate_cache_expectation(
        cache=cache,
        cache_dir=cache_dir,
        disable_cache=disable_cache,
        log_path=log_path,
        stage_name="Gemma 1B NPU stage",
    )
    return DeviceStageResult(
        stage_id="gemma1b.npu",
        status="pass",
        backend="npu",
        latency_ms=stats["total_latency_ms"],
        response_text=str(parsed["response_text"]),
        log_path=str(log_path),
        metadata={**stats, **parsed, "env_exports": env_exports or {}, "cache": cache},
    )


def _run_gemma270_cpu(
    *,
    log_path: Path,
    prompt: str,
    max_num_tokens: int = 32,
    max_output_tokens: int = 4,
    expected_output: str | None = "OK",
    constraint_regex: str | None = None,
    num_cpu_threads: int | None = None,
    cache_dir: str | None = None,
    disable_cache: bool = False,
) -> DeviceStageResult:
    if cache_dir is not None and not disable_cache:
        _adb_ensure_dir(cache_dir, log_path=log_path.with_name(f"{log_path.stem}_cache_dir.log"))
    ld_library_path = shlex.quote(f"{_GEMMA_MATRIX_ROOT}/bin:{_GEMMA_MATRIX_RUNTIME}")
    command = (
        f"cd {_GEMMA_MATRIX_ROOT} && "
        f"export LD_LIBRARY_PATH={ld_library_path} && "
        "export LITERT_LM_EVENT_MODE=1 && "
        "./bin/litert_lm_advanced_main "
        "--backend=cpu "
        f"--model_path={shlex.quote(_GEMMA270_CPU_MODEL)} "
        f"--input_prompt={shlex.quote(prompt)} "
        f"--max_num_tokens={max_num_tokens} "
        f"--max_output_tokens={max_output_tokens}"
    )
    if expected_output is not None:
        command += f" --expected_output={shlex.quote(expected_output)}"
    if constraint_regex:
        command += f" --constraint_regex={shlex.quote(constraint_regex)}"
    if num_cpu_threads is not None:
        if num_cpu_threads <= 0:
            raise ValueError(f"num_cpu_threads must be positive, got {num_cpu_threads}")
        command += f" --num_cpu_threads={num_cpu_threads}"
    if cache_dir is not None:
        command += f" --cache_dir={shlex.quote(cache_dir)}"
    if disable_cache:
        command += " --disable_cache=true"
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=300)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, elapsed_ms / 1000.0, idle=_IDLE_BASELINE)
    parsed = parse_litert_lm_event_log(output)
    cache = parse_litert_lm_cache_observability(output)
    if parsed["error_messages"]:
        raise RuntimeError(
            "Gemma 270 CPU stage produced invalid output. "
            f"errors={parsed['error_messages']}. See log: {log_path}"
        )
    _validate_cache_expectation(
        cache=cache,
        cache_dir=cache_dir,
        disable_cache=disable_cache,
        log_path=log_path,
        stage_name="Gemma 270 CPU stage",
    )
    return DeviceStageResult(
        stage_id="gemma270.cpu",
        status="pass",
        backend="cpu",
        latency_ms=elapsed_ms,
        response_text=str(parsed["response_text"]),
        log_path=str(log_path),
        metadata={
            "wall_latency_ms": elapsed_ms,
            "num_cpu_threads": num_cpu_threads,
            "cache": cache,
            **parsed,
            **_energy_meta,
        },
    )


def _run_gemma270_npu(
    *,
    log_path: Path,
    prompt: str,
    max_num_tokens: int = 32,
    max_output_tokens: int = 4,
    expected_output: str | None = "OK",
    constraint_regex: str | None = None,
    env_exports: dict[str, str] | None = None,
    cache_dir: str | None = None,
    disable_cache: bool = False,
) -> DeviceStageResult:
    if cache_dir is not None and not disable_cache:
        _adb_ensure_dir(cache_dir, log_path=log_path.with_name(f"{log_path.stem}_cache_dir.log"))
    ld_library_path = shlex.quote(f"{_GEMMA_MATRIX_ROOT}/bin:{_GEMMA_MATRIX_RUNTIME}")
    adsp_library_path = shlex.quote(
        (
            f"{_GEMMA_MATRIX_HEXAGON};/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;"
            "/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp"
        )
    )
    env_export_snippet = ""
    if env_exports:
        for env_name, env_value in env_exports.items():
            env_export_snippet += (
                f"export {env_name}={shlex.quote(env_value)} && "
            )
    command = (
        f"cd {_GEMMA_MATRIX_ROOT} && "
        f"export LD_LIBRARY_PATH={ld_library_path} && "
        f"export ADSP_LIBRARY_PATH={adsp_library_path} && "
        "export LITERT_LM_EVENT_MODE=1 && "
        "export LITERT_LM_NPU_AUX_BACKEND=cpu && "
        "export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && "
        "export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && "
        f"{env_export_snippet}"
        "./bin/litert_lm_advanced_main "
        "--backend=npu "
        f"--model_path={shlex.quote(_GEMMA270_NPU_MODEL)} "
        f"--litert_dispatch_lib_dir={shlex.quote(_GEMMA_MATRIX_RUNTIME)} "
        f"--input_prompt={shlex.quote(prompt)} "
        f"--max_num_tokens={max_num_tokens} "
        f"--max_output_tokens={max_output_tokens}"
    )
    if expected_output is not None:
        command += f" --expected_output={shlex.quote(expected_output)}"
    if constraint_regex:
        command += f" --constraint_regex={shlex.quote(constraint_regex)}"
    if cache_dir is not None:
        command += f" --cache_dir={shlex.quote(cache_dir)}"
    if disable_cache:
        command += " --disable_cache=true"
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    _wall_start = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=300)
    _wall_elapsed_s = time.monotonic() - _wall_start
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, _wall_elapsed_s, idle=_IDLE_BASELINE)
    stats = _parse_npu_latency_stats(output)
    parsed = parse_litert_lm_event_log(output)
    cache = parse_litert_lm_cache_observability(output)
    if parsed["error_messages"]:
        raise RuntimeError(
            "Gemma 270 NPU stage produced invalid output. "
            f"errors={parsed['error_messages']}. See log: {log_path}"
        )
    _validate_cache_expectation(
        cache=cache,
        cache_dir=cache_dir,
        disable_cache=disable_cache,
        log_path=log_path,
        stage_name="Gemma 270 NPU stage",
    )
    return DeviceStageResult(
        stage_id="gemma270.npu",
        status="pass",
        backend="npu",
        latency_ms=stats["total_latency_ms"],
        response_text=str(parsed["response_text"]),
        log_path=str(log_path),
        metadata={**stats, **parsed, "env_exports": env_exports or {}, "cache": cache, **_energy_meta},
    )


def _run_retrieval_stage(
    *,
    stage_id: str,
    log_path: Path,
    accelerator: str,
    query: str,
) -> DeviceStageResult:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
        handle.write(query)
        query_host_path = Path(handle.name)
    query_device_path = f"{_RETRIEVAL_ROOT}/query_live_{accelerator}.txt"
    try:
        _adb_push(query_host_path, query_device_path)
    finally:
        query_host_path.unlink(missing_ok=True)

    if accelerator == "gpu":
        command = (
            f"cd {_RETRIEVAL_ROOT} && "
            f"export LD_LIBRARY_PATH={shlex.quote(f'{_RETRIEVAL_GPU_LIBS}:{_RETRIEVAL_ROOT}')} && "
            f"{_RETRIEVAL_BINARY} --mode=retrieve --accelerator=gpu "
            f"--runtime_library_dir={shlex.quote(_RETRIEVAL_GPU_LIBS)} "
            f"--model_path={shlex.quote(_RETRIEVAL_MODEL)} "
            f"--tokenizer_path={shlex.quote(_RETRIEVAL_TOKENIZER)} "
            f"--kb_path={shlex.quote(_RETRIEVAL_KB)} "
            f"--query_path={shlex.quote(query_device_path)} "
            "--top_k=2"
        )
    else:
        command = (
            f"cd {_RETRIEVAL_ROOT} && "
            f"{_RETRIEVAL_BINARY} --mode=retrieve --accelerator=cpu "
            f"--model_path={shlex.quote(_RETRIEVAL_MODEL)} "
            f"--tokenizer_path={shlex.quote(_RETRIEVAL_TOKENIZER)} "
            f"--kb_path={shlex.quote(_RETRIEVAL_KB)} "
            f"--query_path={shlex.quote(query_device_path)} "
            "--top_k=2"
        )
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=300)
    parsed = parse_retrieval_output(output)
    return DeviceStageResult(
        stage_id=stage_id,
        status="pass",
        backend=accelerator,
        latency_ms=float(parsed["latency_ms"]),
        response_text=str(parsed.get("top_hit_text") or ""),
        log_path=str(log_path),
        metadata=parsed,
    )


def _run_whisper_bundle(
    *,
    log_path: Path,
    app_apk_path: Path,
    test_apk_path: Path,
) -> dict[str, Any]:
    _ensure_whisper_instrumentation(app_apk_path=app_apk_path, test_apk_path=test_apk_path)
    _reset_whisper_app_state(log_path=log_path.with_name("whisper_app_reset.log"))
    subprocess.run(
        ["adb", "logcat", "-c"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    instrumentation = subprocess.run(
        [
            "adb",
            "shell",
            "am",
            "instrument",
            "-w",
            "-e",
            "class",
            _WHISPER_TEST_CLASS,
            _WHISPER_INSTRUMENTATION,
        ],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        timeout=300,
        check=False,
    )
    logcat_dump = subprocess.run(
        [
            "adb",
            "logcat",
            "-d",
            "-v",
            "brief",
        ],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    combined_output = "\n".join(
        [
            "== instrumentation stdout ==",
            instrumentation.stdout,
            "== instrumentation stderr ==",
            instrumentation.stderr,
            "== logcat dump ==",
            logcat_dump.stdout,
        ]
    )
    log_path.write_text(combined_output, encoding="utf-8")
    if instrumentation.returncode != 0:
        raise RuntimeError(
            "Whisper instrumentation failed after explicit app-state reset. "
            f"rc={instrumentation.returncode}. See log: {log_path}. "
            "Remediation: inspect the captured logcat for native crash or dependency-init failure."
        )
    try:
        return parse_whisper_instrumentation_output(combined_output)
    except ValueError as exc:
        raise RuntimeError(
            "Whisper instrumentation completed but did not emit both CPU and NPU transcript lines "
            f"after explicit app-state reset. See log: {log_path}. Remediation: inspect the "
            "captured logcat for partial execution, native crashes, or missing model seeds."
        ) from exc


def _reset_whisper_app_state(*, log_path: Path) -> None:
    timeout_seconds = 15
    try:
        force_stop = subprocess.run(
            ["adb", "shell", "am", "force-stop", _WHISPER_APP_PACKAGE],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
            check=False,
            timeout=timeout_seconds,
        )
        clear_result = subprocess.run(
            ["adb", "shell", "pm", "clear", _WHISPER_APP_PACKAGE],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
            check=False,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        timed_out_command = " ".join(str(part) for part in exc.cmd)
        log_path.write_text(
            "\n".join(
                [
                    f"Timed out while resetting Whisper app state: {timed_out_command}",
                    f"timeout={timeout_seconds}",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        raise RuntimeError(
            "Timed out while resetting Whisper app state before instrumentation. "
            f"See log: {log_path}. Remediation: inspect device app state or rerun after adb reconnect."
        ) from exc
    combined_output = "\n".join(
        [
            "== am force-stop stdout ==",
            force_stop.stdout,
            "== am force-stop stderr ==",
            force_stop.stderr,
            "== pm clear stdout ==",
            clear_result.stdout,
            "== pm clear stderr ==",
            clear_result.stderr,
        ]
    )
    log_path.write_text(combined_output, encoding="utf-8")
    if clear_result.returncode != 0 or "Success" not in clear_result.stdout:
        raise RuntimeError(
            "Failed to reset Whisper app state before instrumentation. "
            f"See log: {log_path}. Remediation: inspect adb shell pm clear output and device app state."
        )


def _ensure_whisper_instrumentation(*, app_apk_path: Path, test_apk_path: Path) -> None:
    instrumentation_output = subprocess.run(
        ["adb", "shell", "pm", "list", "instrumentation"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if _WHISPER_INSTRUMENTATION in instrumentation_output.stdout:
        return
    if not app_apk_path.is_file():
        raise FileNotFoundError(
            f"Missing app APK for Whisper instrumentation install: {app_apk_path}"
        )
    if not test_apk_path.is_file():
        raise FileNotFoundError(
            f"Missing androidTest APK for Whisper instrumentation install: {test_apk_path}"
        )
    _run_host_command(
        f"adb install -r {shlex.quote(str(app_apk_path))}",
        log_path=app_apk_path.parent / "install_app_debug.log",
        timeout_sec=300,
    )
    _run_host_command(
        f"adb install -r {shlex.quote(str(test_apk_path))}",
        log_path=test_apk_path.parent / "install_app_debug_androidTest.log",
        timeout_sec=300,
    )
    verify_output = subprocess.run(
        ["adb", "shell", "pm", "list", "instrumentation"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if _WHISPER_INSTRUMENTATION not in verify_output.stdout:
        raise RuntimeError(
            "Whisper instrumentation is still not installed after adb install. "
            "Remediation: inspect app/test APK compatibility and adb install output."
        )


def _parse_npu_latency_stats(output_text: str) -> dict[str, float]:
    prefill_match = re.search(r"Total prefill latency \[us\]: (?P<value>\d+)", output_text)
    decode_match = re.search(r"Total decode latency \[us\]: (?P<value>\d+)", output_text)
    if not prefill_match or not decode_match:
        raise ValueError("Missing NPU latency stats block in Gemma output")
    prefill_us = float(prefill_match.group("value"))
    decode_us = float(decode_match.group("value"))
    return {
        "prefill_us": prefill_us,
        "decode_us": decode_us,
        "total_latency_ms": (prefill_us + decode_us) / 1000.0,
    }


def _write_live_device_report(*, output_dir: Path, report: dict[str, Any]) -> None:
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# KnobPilot Live Device Report",
        "",
        f"- status: `{report['status']}`",
        f"- device serial: `{report['device_serial']}`",
        "",
        "## Workloads",
        "",
    ]
    for workload in report["workloads"]:
        lines.extend(
            [
                f"### {workload['workload_id']}",
                "",
                f"- manifest: `{workload['manifest_id']}`",
                f"- status: `{workload['status']}`",
                f"- total latency ms: `{workload['total_latency_ms']}`",
                f"- output: `{workload['output_text']}`",
                "",
            ]
        )
    quality_suite = report.get("quality_suite")
    if isinstance(quality_suite, dict):
        quality_cases = [
            case for case in quality_suite.get("cases", []) if isinstance(case, dict)
        ]
        lines.extend(
            [
                "## Quality Suite",
                "",
                f"- status: `{quality_suite['status']}`",
                f"- case count: `{quality_suite.get('case_count', len(quality_cases))}`",
                f"- pass count: `{quality_suite.get('pass_count', sum(case.get('status') == 'pass' for case in quality_cases))}`",
                f"- fail count: `{quality_suite.get('fail_count', sum(case.get('status') != 'pass' for case in quality_cases))}`",
                "",
            ]
        )
        for case in quality_cases:
            lines.append(
                f"- `{case['case_id']}`: `{case['status']}` "
                f"expected=`{case.get('expected_output', '')}` observed=`{case.get('observed_output', '')}`"
            )
        lines.append("")
    gqa_slice = report.get("gqa_slice")
    if isinstance(gqa_slice, dict):
        gqa_cases = [case for case in gqa_slice.get("cases", []) if isinstance(case, dict)]
        lines.extend(
            [
                "## GQA Slice",
                "",
                f"- status: `{gqa_slice['status']}`",
                f"- case count: `{gqa_slice.get('case_count', len(gqa_cases))}`",
                f"- pass count: `{gqa_slice.get('pass_count', sum(case.get('status') == 'pass' for case in gqa_cases))}`",
                f"- fail count: `{gqa_slice.get('fail_count', sum(case.get('status') != 'pass' for case in gqa_cases))}`",
                "",
            ]
        )
        for case in gqa_cases:
            lines.append(
                f"- `{case['case_id']}`: `{case['status']}` "
                f"expected=`{case.get('expected_output', '')}` observed=`{case.get('observed_output', '')}`"
            )
        lines.append("")
    gqa_study = report.get("gqa_study")
    if isinstance(gqa_study, dict):
        study_cases = [case for case in gqa_study.get("cases", []) if isinstance(case, dict)]
        lines.extend(
            [
                "## GQA Study",
                "",
                f"- status: `{gqa_study['status']}`",
                f"- case count: `{gqa_study.get('case_count', len(study_cases))}`",
                f"- correct count: `{gqa_study.get('correct_count', sum(case.get('correct') for case in study_cases))}`",
                f"- incorrect count: `{gqa_study.get('incorrect_count', sum(not case.get('correct') for case in study_cases))}`",
                f"- accuracy: `{gqa_study.get('accuracy', 0.0)}`",
                f"- minimum accuracy: `{gqa_study.get('minimum_accuracy', 0.0)}`",
                f"- matcher: `{gqa_study.get('matcher', '')}`",
                "",
            ]
        )
        for case in study_cases:
            lines.append(
                f"- `{case['case_id']}`: correct=`{case.get('correct', False)}` "
                f"expected=`{case.get('expected_output', '')}` observed=`{case.get('observed_output', '')}`"
            )
        lines.append("")
    lines.extend(["## Stage Probes", ""])
    for stage in report["stage_probes"]:
        lines.append(
            f"- `{stage['stage_id']}`: `{stage['status']}` latency_ms=`{stage['latency_ms']}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (output_dir / "report.html").write_text(
        "\n".join(
            [
                "<!doctype html>",
                "<html lang=\"en\">",
                "<head><meta charset=\"utf-8\"><title>KnobPilot live device report</title></head>",
                "<body>",
                "<h1>KnobPilot Live Device Report</h1>",
                f"<p>Status: <strong>{report['status']}</strong></p>",
                f"<p>Device serial: <code>{report['device_serial']}</code></p>",
                "<h2>Workloads</h2>",
                "<ul>",
                *[
                    (
                        f"<li><code>{workload['workload_id']}</code>: "
                        f"<code>{workload['manifest_id']}</code>, "
                        f"status=<strong>{workload['status']}</strong>, "
                        f"latency_ms=<code>{workload['total_latency_ms']}</code>, "
                        f"output=<code>{workload['output_text']}</code></li>"
                    )
                    for workload in report["workloads"]
                ],
                "</ul>",
                (
                    "<h2>Quality Suite</h2><ul>"
                    + "".join(
                        (
                            f"<li><code>{case['case_id']}</code>: "
                            f"<strong>{case['status']}</strong>, "
                            f"expected=<code>{case.get('expected_output', '')}</code>, "
                            f"observed=<code>{case.get('observed_output', '')}</code></li>"
                        )
                        for case in report.get("quality_suite", {}).get("cases", [])
                    )
                    + "</ul>"
                )
                if isinstance(report.get("quality_suite"), dict)
                else "",
                (
                    "<h2>GQA Slice</h2><ul>"
                    + "".join(
                        (
                            f"<li><code>{case['case_id']}</code>: "
                            f"<strong>{case['status']}</strong>, "
                            f"expected=<code>{case.get('expected_output', '')}</code>, "
                            f"observed=<code>{case.get('observed_output', '')}</code></li>"
                        )
                        for case in report.get("gqa_slice", {}).get("cases", [])
                    )
                    + "</ul>"
                )
                if isinstance(report.get("gqa_slice"), dict)
                else "",
                (
                    "<h2>GQA Study</h2><ul>"
                    + "".join(
                        (
                            f"<li><code>{case['case_id']}</code>: "
                            f"correct=<strong>{case.get('correct', False)}</strong>, "
                            f"expected=<code>{case.get('expected_output', '')}</code>, "
                            f"observed=<code>{case.get('observed_output', '')}</code></li>"
                        )
                        for case in report.get("gqa_study", {}).get("cases", [])
                    )
                    + "</ul>"
                )
                if isinstance(report.get("gqa_study"), dict)
                else "",
                "<h2>Stage Probes</h2>",
                "<ul>",
                *[
                    (
                        f"<li><code>{stage['stage_id']}</code>: "
                        f"<strong>{stage['status']}</strong>, "
                        f"latency_ms=<code>{stage['latency_ms']}</code></li>"
                    )
                    for stage in report["stage_probes"]
                ],
                "</ul>",
                "</body>",
                "</html>",
                "",
            ]
        ),
        encoding="utf-8",
    )


def _write_live_device_holdout_report(*, output_dir: Path, report: dict[str, Any]) -> None:
    (output_dir / "holdout_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# KnobPilot Live Device Holdout Report",
        "",
        f"- status: `{report['status']}`",
        f"- repeat count: `{report['repeat_count']}`",
        f"- pass count: `{report['pass_count']}`",
        f"- fail count: `{report['fail_count']}`",
        f"- device serials: `{report['device_serials']}`",
        "",
        "## Runs",
        "",
    ]
    for run in report["runs"]:
        lines.append(f"- `{run['run_id']}`: `{run['status']}` device=`{run['device_serial']}`")
    lines.extend(["", "## Workloads", ""])
    for workload in report["workloads"]:
        lines.extend(
            [
                f"### {workload['workload_id']}",
                "",
                f"- pass count: `{workload['pass_count']}` / `{workload['repeat_count']}`",
                f"- all pass: `{workload['all_pass']}`",
                f"- stable output: `{workload['stable_output']}`",
                f"- semantic pass count: `{workload['semantic_pass_count']}` / `{workload['repeat_count']}`",
                f"- all semantic pass: `{workload['all_semantic_pass']}`",
                f"- latency mean ms: `{workload['latency_ms']['mean']}`",
                f"- latency min ms: `{workload['latency_ms']['min']}`",
                f"- latency max ms: `{workload['latency_ms']['max']}`",
                "",
            ]
        )
    lines.extend(["## Stage Probes", ""])
    for stage in report["stage_probes"]:
        lines.append(
            f"- `{stage['stage_id']}`: pass_count=`{stage['pass_count']}` / `{stage['repeat_count']}`, "
            f"all_pass=`{stage['all_pass']}`, stable_output=`{stage['stable_output']}`, "
            f"mean_latency_ms=`{stage['latency_ms']['mean']}`"
        )
    quality_suite = report.get("quality_suite")
    if isinstance(quality_suite, dict):
        quality_cases = [
            case for case in quality_suite.get("cases", []) if isinstance(case, dict)
        ]
        lines.extend(["", "## Quality Suite", ""])
        lines.extend(
            [
                f"- status: `{quality_suite['status']}`",
                f"- case count: `{quality_suite.get('case_count', len(quality_cases))}`",
                f"- pass count: `{quality_suite.get('pass_count', sum(case.get('pass_count', 0) for case in quality_cases))}`",
                f"- fail count: `{quality_suite.get('fail_count', sum(case.get('repeat_count', 0) - case.get('pass_count', 0) for case in quality_cases))}`",
                "",
            ]
        )
        for case in quality_cases:
            lines.append(
                f"- `{case['case_id']}`: pass_count=`{case['pass_count']}` / `{case['repeat_count']}`, "
                f"all_pass=`{case['all_pass']}`, stable_output=`{case['stable_output']}`"
            )
    gqa_slice = report.get("gqa_slice")
    if isinstance(gqa_slice, dict):
        gqa_cases = [case for case in gqa_slice.get("cases", []) if isinstance(case, dict)]
        lines.extend(["", "## GQA Slice", ""])
        lines.extend(
            [
                f"- status: `{gqa_slice['status']}`",
                f"- case count: `{gqa_slice.get('case_count', len(gqa_cases))}`",
                f"- pass count: `{gqa_slice.get('pass_count', sum(case.get('pass_count', 0) for case in gqa_cases))}`",
                f"- fail count: `{gqa_slice.get('fail_count', sum(case.get('repeat_count', 0) - case.get('pass_count', 0) for case in gqa_cases))}`",
                "",
            ]
        )
        for case in gqa_cases:
            lines.append(
                f"- `{case['case_id']}`: pass_count=`{case['pass_count']}` / `{case['repeat_count']}`, "
                f"all_pass=`{case['all_pass']}`, stable_output=`{case['stable_output']}`"
            )
    gqa_study = report.get("gqa_study")
    if isinstance(gqa_study, dict):
        study_cases = [case for case in gqa_study.get("cases", []) if isinstance(case, dict)]
        lines.extend(["", "## GQA Study", ""])
        lines.extend(
            [
                f"- status: `{gqa_study['status']}`",
                f"- case count: `{gqa_study.get('case_count', len(study_cases))}`",
                f"- minimum accuracy: `{gqa_study.get('minimum_accuracy', 0.0)}`",
                f"- accuracy mean: `{gqa_study.get('accuracy_mean', 0.0)}`",
                f"- accuracy min: `{gqa_study.get('accuracy_min', 0.0)}`",
                f"- accuracy max: `{gqa_study.get('accuracy_max', 0.0)}`",
                "",
            ]
        )
        for run in gqa_study.get("runs", []):
            if not isinstance(run, dict):
                continue
            lines.append(
                f"- run `{run.get('run_id', '')}`: status=`{run.get('status', '')}` "
                f"accuracy=`{run.get('accuracy', 0.0)}` correct_count=`{run.get('correct_count', 0)}`"
            )
        if study_cases:
            lines.append("")
        for case in study_cases:
            lines.append(
                f"- `{case['case_id']}`: correct_count=`{case.get('correct_count', 0)}` / `{case.get('repeat_count', 0)}`, "
                f"stable_output=`{case.get('stable_output', False)}`, stable_correctness=`{case.get('stable_correctness', False)}`"
            )
    (output_dir / "holdout_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _run_adb_shell(command: str, *, log_path: Path, timeout_sec: int) -> str:
    return _run_host_command(
        f"adb shell {shlex.quote(command)}",
        log_path=log_path,
        timeout_sec=timeout_sec,
    )


def _run_host_command(command: str, *, log_path: Path, timeout_sec: int) -> str:
    result = subprocess.run(
        ["bash", "-lc", f"{command} 2>&1"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        timeout=timeout_sec,
        check=False,
    )
    output = result.stdout
    log_path.write_text(output, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed with rc={result.returncode}: {command}\n"
            f"See log: {log_path}"
        )
    return output


def _adb_push(host_path: Path, device_path: str) -> None:
    result = subprocess.run(
        ["adb", "push", str(host_path), device_path],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"adb push failed: src={host_path} dst={device_path} stderr={result.stderr.strip()}"
        )


def _adb_reset_dir(device_path: str, *, log_path: Path) -> None:
    quoted_path = shlex.quote(device_path)
    _run_adb_shell(
        f"rm -rf {quoted_path} && mkdir -p {quoted_path}",
        log_path=log_path,
        timeout_sec=60,
    )


def _adb_ensure_dir(device_path: str, *, log_path: Path) -> None:
    quoted_path = shlex.quote(device_path)
    _run_adb_shell(
        f"mkdir -p {quoted_path}",
        log_path=log_path,
        timeout_sec=60,
    )


def _validate_cache_expectation(
    *,
    cache: dict[str, Any],
    cache_dir: str | None,
    disable_cache: bool,
    log_path: Path,
    stage_name: str,
) -> None:
    observed_cache_dir = cache.get("cache_dir")
    if disable_cache:
        if observed_cache_dir != ":nocache":
            raise RuntimeError(
                f"{stage_name} requested disable_cache but observed cache_dir={observed_cache_dir!r}. "
                f"See log: {log_path}"
            )
        return
    if cache_dir is None:
        return
    if observed_cache_dir != cache_dir:
        raise RuntimeError(
            f"{stage_name} requested cache_dir={cache_dir!r} but observed cache_dir={observed_cache_dir!r}. "
            f"See log: {log_path}"
        )


def _ensure_device_connected() -> None:
    result = subprocess.run(
        ["adb", "devices"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    devices = [
        line.split()[0]
        for line in result.stdout.splitlines()
        if "\tdevice" in line and not line.startswith("List of devices")
    ]
    if not devices:
        raise RuntimeError("No adb device connected. Remediation: reconnect the SM8750 device.")


def _device_serial() -> str:
    result = subprocess.run(
        ["adb", "devices"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    for line in result.stdout.splitlines():
        if "\tdevice" in line and not line.startswith("List of devices"):
            return line.split()[0]
    return "unknown"
