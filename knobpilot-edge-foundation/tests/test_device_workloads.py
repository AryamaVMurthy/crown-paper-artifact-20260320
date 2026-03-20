import sys
import pathlib
import subprocess
import contextlib
from datetime import datetime, timedelta
import tempfile
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.acceptance import AcceptanceReport, build_end_to_end_acceptance_report
from executor.device_workloads import (
    DeviceStageResult,
    DeviceWorkloadResult,
    _acquire_device_execution_lock,
    _reset_whisper_app_state,
    _run_live_device_gqa_slice,
    _run_live_device_gqa_study,
    _run_whisper_bundle,
    _run_live_device_quality_suite,
    run_manifest_pipeline,
    run_live_device_workloads,
    _run_selected_workload,
    aggregate_live_device_reports,
    extract_plain_model_text,
    parse_fastvlm_log,
    parse_litert_lm_cache_observability,
    parse_litert_lm_event_log,
    parse_retrieval_output,
    parse_whisper_instrumentation_output,
    run_live_device_holdout,
    _run_fastvlm_stage,
    _run_gemma_stage,
)
from executor.manifests import BenchmarkRunManifest, StageExecutionSpec


class DeviceWorkloadsTest(unittest.TestCase):
    def test_acquire_device_execution_lock_reports_active_holder(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            lock_path = pathlib.Path(tmpdir) / "live_device.lock"
            owner_logs_dir = pathlib.Path(tmpdir) / "owner_logs"

            with _acquire_device_execution_lock(
                manifest_id="voice-assistant-hybrid-small",
                workload_id="voice_assistant",
                logs_dir=owner_logs_dir,
                lock_path=lock_path,
            ):
                with self.assertRaisesRegex(RuntimeError, "Live device execution lock is already held"):
                    with _acquire_device_execution_lock(
                        manifest_id="vlm-one-shot-cpu-small",
                        workload_id="vlm_one_shot",
                        logs_dir=pathlib.Path(tmpdir) / "contender_logs",
                        lock_path=lock_path,
                    ):
                        self.fail("lock acquisition unexpectedly succeeded")

    def test_run_manifest_pipeline_acquires_device_execution_lock(self):
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
            metadata={},
        )
        fastvlm_result = DeviceStageResult(
            stage_id="fastvlm.cpu",
            status="pass",
            backend="cpu",
            latency_ms=150.0,
            response_text="a man",
            log_path="/tmp/fastvlm_cpu.log",
            metadata={},
        )
        semantic_stage = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=10.0,
            response_text="yes",
            log_path="/tmp/semantic.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._acquire_device_execution_lock",
            return_value=contextlib.nullcontext(),
        ) as lock_mock, mock.patch(
            "executor.device_workloads._run_fastvlm_cpu",
            return_value=fastvlm_result,
        ), mock.patch(
            "executor.device_workloads._run_semantic_probe",
            side_effect=[
                (semantic_stage, {"check_id": "caption_mentions_man", "pass": True, "expected_output": "yes", "observed_output": "yes", "log_path": "/tmp/semantic.log"}),
                (semantic_stage, {"check_id": "caption_mentions_dog", "pass": True, "expected_output": "no", "observed_output": "no", "log_path": "/tmp/semantic.log"}),
            ],
        ):
            result = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                image_host_path=pathlib.Path("/tmp/image.jpg"),
            )

        self.assertEqual(result.status, "pass")
        lock_mock.assert_called_once_with(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            logs_dir=pathlib.Path(tmpdir),
        )

    def test_run_gemma_stage_propagates_cpu_tuning(self):
        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_gemma1b_cpu",
            return_value=DeviceStageResult(
                stage_id="gemma1b.cpu",
                status="pass",
                backend="cpu",
                latency_ms=100.0,
                response_text="yes",
                log_path="/tmp/gemma1b_cpu.log",
                metadata={},
            ),
        ) as cpu_mock:
            _run_gemma_stage(
                stage_id="gemma1b.cpu",
                log_path=pathlib.Path(tmpdir) / "gemma_cpu.log",
                prompt="Reply yes.",
                max_num_tokens=64,
                max_output_tokens=4,
                expected_output="yes",
                stage_tuning={
                    "num_cpu_threads": 8,
                    "cache_dir": "/data/local/tmp/knobpilot_cache/gemma1b_cpu",
                    "disable_cache": False,
                },
            )

        cpu_mock.assert_called_once()
        self.assertEqual(cpu_mock.call_args.kwargs["num_cpu_threads"], 8)
        self.assertEqual(
            cpu_mock.call_args.kwargs["cache_dir"],
            "/data/local/tmp/knobpilot_cache/gemma1b_cpu",
        )
        self.assertFalse(cpu_mock.call_args.kwargs["disable_cache"])

    def test_run_gemma_stage_propagates_npu_tuning(self):
        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            return_value=DeviceStageResult(
                stage_id="gemma270.npu",
                status="pass",
                backend="npu",
                latency_ms=55.0,
                response_text="yes",
                log_path="/tmp/gemma270_npu.log",
                metadata={},
            ),
        ) as npu_mock:
            _run_gemma_stage(
                stage_id="gemma270.npu",
                log_path=pathlib.Path(tmpdir) / "gemma_npu.log",
                prompt="Reply yes.",
                max_num_tokens=32,
                max_output_tokens=4,
                expected_output="yes",
                stage_tuning={
                    "env_exports": {"LITERT_LM_QNN_VTCM_SIZE_MB": "8"},
                    "cache_dir": "/data/local/tmp/knobpilot_cache/gemma270_npu",
                    "disable_cache": False,
                },
            )

        npu_mock.assert_called_once()
        self.assertEqual(
            npu_mock.call_args.kwargs["env_exports"],
            {"LITERT_LM_QNN_VTCM_SIZE_MB": "8"},
        )
        self.assertEqual(
            npu_mock.call_args.kwargs["cache_dir"],
            "/data/local/tmp/knobpilot_cache/gemma270_npu",
        )

    def test_run_fastvlm_stage_propagates_cache_tuning(self):
        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_fastvlm_cpu",
            return_value=DeviceStageResult(
                stage_id="fastvlm.cpu",
                status="pass",
                backend="cpu",
                latency_ms=150.0,
                response_text="caption",
                log_path="/tmp/fastvlm_cpu.log",
                metadata={},
            ),
        ) as cpu_mock:
            _run_fastvlm_stage(
                stage_id="fastvlm.cpu",
                log_path=pathlib.Path(tmpdir) / "fastvlm_cpu.log",
                image_host_path=pathlib.Path("/tmp/image.jpg"),
                stage_tuning={
                    "cache_dir": "/data/local/tmp/knobpilot_cache/fastvlm_cpu",
                    "disable_cache": False,
                    "max_visual_tokens": 96,
                },
            )

        cpu_mock.assert_called_once()
        self.assertEqual(
            cpu_mock.call_args.kwargs["cache_dir"],
            "/data/local/tmp/knobpilot_cache/fastvlm_cpu",
        )
        self.assertEqual(cpu_mock.call_args.kwargs["max_visual_tokens"], 96)

    def test_run_manifest_pipeline_uses_manifest_stage_tuning(self):
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-tuned",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
            metadata={
                "stage_tuning": {
                    "fastvlm.cpu": {
                        "cache_dir": "/data/local/tmp/knobpilot_cache/fastvlm_cpu",
                        "disable_cache": False,
                        "max_visual_tokens": 96,
                    }
                }
            },
        )
        fastvlm_result = DeviceStageResult(
            stage_id="fastvlm.cpu",
            status="pass",
            backend="cpu",
            latency_ms=150.0,
            response_text="a man",
            log_path="/tmp/fastvlm_cpu.log",
            metadata={},
        )
        semantic_stage = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=10.0,
            response_text="yes",
            log_path="/tmp/semantic.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_fastvlm_cpu",
            return_value=fastvlm_result,
        ) as cpu_mock, mock.patch(
            "executor.device_workloads._run_semantic_probe",
            side_effect=[
                (semantic_stage, {"check_id": "caption_mentions_man", "pass": True, "expected_output": "yes", "observed_output": "yes", "log_path": "/tmp/semantic.log"}),
                (semantic_stage, {"check_id": "caption_mentions_dog", "pass": True, "expected_output": "no", "observed_output": "no", "log_path": "/tmp/semantic.log"}),
            ],
        ):
            result = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                image_host_path=pathlib.Path("/tmp/image.jpg"),
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(
            cpu_mock.call_args.kwargs["cache_dir"],
            "/data/local/tmp/knobpilot_cache/fastvlm_cpu",
        )
        self.assertEqual(cpu_mock.call_args.kwargs["max_visual_tokens"], 96)

    def test_reset_whisper_app_state_times_out_explicitly(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = pathlib.Path(tmpdir) / "whisper_reset.log"

            def fake_run(cmd, **_kwargs):
                if cmd[:4] == ["adb", "shell", "am", "force-stop"]:
                    return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
                raise subprocess.TimeoutExpired(cmd=cmd, timeout=15)

            with mock.patch("executor.device_workloads.subprocess.run", side_effect=fake_run):
                with self.assertRaisesRegex(RuntimeError, "Timed out while resetting Whisper app state"):
                    _reset_whisper_app_state(log_path=log_path)

            log_text = log_path.read_text(encoding="utf-8")
            self.assertIn("adb shell pm clear", log_text)
            self.assertIn("timeout=15", log_text)

    def test_parse_fastvlm_log_collects_tokens_and_benchmark(self):
        log_text = """
I0000 00:00:0 session_basic.cc:584] Visual token pruning decision: strategy=prompt_conditioned_v1 kept=96 original=256
VLM_EVENT {"text":"A","type":"TOKEN"}
VLM_EVENT {"text":" man","type":"TOKEN"}
VLM_EVENT {"text":" sits","type":"TOKEN"}
VLM_EVENT {"type":"DONE"}
VLM_EVENT {"ttft_sec":0.101,"turns":[{"decode_duration_ms":165.2,"decode_tokens":16,"decode_tokens_per_sec":96.8,"prefill_duration_ms":90.7,"prefill_tokens":115,"prefill_tokens_per_sec":1267.6}],"type":"BENCHMARK"}
"""
        parsed = parse_fastvlm_log(log_text)

        self.assertEqual(parsed["response_text"], "A man sits")
        self.assertEqual(parsed["token_count"], 3)
        self.assertEqual(parsed["pruning"]["kept"], 96)
        self.assertEqual(parsed["pruning"]["original"], 256)
        self.assertAlmostEqual(parsed["benchmark"]["ttft_sec"], 0.101, places=3)
        self.assertAlmostEqual(parsed["latency_ms"], 255.9, places=1)

    def test_parse_whisper_instrumentation_output_extracts_cpu_and_npu(self):
        log_text = """
com.qidk.fastvlm.speech.WhisperKitSttInstrumentedTest:
I WhisperKitSttTest: backend=CPU_OPENAI_TINY_EN transcript='And so my fella' load_ms=6 init_ms=241 transcribe_ms=353
I WhisperKitSttTest: backend=NPU_QUALCOMM_TINY_EN transcript='And so my fella' load_ms=1 init_ms=4354 transcribe_ms=321

Time: 5.534

OK (2 tests)
"""
        parsed = parse_whisper_instrumentation_output(log_text)

        self.assertEqual(parsed["whisper.cpu"]["transcript"], "And so my fella")
        self.assertEqual(parsed["whisper.npu"]["transcribe_ms"], 321.0)
        self.assertEqual(parsed["test_count"], 2)

    def test_parse_whisper_instrumentation_output_accepts_pid_logcat_format(self):
        log_text = """
I/WhisperKitSttTest( 5151): backend=CPU_OPENAI_TINY_EN transcript='And so my fella' load_ms=5 init_ms=247 transcribe_ms=339
I/WhisperKitSttTest( 5151): backend=NPU_QUALCOMM_TINY_EN transcript='And so my fella' load_ms=0 init_ms=4343 transcribe_ms=322

OK (2 tests)
"""
        parsed = parse_whisper_instrumentation_output(log_text)

        self.assertEqual(parsed["whisper.cpu"]["load_ms"], 5.0)
        self.assertEqual(parsed["whisper.npu"]["init_ms"], 4343.0)
        self.assertEqual(parsed["test_count"], 2)

    def test_run_whisper_stage_uses_full_stage_latency(self):
        from executor.device_workloads import _run_whisper_stage

        with tempfile.TemporaryDirectory() as tmpdir:
            result = _run_whisper_stage(
                stage_id="whisper.cpu",
                log_path=pathlib.Path(tmpdir) / "whisper.log",
                app_apk_path=pathlib.Path("/tmp/app.apk"),
                test_apk_path=pathlib.Path("/tmp/test.apk"),
                whisper_bundle={
                    "whisper.cpu": {
                        "backend_name": "CPU_OPENAI_TINY_EN",
                        "transcript": "And so my fella",
                        "load_ms": 6.0,
                        "init_ms": 241.0,
                        "transcribe_ms": 353.0,
                    }
                },
            )

        self.assertEqual(result.stage_id, "whisper.cpu")
        self.assertAlmostEqual(result.latency_ms, 600.0)
        self.assertEqual(result.response_text, "And so my fella")

    def test_parse_retrieval_output_reads_json_payload(self):
        output_text = """
INFO: [environment.cc:30] Creating LiteRT environment with options
{"accelerator":"gpu","hits":[{"doc_id":"thermal_policy","title":"Thermal management note","score":0.10,"text":"Plan bank note"}],"mode":"retrieve","query":"What are the GPU and NPU roles?\\n","timings_ms":{"embed":142.7,"search":3.6,"total":2651.3}}
"""
        parsed = parse_retrieval_output(output_text)

        self.assertEqual(parsed["accelerator"], "gpu")
        self.assertEqual(parsed["top_hit_title"], "Thermal management note")
        self.assertAlmostEqual(parsed["latency_ms"], 2651.3, places=1)

    def test_parse_litert_lm_event_log_collects_tokens_and_errors(self):
        log_text = """
VLM_EVENT {"text":"And","type":"TOKEN"}
VLM_EVENT {"text":" so my fella","type":"TOKEN"}
VLM_EVENT {"type":"DONE"}
"""
        parsed = parse_litert_lm_event_log(log_text)

        self.assertEqual(parsed["response_text"], "And so my fella")
        self.assertEqual(parsed["token_count"], 2)
        self.assertEqual(parsed["error_messages"], [])

    def test_parse_litert_lm_event_log_flags_prompt_overflow(self):
        log_text = """
Input token ids are too long. Exceeding the maximum number of tokens allowed: 140 >= 32
VLM_EVENT {"type":"DONE"}
"""
        parsed = parse_litert_lm_event_log(log_text)

        self.assertIn("Input token ids are too long.", parsed["error_messages"])
        self.assertIn("Missing token stream in LiteRT-LM event output", parsed["error_messages"])

    def test_parse_litert_lm_cache_observability_extracts_cache_markers(self):
        log_text = """
cache_dir: /data/local/tmp/cache_dir
VERBOSE: XNNPack weight cache build for '/data/local/tmp/cache_dir/model.xnnpack_cache' started.
VERBOSE: XNNPack weight cache loaded from '/data/local/tmp/cache_dir/model.xnnpack_cache'.
"""
        parsed = parse_litert_lm_cache_observability(log_text)

        self.assertEqual(parsed["cache_dir"], "/data/local/tmp/cache_dir")
        self.assertTrue(parsed["cache_build_detected"])
        self.assertTrue(parsed["cache_load_detected"])
        self.assertEqual(
            parsed["cache_paths"],
            ["/data/local/tmp/cache_dir/model.xnnpack_cache"],
        )

    def test_parse_litert_lm_cache_observability_reports_nocache(self):
        log_text = """
cache_dir: :nocache
W0000 00:00:0 llm_litert_compiled_model_executor.cc:1933] Can't use cache: INVALID_ARGUMENT: Cache is explicitly disabled.
"""
        parsed = parse_litert_lm_cache_observability(log_text)

        self.assertEqual(parsed["cache_dir"], ":nocache")
        self.assertFalse(parsed["cache_build_detected"])
        self.assertFalse(parsed["cache_load_detected"])
        self.assertIn("Cache is explicitly disabled.", parsed["cache_messages"][0])

    def test_extract_plain_model_text_filters_runtime_logs(self):
        output_text = """
WARNING: All log messages before absl::InitializeLog() is called are written to STDERR
I0000 00:00:0 session_basic.cc:779] <start_of_turn>user
Reply exactly with OK.<end_of_turn>
I0000 00:00:0 session_basic.cc:838] RunPrefillAsync status: OK
OK
     0.0ms [  INFO ]  QnnDsp <I> QnnGraph_execute done. status 0x0
"""
        self.assertEqual(extract_plain_model_text(output_text), "OK")

    def test_end_to_end_acceptance_includes_live_device_checks_when_present(self):
        measured = AcceptanceReport(
            scope="measured_bundle",
            overall_status="pass",
            pass_count=1,
            fail_count=0,
            checks=(),
        )
        ledger = {"loops": [{"measurement_required": False, "output": {
            "idea": "evidence:a",
            "experiment": "evidence:b",
            "implementation_delta": "evidence:c",
        }}] * 25}
        start = datetime.fromisoformat("2026-03-16T10:00:00+05:30")
        interval_schedule = {
            "interval_minutes": 10,
            "loops": [
                {
                    "measurement_required": False,
                    "scheduled_at": (start + timedelta(minutes=index * 10)).isoformat(),
                    "output": {
                        "idea": "evidence:a",
                        "experiment": "evidence:b",
                        "implementation_delta": "evidence:c",
                    },
                }
                for index in range(25)
            ],
        }
        device_report = {
            "status": "pass",
            "workloads": [
                {"workload_id": "vlm_one_shot", "status": "pass", "metadata": {"semantic_pass": True}},
                {"workload_id": "voice_assistant", "status": "pass", "metadata": {"semantic_pass": True}},
                {"workload_id": "multimodal_rag", "status": "pass", "metadata": {"semantic_pass": True}},
            ],
            "quality_suite": {
                "status": "pass",
                "cases": [
                    {"case_id": "vlm_one_shot.caption_mentions_man", "status": "pass"},
                    {"case_id": "vlm_one_shot.caption_mentions_dog", "status": "pass"},
                    {"case_id": "vlm_one_shot.caption_mentions_suit", "status": "pass"},
                    {"case_id": "vlm_one_shot.caption_shirt_color", "status": "pass"},
                    {"case_id": "voice_assistant.statement_ends_with_fella", "status": "pass"},
                    {"case_id": "voice_assistant.contains_begin", "status": "pass"},
                    {"case_id": "multimodal_rag.caption_mentions_man", "status": "pass"},
                    {"case_id": "multimodal_rag.caption_mentions_dog", "status": "pass"},
                    {"case_id": "multimodal_rag.vision_encoder_hardware", "status": "pass"},
                ],
            },
            "gqa_slice": {
                "status": "pass",
                "cases": [
                    {"case_id": "gqa.07429187", "status": "pass"},
                    {"case_id": "gqa.10579961", "status": "pass"},
                    {"case_id": "gqa.001017606", "status": "pass"},
                    {"case_id": "gqa.11734253", "status": "pass"},
                    {"case_id": "gqa.16648936", "status": "pass"},
                ],
            },
            "gqa_study": {
                "status": "pass",
                "case_count": 20,
                "correct_count": 12,
                "incorrect_count": 8,
                "accuracy": 0.60,
                "minimum_accuracy": 0.55,
                "cases": [
                    {"case_id": "gqa_study.02112498", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.14146980", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.02497729", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.07429187", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.10579961", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.06460482", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.03993870", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.16648936", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.00803712", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.02813110", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.13326990", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.001017606", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.11734253", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.14195512", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.00581491", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.07877676", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.18396952", "status": "fail", "correct": False},
                    {"case_id": "gqa_study.12278875", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.01109414", "status": "pass", "correct": True},
                    {"case_id": "gqa_study.12603227", "status": "pass", "correct": True},
                ],
            },
            "stage_probes": [
                {"stage_id": "fastvlm.npu", "status": "pass"},
                {"stage_id": "gemma270.cpu", "status": "pass"},
                {"stage_id": "gemma270.npu", "status": "pass"},
                {"stage_id": "embeddinggemma.cpu", "status": "pass"},
                {"stage_id": "embeddinggemma.gpu", "status": "pass"},
                {"stage_id": "whisper.cpu", "status": "pass"},
                {"stage_id": "whisper.npu", "status": "pass"},
            ],
        }

        report = build_end_to_end_acceptance_report(
            measured_report=measured,
            ledger=ledger,
            interval_schedule=interval_schedule,
            device_execution_report=device_report,
        )

        checks = {check.check_id: check for check in report.checks}
        self.assertEqual(checks["live_device_workload_coverage"].status, "pass")
        self.assertEqual(checks["live_device_stage_probe_passes"].status, "pass")
        self.assertEqual(checks["live_device_workload_semantic_passes"].status, "pass")
        self.assertEqual(checks["live_device_quality_suite_coverage"].status, "pass")
        self.assertEqual(checks["live_device_quality_suite_passes"].status, "pass")
        self.assertEqual(checks["live_device_gqa_slice_coverage"].status, "pass")
        self.assertEqual(checks["live_device_gqa_slice_passes"].status, "pass")
        self.assertEqual(checks["live_device_gqa_study_coverage"].status, "pass")
        self.assertEqual(checks["live_device_gqa_study_minimum_accuracy"].status, "pass")

    def test_end_to_end_acceptance_includes_live_device_holdout_checks_when_present(self):
        measured = AcceptanceReport(
            scope="measured_bundle",
            overall_status="pass",
            pass_count=1,
            fail_count=0,
            checks=(),
        )
        ledger = {"loops": [{"measurement_required": False, "output": {
            "idea": "evidence:a",
            "experiment": "evidence:b",
            "implementation_delta": "evidence:c",
        }}] * 25}
        start = datetime.fromisoformat("2026-03-16T10:00:00+05:30")
        interval_schedule = {
            "interval_minutes": 10,
            "loops": [
                {
                    "measurement_required": False,
                    "scheduled_at": (start + timedelta(minutes=index * 10)).isoformat(),
                    "output": {
                        "idea": "evidence:a",
                        "experiment": "evidence:b",
                        "implementation_delta": "evidence:c",
                    },
                }
                for index in range(25)
            ],
        }
        device_execution_report = {
            "status": "pass",
            "workloads": [{"workload_id": workload_id, "status": "pass"} for workload_id in (
                "vlm_one_shot",
                "voice_assistant",
                "multimodal_rag",
            )],
            "stage_probes": [{"stage_id": stage_id, "status": "pass"} for stage_id in (
                "fastvlm.npu",
                "gemma270.cpu",
                "gemma270.npu",
                "embeddinggemma.cpu",
                "embeddinggemma.gpu",
                "whisper.cpu",
                "whisper.npu",
            )],
        }
        device_holdout_report = {
            "status": "pass",
            "repeat_count": 2,
            "pass_count": 2,
            "fail_count": 0,
            "runs": [
                {"run_id": "run_001", "status": "pass"},
                {"run_id": "run_002", "status": "pass"},
            ],
            "workloads": [
                {
                    "workload_id": "vlm_one_shot",
                    "pass_count": 2,
                    "repeat_count": 2,
                    "all_pass": True,
                    "stable_output": True,
                    "semantic_pass_count": 2,
                    "all_semantic_pass": True,
                },
                {
                    "workload_id": "voice_assistant",
                    "pass_count": 2,
                    "repeat_count": 2,
                    "all_pass": True,
                    "stable_output": True,
                    "semantic_pass_count": 2,
                    "all_semantic_pass": True,
                },
                {
                    "workload_id": "multimodal_rag",
                    "pass_count": 2,
                    "repeat_count": 2,
                    "all_pass": True,
                    "stable_output": True,
                    "semantic_pass_count": 2,
                    "all_semantic_pass": True,
                },
            ],
            "stage_probes": [
                {
                    "stage_id": "fastvlm.npu",
                    "pass_count": 2,
                    "repeat_count": 2,
                    "all_pass": True,
                    "stable_output": True,
                }
            ],
            "quality_suite": {
                "status": "pass",
                "cases": [
                    {"case_id": "vlm_one_shot.caption_mentions_man", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "vlm_one_shot.caption_mentions_dog", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "vlm_one_shot.caption_mentions_suit", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "vlm_one_shot.caption_shirt_color", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "voice_assistant.statement_ends_with_fella", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "voice_assistant.contains_begin", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "multimodal_rag.caption_mentions_man", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "multimodal_rag.caption_mentions_dog", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "multimodal_rag.vision_encoder_hardware", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                ],
            },
            "gqa_slice": {
                "status": "pass",
                "case_count": 5,
                "pass_count": 10,
                "fail_count": 0,
                "cases": [
                    {"case_id": "gqa.07429187", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "gqa.10579961", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "gqa.001017606", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "gqa.11734253", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                    {"case_id": "gqa.16648936", "pass_count": 2, "repeat_count": 2, "all_pass": True, "stable_output": True},
                ],
            },
            "gqa_study": {
                "status": "pass",
                "case_count": 20,
                "minimum_accuracy": 0.55,
                "accuracy_mean": 0.60,
                "accuracy_min": 0.60,
                "accuracy_max": 0.60,
                "runs": [
                    {"run_id": "run_001", "status": "pass", "accuracy": 0.60, "correct_count": 12},
                    {"run_id": "run_002", "status": "pass", "accuracy": 0.60, "correct_count": 12},
                ],
                "cases": [
                    {"case_id": "gqa_study.02112498", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.14146980", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.02497729", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.07429187", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.10579961", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.06460482", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.03993870", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.16648936", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.00803712", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.02813110", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.13326990", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.001017606", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.11734253", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.14195512", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.00581491", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.07877676", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.18396952", "correct_count": 0, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.12278875", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.01109414", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                    {"case_id": "gqa_study.12603227", "correct_count": 2, "repeat_count": 2, "stable_output": True, "stable_correctness": True},
                ],
            },
        }

        report = build_end_to_end_acceptance_report(
            measured_report=measured,
            ledger=ledger,
            interval_schedule=interval_schedule,
            device_execution_report=device_execution_report,
            device_holdout_report=device_holdout_report,
        )

        checks = {check.check_id: check for check in report.checks}
        self.assertEqual(checks["live_device_holdout_run_budget"].status, "pass")
        self.assertEqual(checks["live_device_holdout_run_passes"].status, "pass")
        self.assertEqual(checks["live_device_holdout_workload_stability"].status, "pass")
        self.assertEqual(checks["live_device_holdout_workload_semantic_passes"].status, "pass")
        self.assertEqual(checks["live_device_holdout_quality_suite_stability"].status, "pass")
        self.assertEqual(checks["live_device_holdout_gqa_slice_stability"].status, "pass")
        self.assertEqual(checks["live_device_holdout_gqa_study_minimum_accuracy"].status, "pass")
        self.assertEqual(checks["live_device_holdout_gqa_study_stability"].status, "pass")

    def test_aggregate_live_device_reports_summarizes_repeated_runs(self):
        reports = [
            {
                "status": "pass",
                "device_serial": "b360f38e",
                "workloads": [
                    {
                        "workload_id": "vlm_one_shot",
                        "status": "pass",
                        "total_latency_ms": 100.0,
                        "output_text": "caption",
                        "metadata": {"semantic_pass": True},
                    },
                    {
                        "workload_id": "voice_assistant",
                        "status": "pass",
                        "total_latency_ms": 200.0,
                        "output_text": "heard text",
                        "metadata": {"semantic_pass": True},
                    },
                ],
                "quality_suite": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "vlm_one_shot.caption_mentions_man",
                            "workload_id": "vlm_one_shot",
                            "status": "pass",
                            "latency_ms": 30.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_slice": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "gqa.10579961",
                            "status": "pass",
                            "latency_ms": 260.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_study": {
                    "status": "pass",
                    "minimum_accuracy": 0.55,
                    "accuracy": 0.60,
                    "correct_count": 12,
                    "case_count": 20,
                    "cases": [
                        {
                            "case_id": "gqa_study.10579961",
                            "status": "pass",
                            "correct": True,
                            "latency_ms": 245.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "stage_probes": [
                    {
                        "stage_id": "fastvlm.npu",
                        "status": "pass",
                        "latency_ms": 100.0,
                        "response_text": "caption",
                    },
                    {
                        "stage_id": "whisper.cpu",
                        "status": "pass",
                        "latency_ms": 20.0,
                        "response_text": "And so my fella",
                    },
                ],
            },
            {
                "status": "pass",
                "device_serial": "b360f38e",
                "workloads": [
                    {
                        "workload_id": "vlm_one_shot",
                        "status": "pass",
                        "total_latency_ms": 110.0,
                        "output_text": "caption",
                        "metadata": {"semantic_pass": True},
                    },
                    {
                        "workload_id": "voice_assistant",
                        "status": "pass",
                        "total_latency_ms": 210.0,
                        "output_text": "heard text",
                        "metadata": {"semantic_pass": True},
                    },
                ],
                "quality_suite": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "vlm_one_shot.caption_mentions_man",
                            "workload_id": "vlm_one_shot",
                            "status": "pass",
                            "latency_ms": 31.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_slice": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "gqa.10579961",
                            "status": "pass",
                            "latency_ms": 262.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_study": {
                    "status": "pass",
                    "minimum_accuracy": 0.55,
                    "accuracy": 0.60,
                    "correct_count": 12,
                    "case_count": 20,
                    "cases": [
                        {
                            "case_id": "gqa_study.10579961",
                            "status": "pass",
                            "correct": True,
                            "latency_ms": 255.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "stage_probes": [
                    {
                        "stage_id": "fastvlm.npu",
                        "status": "pass",
                        "latency_ms": 110.0,
                        "response_text": "caption",
                    },
                    {
                        "stage_id": "whisper.cpu",
                        "status": "pass",
                        "latency_ms": 21.0,
                        "response_text": "And so my fella",
                    },
                ],
            },
        ]

        aggregated = aggregate_live_device_reports(reports)

        self.assertEqual(aggregated["status"], "pass")
        self.assertEqual(aggregated["repeat_count"], 2)
        self.assertEqual(aggregated["pass_count"], 2)
        self.assertEqual(aggregated["fail_count"], 0)
        workload_rows = {row["workload_id"]: row for row in aggregated["workloads"]}
        self.assertEqual(workload_rows["vlm_one_shot"]["latency_ms"]["min"], 100.0)
        self.assertEqual(workload_rows["vlm_one_shot"]["latency_ms"]["max"], 110.0)
        self.assertTrue(workload_rows["vlm_one_shot"]["stable_output"])
        self.assertEqual(workload_rows["vlm_one_shot"]["semantic_pass_count"], 2)
        self.assertTrue(workload_rows["vlm_one_shot"]["all_semantic_pass"])
        stage_rows = {row["stage_id"]: row for row in aggregated["stage_probes"]}
        self.assertEqual(stage_rows["whisper.cpu"]["pass_count"], 2)
        self.assertTrue(stage_rows["fastvlm.npu"]["all_pass"])
        self.assertEqual(aggregated["quality_suite"]["case_count"], 1)
        quality_rows = {row["case_id"]: row for row in aggregated["quality_suite"]["cases"]}
        self.assertTrue(quality_rows["vlm_one_shot.caption_mentions_man"]["all_pass"])
        self.assertTrue(quality_rows["vlm_one_shot.caption_mentions_man"]["stable_output"])
        self.assertEqual(aggregated["gqa_slice"]["case_count"], 1)
        gqa_rows = {row["case_id"]: row for row in aggregated["gqa_slice"]["cases"]}
        self.assertTrue(gqa_rows["gqa.10579961"]["all_pass"])
        self.assertEqual(aggregated["gqa_study"]["case_count"], 1)
        self.assertAlmostEqual(aggregated["gqa_study"]["accuracy_mean"], 0.60)
        self.assertAlmostEqual(aggregated["gqa_study"]["accuracy_min"], 0.60)
        self.assertAlmostEqual(aggregated["gqa_study"]["accuracy_max"], 0.60)
        study_rows = {row["case_id"]: row for row in aggregated["gqa_study"]["cases"]}
        self.assertTrue(study_rows["gqa_study.10579961"]["stable_correctness"])

    def test_run_live_device_holdout_runs_repeated_reports_with_cooldown(self):
        reports = [
            {
                "status": "pass",
                "device_serial": "b360f38e",
                "workloads": [{
                    "workload_id": "vlm_one_shot",
                    "manifest_id": "vlm-one-shot-npu-small",
                    "status": "pass",
                    "total_latency_ms": 100.0,
                    "output_text": "caption",
                }],
                "quality_suite": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "vlm_one_shot.caption_mentions_man",
                            "workload_id": "vlm_one_shot",
                            "status": "pass",
                            "latency_ms": 30.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_slice": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "gqa.10579961",
                            "status": "pass",
                            "latency_ms": 260.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_study": {
                    "status": "pass",
                    "minimum_accuracy": 0.55,
                    "accuracy": 0.60,
                    "correct_count": 12,
                    "case_count": 20,
                    "cases": [
                        {
                            "case_id": "gqa_study.10579961",
                            "status": "pass",
                            "correct": True,
                            "latency_ms": 245.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "stage_probes": [{"stage_id": "fastvlm.npu", "status": "pass", "latency_ms": 100.0, "response_text": "caption"}],
            },
            {
                "status": "pass",
                "device_serial": "b360f38e",
                "workloads": [{
                    "workload_id": "vlm_one_shot",
                    "manifest_id": "vlm-one-shot-npu-small",
                    "status": "pass",
                    "total_latency_ms": 120.0,
                    "output_text": "caption",
                }],
                "quality_suite": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "vlm_one_shot.caption_mentions_man",
                            "workload_id": "vlm_one_shot",
                            "status": "pass",
                            "latency_ms": 31.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_slice": {
                    "status": "pass",
                    "cases": [
                        {
                            "case_id": "gqa.10579961",
                            "status": "pass",
                            "latency_ms": 262.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "gqa_study": {
                    "status": "pass",
                    "minimum_accuracy": 0.55,
                    "accuracy": 0.60,
                    "correct_count": 12,
                    "case_count": 20,
                    "cases": [
                        {
                            "case_id": "gqa_study.10579961",
                            "status": "pass",
                            "correct": True,
                            "latency_ms": 255.0,
                            "observed_output": "yes",
                        }
                    ],
                },
                "stage_probes": [{"stage_id": "fastvlm.npu", "status": "pass", "latency_ms": 120.0, "response_text": "caption"}],
            },
        ]
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-npu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads.run_live_device_workloads",
            side_effect=reports,
        ) as run_mock, mock.patch(
            "executor.device_workloads.time.sleep",
            autospec=True,
        ) as sleep_mock:
            aggregated = run_live_device_holdout(
                manifests=[manifest],
                output_dir=pathlib.Path(tmpdir),
                repeat_count=2,
                cooldown_seconds=3.0,
            )
            self.assertEqual(run_mock.call_count, 2)
            sleep_mock.assert_called_once_with(3.0)
            self.assertEqual(aggregated["repeat_count"], 2)
            self.assertEqual(aggregated["quality_suite"]["case_count"], 1)
            self.assertEqual(aggregated["gqa_slice"]["case_count"], 1)
            self.assertEqual(aggregated["gqa_study"]["case_count"], 1)
            self.assertAlmostEqual(aggregated["gqa_study"]["accuracy_mean"], 0.60)
            self.assertTrue((pathlib.Path(tmpdir) / "holdout_report.json").is_file())
            self.assertTrue((pathlib.Path(tmpdir) / "runs" / "run_001" / "report.json").is_file())

    def test_run_whisper_bundle_resets_app_state_and_parses_logcat(self):
        completed = [
            subprocess.CompletedProcess(
                args=["adb", "shell", "am", "force-stop", "com.qidk.fastvlm"],
                returncode=0,
                stdout="",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "shell", "pm", "clear", "com.qidk.fastvlm"],
                returncode=0,
                stdout="Success\n",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "logcat", "-c"],
                returncode=0,
                stdout="",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "shell", "am", "instrument"],
                returncode=0,
                stdout="OK (2 tests)\n",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "logcat", "-d", "-v", "brief"],
                returncode=0,
                stdout=(
                    "I WhisperKitSttTest: backend=CPU_OPENAI_TINY_EN transcript='And so my fella' "
                    "load_ms=6 init_ms=241 transcribe_ms=353\n"
                    "I WhisperKitSttTest: backend=NPU_QUALCOMM_TINY_EN transcript='And so my fella' "
                    "load_ms=1 init_ms=4354 transcribe_ms=321\n"
                ),
                stderr="",
            ),
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = pathlib.Path(tmpdir) / "whisper.log"
            with mock.patch(
                "executor.device_workloads._ensure_whisper_instrumentation",
                autospec=True,
            ) as ensure_mock, mock.patch(
                "executor.device_workloads.subprocess.run",
                side_effect=completed,
            ) as run_mock:
                parsed = _run_whisper_bundle(
                    log_path=log_path,
                    app_apk_path=pathlib.Path("/tmp/app.apk"),
                    test_apk_path=pathlib.Path("/tmp/test.apk"),
                )
            reset_log = log_path.with_name("whisper_app_reset.log").read_text()

        ensure_mock.assert_called_once()
        self.assertEqual(parsed["whisper.cpu"]["transcript"], "And so my fella")
        self.assertEqual(parsed["whisper.npu"]["transcribe_ms"], 321.0)
        self.assertIn("Success", reset_log)
        self.assertEqual(run_mock.call_args_list[1].args[0][:4], ["adb", "shell", "pm", "clear"])

    def test_run_whisper_bundle_surfaces_instrumentation_failure_with_log_path(self):
        completed = [
            subprocess.CompletedProcess(
                args=["adb", "shell", "am", "force-stop", "com.qidk.fastvlm"],
                returncode=0,
                stdout="",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "shell", "pm", "clear", "com.qidk.fastvlm"],
                returncode=0,
                stdout="Success\n",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "logcat", "-c"],
                returncode=0,
                stdout="",
                stderr="",
            ),
            subprocess.CompletedProcess(
                args=["adb", "shell", "am", "instrument"],
                returncode=1,
                stdout="INSTRUMENTATION_FAILED\n",
                stderr="Process crashed.\n",
            ),
            subprocess.CompletedProcess(
                args=["adb", "logcat", "-d", "-v", "brief"],
                returncode=0,
                stdout="F DEBUG   : signal 11\n",
                stderr="",
            ),
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = pathlib.Path(tmpdir) / "whisper.log"
            with mock.patch(
                "executor.device_workloads._ensure_whisper_instrumentation",
                autospec=True,
            ), mock.patch(
                "executor.device_workloads.subprocess.run",
                side_effect=completed,
            ):
                with self.assertRaises(RuntimeError) as ctx:
                    _run_whisper_bundle(
                        log_path=log_path,
                        app_apk_path=pathlib.Path("/tmp/app.apk"),
                        test_apk_path=pathlib.Path("/tmp/test.apk"),
                    )
            log_text = log_path.read_text()

        self.assertIn("explicit app-state reset", str(ctx.exception))
        self.assertIn(str(log_path), str(ctx.exception))
        self.assertIn("signal 11", log_text)

    def test_run_live_device_workloads_executes_selected_manifests_via_manifest_pipeline(self):
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )
        manifest_result = DeviceWorkloadResult(
            workload_id="vlm_one_shot",
            manifest_id="vlm-one-shot-cpu-small",
            status="pass",
            total_latency_ms=4847.48,
            output_text="A man in a blue shirt and dark suit",
            stages=(
                DeviceStageResult(
                    stage_id="fastvlm.cpu",
                    status="pass",
                    backend="cpu",
                    latency_ms=4847.48,
                    response_text="A man in a blue shirt and dark suit",
                    log_path="/tmp/fastvlm_cpu.log",
                    metadata={},
                ),
            ),
            metadata={"semantic_pass": True, "semantic_checks": []},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._ensure_device_connected",
            autospec=True,
        ), mock.patch(
            "executor.device_workloads._run_whisper_bundle",
            return_value={
                "whisper.cpu": {
                    "backend_name": "CPU_OPENAI_TINY_EN",
                    "transcript": "And so my fella",
                    "load_ms": 6.0,
                    "init_ms": 241.0,
                    "transcribe_ms": 353.0,
                },
                "whisper.npu": {
                    "backend_name": "NPU_QUALCOMM_TINY_EN",
                    "transcript": "And so my fella",
                    "load_ms": 1.0,
                    "init_ms": 4354.0,
                    "transcribe_ms": 321.0,
                },
                "test_count": 2,
            },
        ), mock.patch(
            "executor.device_workloads._run_fastvlm_npu",
            return_value=DeviceStageResult(
                "fastvlm.npu", "pass", "npu", 256.2, "caption", "/tmp/fastvlm_npu.log", {}
            ),
        ), mock.patch(
            "executor.device_workloads._run_gemma270_cpu",
            return_value=DeviceStageResult(
                "gemma270.cpu", "pass", "cpu", 775.0, "OK", "/tmp/gemma270_cpu.log", {}
            ),
        ), mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            return_value=DeviceStageResult(
                "gemma270.npu", "pass", "npu", 49.9, "OK", "/tmp/gemma270_npu.log", {}
            ),
        ), mock.patch(
            "executor.device_workloads._run_retrieval_stage",
            side_effect=[
                DeviceStageResult(
                    "embeddinggemma.cpu",
                    "pass",
                    "cpu",
                    634.6,
                    "retrieval",
                    "/tmp/retrieval_cpu.log",
                    {},
                ),
                DeviceStageResult(
                    "embeddinggemma.gpu",
                    "pass",
                    "gpu",
                    2404.6,
                    "retrieval",
                    "/tmp/retrieval_gpu.log",
                    {},
                ),
            ],
        ), mock.patch(
            "executor.device_workloads.run_manifest_pipeline",
            return_value=manifest_result,
        ) as manifest_pipeline_mock, mock.patch(
            "executor.device_workloads._run_selected_workload",
            side_effect=AssertionError(
                "run_live_device_workloads must execute selected manifests via run_manifest_pipeline"
            ),
        ) as selected_workload_mock, mock.patch(
            "executor.device_workloads._run_live_device_quality_suite",
            return_value={
                "status": "pass",
                "case_count": 0,
                "pass_count": 0,
                "fail_count": 0,
                "cases": [],
            },
        ), mock.patch(
            "executor.device_workloads._run_live_device_gqa_slice",
            return_value={
                "status": "pass",
                "case_count": 0,
                "pass_count": 0,
                "fail_count": 0,
                "cases": [],
            },
        ), mock.patch(
            "executor.device_workloads._run_live_device_gqa_study",
            return_value={
                "status": "pass",
                "case_count": 0,
                "correct_count": 0,
                "incorrect_count": 0,
                "accuracy": 0.0,
                "minimum_accuracy": 0.0,
                "cases": [],
            },
        ):
            report = run_live_device_workloads(
                manifests=[manifest],
                output_dir=pathlib.Path(tmpdir),
            )

        selected_workload_mock.assert_not_called()
        manifest_pipeline_mock.assert_called_once()
        self.assertEqual(manifest_pipeline_mock.call_args.kwargs["manifest"], manifest)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["workloads"][0]["manifest_id"], "vlm-one-shot-cpu-small")
        self.assertEqual(report["workloads"][0]["total_latency_ms"], 4847.48)
        stage_probe_by_id = {stage["stage_id"]: stage for stage in report["stage_probes"]}
        self.assertAlmostEqual(stage_probe_by_id["whisper.cpu"]["latency_ms"], 600.0)
        self.assertAlmostEqual(stage_probe_by_id["whisper.npu"]["latency_ms"], 4676.0)

    def test_run_gemma270_npu_injects_env_exports_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            captured["log_path"] = log_path
            captured["timeout_sec"] = timeout_sec
            return (
                "Total prefill latency [us]: 20334\n"
                "Total decode latency [us]: 31530\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_npu(
                log_path=pathlib.Path(tmpdir) / "gemma270_npu.log",
                prompt="Reply exactly with OK.",
                env_exports={"LITERT_LM_QNN_HTP_PERFORMANCE_MODE": "balanced"},
            )

        command = str(captured["command"])
        self.assertIn("export LITERT_LM_QNN_HTP_PERFORMANCE_MODE=balanced &&", command)
        self.assertIn("export LITERT_LM_NPU_AUX_BACKEND=cpu &&", command)
        self.assertEqual(result.status, "pass")
        self.assertEqual(result.backend, "npu")
        self.assertEqual(result.response_text, "OK")
        self.assertAlmostEqual(float(result.latency_ms), 51.864, places=3)
        self.assertEqual(
            result.metadata["env_exports"],
            {"LITERT_LM_QNN_HTP_PERFORMANCE_MODE": "balanced"},
        )

    def test_run_gemma270_npu_injects_vtcm_env_exports_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            captured["log_path"] = log_path
            captured["timeout_sec"] = timeout_sec
            return (
                "Total prefill latency [us]: 20334\n"
                "Total decode latency [us]: 31530\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_npu(
                log_path=pathlib.Path(tmpdir) / "gemma270_npu_vtcm.log",
                prompt="Reply exactly with OK.",
                env_exports={"LITERT_LM_QNN_VTCM_SIZE_MB": "4"},
            )

        command = str(captured["command"])
        self.assertIn("export LITERT_LM_QNN_VTCM_SIZE_MB=4 &&", command)
        self.assertEqual(result.status, "pass")
        self.assertEqual(
            result.metadata["env_exports"],
            {"LITERT_LM_QNN_VTCM_SIZE_MB": "4"},
        )

    def test_run_gemma270_npu_injects_hvx_env_exports_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            captured["log_path"] = log_path
            captured["timeout_sec"] = timeout_sec
            return (
                "Total prefill latency [us]: 20334\n"
                "Total decode latency [us]: 31530\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_npu(
                log_path=pathlib.Path(tmpdir) / "gemma270_npu_hvx.log",
                prompt="Reply exactly with OK.",
                env_exports={"LITERT_LM_QNN_NUM_HVX_THREADS": "2"},
            )

        command = str(captured["command"])
        self.assertIn("export LITERT_LM_QNN_NUM_HVX_THREADS=2 &&", command)
        self.assertEqual(result.status, "pass")
        self.assertEqual(
            result.metadata["env_exports"],
            {"LITERT_LM_QNN_NUM_HVX_THREADS": "2"},
        )

    def test_run_gemma270_npu_injects_graph_priority_env_exports_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            captured["log_path"] = log_path
            captured["timeout_sec"] = timeout_sec
            return (
                "Total prefill latency [us]: 20334\n"
                "Total decode latency [us]: 31530\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_npu(
                log_path=pathlib.Path(tmpdir) / "gemma270_npu_graph_priority.log",
                prompt="Reply exactly with OK.",
                env_exports={"LITERT_LM_QNN_GRAPH_PRIORITY": "high"},
            )

        command = str(captured["command"])
        self.assertIn("export LITERT_LM_QNN_GRAPH_PRIORITY=high &&", command)
        self.assertEqual(result.status, "pass")
        self.assertEqual(
            result.metadata["env_exports"],
            {"LITERT_LM_QNN_GRAPH_PRIORITY": "high"},
        )

    def test_run_fastvlm_cpu_uses_wall_latency_in_stage_result(self):
        from executor.device_workloads import _run_fastvlm_cpu

        with tempfile.TemporaryDirectory() as tmpdir:
            image_path = pathlib.Path(tmpdir) / "person.jpg"
            image_path.write_bytes(b"image")

            with mock.patch("executor.device_workloads._adb_push"), mock.patch(
                "executor.device_workloads._run_adb_shell",
                return_value=(
                    'VLM_EVENT {"text":"A","type":"TOKEN"}\n'
                    'VLM_EVENT {"text":" man","type":"TOKEN"}\n'
                    'VLM_EVENT {"ttft_sec":0.101,"turns":[{"decode_duration_ms":165.2,"prefill_duration_ms":90.7}],"type":"BENCHMARK"}\n'
                ),
            ), mock.patch(
                "executor.device_workloads.time.monotonic",
                side_effect=[100.0, 100.5],
            ):
                result = _run_fastvlm_cpu(
                    log_path=pathlib.Path(tmpdir) / "fastvlm_cpu.log",
                    image_host_path=image_path,
                )

        self.assertAlmostEqual(result.latency_ms, 500.0)
        self.assertAlmostEqual(result.metadata["benchmark_latency_ms"], 255.9, places=1)
        self.assertAlmostEqual(result.metadata["wall_latency_ms"], 500.0)

    def test_run_fastvlm_cpu_prepares_cache_dir_before_execution(self):
        from executor.device_workloads import _run_fastvlm_cpu

        commands: list[str] = []

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            commands.append(command)
            if command.startswith("mkdir -p "):
                return ""
            return (
                "cache_dir: /data/local/tmp/knobpilot_cache/fastvlm_cpu\n"
                'VLM_EVENT {"text":"A","type":"TOKEN"}\n'
                'VLM_EVENT {"text":" man","type":"TOKEN"}\n'
                'VLM_EVENT {"ttft_sec":0.101,"turns":[{"decode_duration_ms":165.2,"prefill_duration_ms":90.7}],"type":"BENCHMARK"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir:
            image_path = pathlib.Path(tmpdir) / "person.jpg"
            image_path.write_bytes(b"image")
            with mock.patch("executor.device_workloads._adb_push"), mock.patch(
                "executor.device_workloads._run_adb_shell",
                side_effect=fake_run_adb_shell,
            ), mock.patch(
                "executor.device_workloads.time.monotonic",
                side_effect=[100.0, 100.2],
            ):
                _run_fastvlm_cpu(
                    log_path=pathlib.Path(tmpdir) / "fastvlm_cpu.log",
                    image_host_path=image_path,
                    cache_dir="/data/local/tmp/knobpilot_cache/fastvlm_cpu",
                )

        self.assertTrue(commands[0].startswith("mkdir -p /data/local/tmp/knobpilot_cache/fastvlm_cpu"))
        self.assertIn("--cache_dir=/data/local/tmp/knobpilot_cache/fastvlm_cpu", commands[1])

    def test_run_fastvlm_npu_uses_wall_latency_in_stage_result(self):
        from executor.device_workloads import _run_fastvlm_npu

        with tempfile.TemporaryDirectory() as tmpdir:
            image_path = pathlib.Path(tmpdir) / "person.jpg"
            image_path.write_bytes(b"image")

            with mock.patch("executor.device_workloads._adb_push"), mock.patch(
                "executor.device_workloads._run_adb_shell",
                return_value=(
                    'VLM_EVENT {"text":"A","type":"TOKEN"}\n'
                    'VLM_EVENT {"text":" man","type":"TOKEN"}\n'
                    'VLM_EVENT {"ttft_sec":0.101,"turns":[{"decode_duration_ms":165.2,"prefill_duration_ms":90.7}],"type":"BENCHMARK"}\n'
                ),
            ), mock.patch(
                "executor.device_workloads.time.monotonic",
                side_effect=[200.0, 200.25],
            ):
                result = _run_fastvlm_npu(
                    log_path=pathlib.Path(tmpdir) / "fastvlm_npu.log",
                    image_host_path=image_path,
                )

        self.assertAlmostEqual(result.latency_ms, 250.0)
        self.assertAlmostEqual(result.metadata["benchmark_latency_ms"], 255.9, places=1)
        self.assertAlmostEqual(result.metadata["wall_latency_ms"], 250.0)

    def test_run_gemma270_cpu_injects_cache_dir_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_cpu

        captured: dict[str, object] = {}
        commands: list[str] = []

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            commands.append(command)
            if command.startswith("mkdir -p "):
                return ""
            captured["command"] = command
            return (
                "cache_dir: /data/local/tmp/litert_matrix_20260314/cache/gemma270_cpu\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_cpu(
                log_path=pathlib.Path(tmpdir) / "gemma270_cpu_cache.log",
                prompt="Reply exactly with OK.",
                cache_dir="/data/local/tmp/litert_matrix_20260314/cache/gemma270_cpu",
            )

        self.assertIn(
            "--cache_dir=/data/local/tmp/litert_matrix_20260314/cache/gemma270_cpu",
            str(captured["command"]),
        )
        self.assertTrue(commands[0].startswith("mkdir -p /data/local/tmp/litert_matrix_20260314/cache/gemma270_cpu"))
        self.assertEqual(
            result.metadata["cache"]["cache_dir"],
            "/data/local/tmp/litert_matrix_20260314/cache/gemma270_cpu",
        )

    def test_run_gemma270_cpu_injects_disable_cache_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_cpu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            return (
                "cache_dir: :nocache\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_cpu(
                log_path=pathlib.Path(tmpdir) / "gemma270_cpu_nocache.log",
                prompt="Reply exactly with OK.",
                disable_cache=True,
            )

        self.assertIn("--disable_cache=true", str(captured["command"]))
        self.assertEqual(result.metadata["cache"]["cache_dir"], ":nocache")

    def test_run_gemma270_npu_injects_cache_dir_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            return (
                "cache_dir: /data/local/tmp/litert_matrix_20260314/cache/gemma270_npu\n"
                "Total prefill latency [us]: 20334\n"
                "Total decode latency [us]: 31530\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_npu(
                log_path=pathlib.Path(tmpdir) / "gemma270_npu_cache.log",
                prompt="Reply exactly with OK.",
                cache_dir="/data/local/tmp/litert_matrix_20260314/cache/gemma270_npu",
            )

        self.assertIn(
            "--cache_dir=/data/local/tmp/litert_matrix_20260314/cache/gemma270_npu",
            str(captured["command"]),
        )
        self.assertEqual(
            result.metadata["cache"]["cache_dir"],
            "/data/local/tmp/litert_matrix_20260314/cache/gemma270_npu",
        )

    def test_run_gemma270_npu_injects_disable_cache_into_adb_command(self):
        from executor.device_workloads import _run_gemma270_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            return (
                "cache_dir: :nocache\n"
                "Total prefill latency [us]: 20334\n"
                "Total decode latency [us]: 31530\n"
                'VLM_EVENT {"text":"OK","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma270_npu(
                log_path=pathlib.Path(tmpdir) / "gemma270_npu_nocache.log",
                prompt="Reply exactly with OK.",
                disable_cache=True,
            )

        self.assertIn("--disable_cache=true", str(captured["command"]))
        self.assertEqual(result.metadata["cache"]["cache_dir"], ":nocache")

    def test_run_gemma1b_npu_uses_patched_matrix_binary_and_hybrid_env(self):
        from executor.device_workloads import _run_gemma1b_npu

        captured: dict[str, object] = {}

        def fake_run_adb_shell(command: str, *, log_path: pathlib.Path, timeout_sec: float):
            captured["command"] = command
            return (
                "Total prefill latency [us]: 20844\n"
                "Total decode latency [us]: 25943\n"
                'VLM_EVENT {"text":"Yes","type":"TOKEN"}\n'
                'VLM_EVENT {"type":"DONE"}\n'
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_adb_shell",
            side_effect=fake_run_adb_shell,
        ):
            result = _run_gemma1b_npu(
                log_path=pathlib.Path(tmpdir) / "gemma1b_npu_probe.log",
                prompt="Reply exactly with Yes.",
                expected_output="Yes",
            )

        command = str(captured["command"])
        self.assertIn(
            "/data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main",
            command,
        )
        self.assertIn("export LITERT_LM_NPU_AUX_BACKEND=cpu &&", command)
        self.assertIn("export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu &&", command)
        self.assertEqual(result.stage_id, "gemma1b.npu")

    def test_run_selected_workload_voice_assistant_uses_stable_semantic_checks(self):
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-default",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )
        whisper = DeviceStageResult(
            stage_id="whisper.cpu",
            status="pass",
            backend="cpu",
            latency_ms=353.0,
            response_text="And so my fella",
            log_path="/tmp/whisper.log",
            metadata={},
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=31.0,
            response_text="Yes",
            log_path="/tmp/gemma_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=29.0,
            response_text="No",
            log_path="/tmp/gemma_no.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            side_effect=[gemma_yes, gemma_no],
        ) as gemma_mock:
            result = _run_selected_workload(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                stage_probe_results={"whisper.cpu": whisper},
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(gemma_mock.call_count, 2)
        first_kwargs = gemma_mock.call_args_list[0].kwargs
        second_kwargs = gemma_mock.call_args_list[1].kwargs
        self.assertIn("Transcript: And so my fella", first_kwargs["prompt"])
        self.assertIn(
            "Statement: the transcript ends with fella. Is this statement true? Reply exactly with yes or no.",
            first_kwargs["prompt"],
        )
        self.assertIn(
            "Does the transcript contain the word begin? Reply exactly with yes or no.",
            second_kwargs["prompt"],
        )
        self.assertEqual(first_kwargs["expected_output"], "yes")
        self.assertEqual(second_kwargs["expected_output"], "no")
        self.assertEqual(result.output_text, "Yes")
        self.assertTrue(result.metadata["semantic_pass"])
        self.assertEqual(len(result.metadata["semantic_checks"]), 2)
        self.assertTrue(all(check["pass"] for check in result.metadata["semantic_checks"]))

    def test_run_selected_workload_vlm_one_shot_uses_grounded_semantic_checks(self):
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-default",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
        )
        fastvlm = DeviceStageResult(
            stage_id="fastvlm.npu",
            status="pass",
            backend="npu",
            latency_ms=250.0,
            response_text="A man with short brown hair, dressed in a blue shirt and a dark suit",
            log_path="/tmp/fastvlm.log",
            metadata={},
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=31.0,
            response_text="Yes",
            log_path="/tmp/vlm_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=29.0,
            response_text="No",
            log_path="/tmp/vlm_no.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            side_effect=[gemma_yes, gemma_no],
        ) as gemma_mock:
            result = _run_selected_workload(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                stage_probe_results={"fastvlm.npu": fastvlm},
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(result.output_text, fastvlm.response_text)
        self.assertEqual(gemma_mock.call_count, 2)
        first_kwargs = gemma_mock.call_args_list[0].kwargs
        second_kwargs = gemma_mock.call_args_list[1].kwargs
        self.assertIn(
            "Does the caption describe a man? Reply exactly with yes or no.",
            first_kwargs["prompt"],
        )
        self.assertIn(
            "Does the caption describe a dog? Reply exactly with yes or no.",
            second_kwargs["prompt"],
        )
        self.assertEqual(first_kwargs["expected_output"], "yes")
        self.assertEqual(second_kwargs["expected_output"], "no")
        self.assertTrue(result.metadata["semantic_pass"])
        self.assertEqual(len(result.metadata["semantic_checks"]), 2)
        self.assertTrue(all(check["pass"] for check in result.metadata["semantic_checks"]))

    def test_run_live_device_quality_suite_reuses_workload_checks_and_adds_vlm_cases(self):
        vlm = DeviceWorkloadResult(
            workload_id="vlm_one_shot",
            manifest_id="vlm-one-shot-npu-small",
            status="pass",
            total_latency_ms=310.0,
            output_text="A man with short brown hair, dressed in a blue shirt and a dark suit",
            stages=(
                DeviceStageResult(
                    stage_id="fastvlm.npu",
                    status="pass",
                    backend="npu",
                    latency_ms=250.0,
                    response_text="A man with short brown hair, dressed in a blue shirt and a dark suit",
                    log_path="/tmp/fastvlm.log",
                    metadata={},
                ),
                DeviceStageResult(
                    stage_id="gemma270.npu",
                    status="pass",
                    backend="npu",
                    latency_ms=30.0,
                    response_text="Yes",
                    log_path="/tmp/vlm_yes.log",
                    metadata={},
                ),
                DeviceStageResult(
                    stage_id="gemma270.npu",
                    status="pass",
                    backend="npu",
                    latency_ms=30.0,
                    response_text="No",
                    log_path="/tmp/vlm_no.log",
                    metadata={},
                ),
            ),
            metadata={
                "semantic_pass": True,
                "semantic_checks": [
                    {
                        "check_id": "caption_mentions_man",
                        "expected_output": "yes",
                        "observed_output": "yes",
                        "pass": True,
                        "log_path": "/tmp/vlm_yes.log",
                    },
                    {
                        "check_id": "caption_mentions_dog",
                        "expected_output": "no",
                        "observed_output": "no",
                        "pass": True,
                        "log_path": "/tmp/vlm_no.log",
                    },
                ],
            },
        )
        voice = DeviceWorkloadResult(
            workload_id="voice_assistant",
            manifest_id="voice-assistant-hybrid-small",
            status="pass",
            total_latency_ms=400.0,
            output_text="Yes",
            stages=(
                DeviceStageResult("whisper.cpu", "pass", "cpu", 350.0, "And so my fella", "/tmp/whisper.log", {}),
                DeviceStageResult("gemma270.npu", "pass", "npu", 25.0, "Yes", "/tmp/voice_yes.log", {}),
                DeviceStageResult("gemma270.npu", "pass", "npu", 24.0, "No", "/tmp/voice_no.log", {}),
            ),
            metadata={
                "semantic_pass": True,
                "semantic_checks": [
                    {"check_id": "statement_ends_with_fella", "expected_output": "yes", "observed_output": "yes", "pass": True, "log_path": "/tmp/voice_yes.log"},
                    {"check_id": "contains_begin", "expected_output": "no", "observed_output": "no", "pass": True, "log_path": "/tmp/voice_no.log"},
                ],
            },
        )
        rag = DeviceWorkloadResult(
            workload_id="multimodal_rag",
            manifest_id="multimodal-rag-mixed-cpu",
            status="pass",
            total_latency_ms=900.0,
            output_text="NPU",
            stages=(
                DeviceStageResult("fastvlm.npu", "pass", "npu", 250.0, "caption", "/tmp/rag_fastvlm.log", {}),
                DeviceStageResult("embeddinggemma.cpu", "pass", "cpu", 600.0, "note", "/tmp/rag_retrieval.log", {}),
                DeviceStageResult("gemma270.npu", "pass", "npu", 20.0, "Yes", "/tmp/rag_yes.log", {}),
                DeviceStageResult("gemma270.npu", "pass", "npu", 20.0, "No", "/tmp/rag_no.log", {}),
                DeviceStageResult("gemma270.npu", "pass", "npu", 20.0, "NPU", "/tmp/rag_hw.log", {}),
            ),
            metadata={
                "semantic_pass": True,
                "semantic_checks": [
                    {"check_id": "caption_mentions_man", "expected_output": "yes", "observed_output": "yes", "pass": True, "log_path": "/tmp/rag_yes.log"},
                    {"check_id": "caption_mentions_dog", "expected_output": "no", "observed_output": "no", "pass": True, "log_path": "/tmp/rag_no.log"},
                    {"check_id": "vision_encoder_hardware", "expected_output": "npu", "observed_output": "npu", "pass": True, "log_path": "/tmp/rag_hw.log"},
                ],
            },
        )
        gemma_yes = DeviceStageResult("gemma270.npu", "pass", "npu", 21.0, "Yes", "/tmp/vlm_suit.log", {})
        gemma_blue = DeviceStageResult("gemma270.npu", "pass", "npu", 22.0, "Blue", "/tmp/vlm_blue.log", {})

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            side_effect=[gemma_yes, gemma_blue],
        ):
            suite = _run_live_device_quality_suite(
                logs_dir=pathlib.Path(tmpdir),
                workload_results=[vlm, voice, rag],
            )

        self.assertEqual(suite["status"], "pass")
        self.assertEqual(suite["case_count"], 9)
        self.assertEqual(suite["pass_count"], 9)
        case_ids = {case["case_id"] for case in suite["cases"]}
        self.assertIn("vlm_one_shot.caption_mentions_suit", case_ids)
        self.assertIn("vlm_one_shot.caption_shirt_color", case_ids)
        self.assertIn("voice_assistant.statement_ends_with_fella", case_ids)
        self.assertIn("multimodal_rag.vision_encoder_hardware", case_ids)

    def test_run_live_device_gqa_slice_uses_curated_samples(self):
        staged = [
            DeviceStageResult("fastvlm.npu", "pass", "npu", 250.0, "No, there are", "/tmp/gqa_no.log", {}),
            DeviceStageResult("fastvlm.npu", "pass", "npu", 252.0, "Yes.", "/tmp/gqa_yes.log", {}),
            DeviceStageResult("fastvlm.npu", "pass", "npu", 255.0, "bottom", "/tmp/gqa_bottom.log", {}),
            DeviceStageResult("fastvlm.npu", "pass", "npu", 257.0, "suit", "/tmp/gqa_suit.log", {}),
            DeviceStageResult("fastvlm.npu", "pass", "npu", 259.0, "surfer", "/tmp/gqa_surfer.log", {}),
        ]

        with mock.patch(
            "executor.device_workloads._load_curated_gqa_slice_samples",
            return_value=[
                {"sample_id": "07429187", "image_path": pathlib.Path("/tmp/07429187.jpg"), "question": "Are there hammers or trays in this photograph?", "answer": "no"},
                {"sample_id": "10579961", "image_path": pathlib.Path("/tmp/10579961.jpg"), "question": "Does the hydrant near the water look metallic and yellow?", "answer": "yes"},
                {"sample_id": "001017606", "image_path": pathlib.Path("/tmp/001017606.jpg"), "question": "In which part is the flag, the bottom or the top?", "answer": "bottom"},
                {"sample_id": "11734253", "image_path": pathlib.Path("/tmp/11734253.jpg"), "question": "How do you think is the blue clothing item called?", "answer": "suit"},
                {"sample_id": "16648936", "image_path": pathlib.Path("/tmp/16648936.jpg"), "question": "Who is walking on the sand?", "answer": "surfer"},
            ],
        ), mock.patch(
            "executor.device_workloads._run_fastvlm_npu",
            side_effect=staged,
        ) as fastvlm_mock:
            suite = _run_live_device_gqa_slice(logs_dir=pathlib.Path("/tmp"))

        self.assertEqual(fastvlm_mock.call_count, 5)
        self.assertEqual(suite["status"], "pass")
        self.assertEqual(suite["case_count"], 5)
        self.assertEqual(suite["pass_count"], 5)
        case_ids = {case["case_id"] for case in suite["cases"]}
        self.assertEqual(
            case_ids,
            {
                "gqa.07429187",
                "gqa.10579961",
                "gqa.001017606",
                "gqa.11734253",
                "gqa.16648936",
            },
        )

    def test_run_live_device_gqa_study_uses_benchmark_matcher(self):
        staged = [
            DeviceStageResult("fastvlm.npu", "pass", "npu", 240.0, "yes", "/tmp/gqa20_yes.log", {}),
            DeviceStageResult("fastvlm.npu", "pass", "npu", 242.0, "Ford Ranger", "/tmp/gqa20_truck.log", {}),
        ]

        matcher = lambda prediction, answer: (
            prediction.lower().startswith(answer.lower())
            or (prediction.lower() == "ford ranger" and answer == "truck")
        )

        with mock.patch(
            "executor.device_workloads._load_gqa_study_samples",
            return_value=[
                {"sample_id": "10579961", "image_path": pathlib.Path("/tmp/10579961.jpg"), "question": "Does the hydrant near the water look metallic and yellow?", "answer": "yes"},
                {"sample_id": "00803712", "image_path": pathlib.Path("/tmp/00803712.jpg"), "question": "What kind of vehicle is parked outside?", "answer": "truck"},
            ],
        ), mock.patch(
            "executor.device_workloads._load_gqa_answer_matcher",
            return_value=("lfm2vl_bench.eval_gqa.is_correct_gqa_answer", matcher),
        ), mock.patch(
            "executor.device_workloads._run_fastvlm_npu",
            side_effect=staged,
        ) as fastvlm_mock:
            study = _run_live_device_gqa_study(logs_dir=pathlib.Path("/tmp"))

        self.assertEqual(fastvlm_mock.call_count, 2)
        self.assertEqual(study["status"], "pass")
        self.assertEqual(study["case_count"], 2)
        self.assertEqual(study["correct_count"], 2)
        self.assertEqual(study["incorrect_count"], 0)
        self.assertAlmostEqual(study["accuracy"], 1.0)
        self.assertEqual(study["minimum_accuracy"], 0.55)
        self.assertEqual(study["matcher"], "lfm2vl_bench.eval_gqa.is_correct_gqa_answer")
        self.assertEqual(
            {case["case_id"] for case in study["cases"]},
            {"gqa_study.10579961", "gqa_study.00803712"},
        )

    def test_run_selected_workload_multimodal_rag_uses_stable_semantic_checks(self):
        manifest = BenchmarkRunManifest(
            manifest_id="multimodal-rag-default",
            workload_id="multimodal_rag",
            stages=(
                StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                StageExecutionSpec("embeddinggemma.gpu", "embedding.topk8.rerank4.chunk256"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )
        fastvlm = DeviceStageResult(
            stage_id="fastvlm.npu",
            status="pass",
            backend="npu",
            latency_ms=250.0,
            response_text="A man with short brown hair",
            log_path="/tmp/fastvlm.log",
            metadata={},
        )
        retrieval = DeviceStageResult(
            stage_id="embeddinggemma.gpu",
            status="pass",
            backend="gpu",
            latency_ms=125.0,
            response_text="",
            log_path="/tmp/retrieval.log",
            metadata={
                "top_hit_title": "Hardware note",
                "hits": [
                    {
                        "title": "Hardware note",
                        "text": "The vision encoder runs on the NPU.",
                    }
                ],
            },
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=30.0,
            response_text="Yes",
            log_path="/tmp/gemma_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=28.0,
            response_text="No",
            log_path="/tmp/gemma_no.log",
            metadata={},
        )
        gemma_npu = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=33.0,
            response_text="NPU",
            log_path="/tmp/gemma_npu.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            side_effect=[gemma_yes, gemma_no, gemma_npu],
        ) as gemma_mock:
            result = _run_selected_workload(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                stage_probe_results={
                    "fastvlm.npu": fastvlm,
                    "embeddinggemma.gpu": retrieval,
                },
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(gemma_mock.call_count, 3)
        first_kwargs = gemma_mock.call_args_list[0].kwargs
        second_kwargs = gemma_mock.call_args_list[1].kwargs
        third_kwargs = gemma_mock.call_args_list[2].kwargs
        self.assertIn("Caption: A man with short brown hair", first_kwargs["prompt"])
        self.assertIn(
            "Does the caption describe a man? Reply exactly with yes or no.",
            first_kwargs["prompt"],
        )
        self.assertIn(
            "Does the caption describe a dog? Reply exactly with yes or no.",
            second_kwargs["prompt"],
        )
        self.assertIn("Retrieved note:", third_kwargs["prompt"])
        self.assertIn("- Hardware note: The vision encoder runs on the NPU.", third_kwargs["prompt"])
        self.assertIn(
            "What hardware does the retrieved note say the vision encoder uses? Reply with one word only: NPU or GPU.",
            third_kwargs["prompt"],
        )
        self.assertEqual(first_kwargs["expected_output"], "yes")
        self.assertEqual(second_kwargs["expected_output"], "no")
        self.assertEqual(third_kwargs["expected_output"], "NPU")
        self.assertEqual(result.output_text, "NPU")
        self.assertTrue(result.metadata["semantic_pass"])
        self.assertEqual(len(result.metadata["semantic_checks"]), 3)
        self.assertTrue(all(check["pass"] for check in result.metadata["semantic_checks"]))

    def test_run_manifest_pipeline_vlm_uses_manifest_fastvlm_cpu_stage(self):
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )
        fastvlm_cpu = DeviceStageResult(
            stage_id="fastvlm.cpu",
            status="pass",
            backend="cpu",
            latency_ms=500.0,
            response_text="A man in a blue shirt and dark suit",
            log_path="/tmp/fastvlm_cpu.log",
            metadata={},
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=30.0,
            response_text="Yes",
            log_path="/tmp/semantic_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=31.0,
            response_text="No",
            log_path="/tmp/semantic_no.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_fastvlm_cpu",
            return_value=fastvlm_cpu,
        ) as cpu_mock, mock.patch(
            "executor.device_workloads._run_fastvlm_npu",
        ) as npu_mock, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            side_effect=[gemma_yes, gemma_no],
        ):
            result = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                image_host_path=pathlib.Path("/tmp/person.jpg"),
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(result.manifest_id, "vlm-one-shot-cpu-small")
        self.assertEqual(result.output_text, fastvlm_cpu.response_text)
        self.assertEqual(result.stages[0].stage_id, "fastvlm.cpu")
        self.assertEqual(cpu_mock.call_count, 1)
        npu_mock.assert_not_called()

    def test_run_manifest_pipeline_vlm_runtime_reset_clears_fastvlm_state(self):
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )
        fastvlm_cpu = DeviceStageResult(
            stage_id="fastvlm.cpu",
            status="pass",
            backend="cpu",
            latency_ms=500.0,
            response_text="A man in a blue shirt and dark suit",
            log_path="/tmp/fastvlm_cpu.log",
            metadata={},
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=30.0,
            response_text="Yes",
            log_path="/tmp/semantic_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma270.npu",
            status="pass",
            backend="npu",
            latency_ms=31.0,
            response_text="No",
            log_path="/tmp/semantic_no.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._reset_fastvlm_runtime_state",
        ) as reset_mock, mock.patch(
            "executor.device_workloads._run_fastvlm_cpu",
            return_value=fastvlm_cpu,
        ), mock.patch(
            "executor.device_workloads._run_gemma270_npu",
            side_effect=[gemma_yes, gemma_no],
        ):
            run_manifest_pipeline(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
                image_host_path=pathlib.Path("/tmp/person.jpg"),
                runtime_reset_stage_ids=("fastvlm.cpu",),
            )

        reset_mock.assert_called_once()

    def test_run_manifest_pipeline_voice_assistant_uses_manifest_gemma1b_cpu_stage(self):
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-cpu-large",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),
            ),
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma1b.cpu",
            status="pass",
            backend="cpu",
            latency_ms=800.0,
            response_text="LAST_IS_FELLA",
            log_path="/tmp/gemma1b_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma1b.cpu",
            status="pass",
            backend="cpu",
            latency_ms=820.0,
            response_text="No",
            log_path="/tmp/gemma1b_no.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_whisper_bundle",
            return_value={
                "whisper.cpu": {
                    "backend_name": "CPU_OPENAI_TINY_EN",
                    "transcript": "And so my fella",
                    "load_ms": 6.0,
                    "init_ms": 241.0,
                    "transcribe_ms": 353.0,
                },
                "whisper.npu": {
                    "backend_name": "NPU_QUALCOMM_TINY_EN",
                    "transcript": "And so my fella",
                    "load_ms": 1.0,
                    "init_ms": 4354.0,
                    "transcribe_ms": 321.0,
                },
                "test_count": 2,
            },
        ), mock.patch(
            "executor.device_workloads._run_gemma1b_cpu",
            side_effect=[gemma_yes, gemma_no],
        ) as gemma1b_cpu_mock, mock.patch(
            "executor.device_workloads._run_gemma270_npu",
        ) as gemma270_npu_mock:
            result = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(result.stages[0].stage_id, "whisper.cpu")
        self.assertEqual(result.stages[1].stage_id, "gemma1b.cpu")
        self.assertEqual(result.output_text, "LAST_IS_FELLA")
        self.assertEqual(result.metadata["primary_stage_ids"], ["whisper.cpu", "gemma1b.cpu"])
        self.assertEqual(result.metadata["warm_preserved_stage_ids"], ["gemma1b.cpu"])
        self.assertEqual(gemma1b_cpu_mock.call_count, 2)
        first_kwargs = gemma1b_cpu_mock.call_args_list[0].kwargs
        second_kwargs = gemma1b_cpu_mock.call_args_list[1].kwargs
        self.assertIn(
            "Choose one label only: LAST_IS_FELLA or LAST_IS_NOT_FELLA.",
            first_kwargs["prompt"],
        )
        self.assertEqual(first_kwargs["expected_output"], "LAST_IS_FELLA")
        self.assertEqual(first_kwargs["constraint_regex"], "(LAST_IS_FELLA|LAST_IS_NOT_FELLA)")
        self.assertEqual(first_kwargs["max_output_tokens"], 8)
        self.assertIn(
            "Does the transcript contain the word begin? Reply exactly with yes or no.",
            second_kwargs["prompt"],
        )
        self.assertEqual(second_kwargs["expected_output"], "no")
        gemma270_npu_mock.assert_not_called()

    def test_run_manifest_pipeline_multimodal_rag_uses_manifest_gemma1b_prompt_contracts(self):
        manifest = BenchmarkRunManifest(
            manifest_id="multimodal-rag-large",
            workload_id="multimodal_rag",
            stages=(
                StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                StageExecutionSpec("gemma1b.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )
        fastvlm = DeviceStageResult(
            stage_id="fastvlm.npu",
            status="pass",
            backend="npu",
            latency_ms=250.0,
            response_text="A man with short brown hair, dressed in a blue shirt and a dark suit",
            log_path="/tmp/fastvlm.log",
            metadata={},
        )
        retrieval = DeviceStageResult(
            stage_id="embeddinggemma.cpu",
            status="pass",
            backend="cpu",
            latency_ms=125.0,
            response_text="",
            log_path="/tmp/retrieval.log",
            metadata={
                "top_hit_title": "Hardware note",
                "hits": [
                    {
                        "title": "Hardware note",
                        "text": "The vision encoder runs on the NPU.",
                    }
                ],
            },
        )
        gemma_hw = DeviceStageResult(
            stage_id="gemma1b.npu",
            status="pass",
            backend="npu",
            latency_ms=40.0,
            response_text="NPU",
            log_path="/tmp/gemma_hw.log",
            metadata={},
        )
        gemma_yes = DeviceStageResult(
            stage_id="gemma1b.npu",
            status="pass",
            backend="npu",
            latency_ms=41.0,
            response_text="Yes",
            log_path="/tmp/gemma_yes.log",
            metadata={},
        )
        gemma_no = DeviceStageResult(
            stage_id="gemma1b.npu",
            status="pass",
            backend="npu",
            latency_ms=42.0,
            response_text="No",
            log_path="/tmp/gemma_no.log",
            metadata={},
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "executor.device_workloads._run_fastvlm_stage",
            return_value=fastvlm,
        ), mock.patch(
            "executor.device_workloads._run_retrieval_stage",
            return_value=retrieval,
        ), mock.patch(
            "executor.device_workloads._run_gemma1b_npu",
            side_effect=[gemma_hw, gemma_yes, gemma_no],
        ) as gemma1b_npu_mock:
            result = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=pathlib.Path(tmpdir),
            )

        self.assertEqual(result.status, "pass")
        self.assertEqual(gemma1b_npu_mock.call_count, 3)
        first_kwargs = gemma1b_npu_mock.call_args_list[0].kwargs
        second_kwargs = gemma1b_npu_mock.call_args_list[1].kwargs
        third_kwargs = gemma1b_npu_mock.call_args_list[2].kwargs
        self.assertIn("Hardware check: answer with one token, NPU or GPU.", first_kwargs["prompt"])
        self.assertEqual(first_kwargs["expected_output"], "NPU")
        self.assertEqual(first_kwargs["constraint_regex"], "(?i)(NPU|GPU)")
        self.assertIn("Entity check: does this caption mention a man? Answer yes or no.", second_kwargs["prompt"])
        self.assertEqual(second_kwargs["expected_output"], "yes")
        self.assertEqual(second_kwargs["constraint_regex"], "(?i)(yes|no)")
        self.assertIn(
            "Does the caption describe a dog? Reply exactly with yes or no.",
            third_kwargs["prompt"],
        )
        self.assertEqual(third_kwargs["expected_output"], "no")

    def test_run_manifest_pipeline_multimodal_rag_rejects_wrong_stage_shape(self):
        manifest = BenchmarkRunManifest(
            manifest_id="broken-rag",
            workload_id="multimodal_rag",
            stages=(
                StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaisesRegex(ValueError, "requires exactly three stages"):
                run_manifest_pipeline(
                    manifest=manifest,
                    logs_dir=pathlib.Path(tmpdir),
                )


if __name__ == "__main__":
    unittest.main()
