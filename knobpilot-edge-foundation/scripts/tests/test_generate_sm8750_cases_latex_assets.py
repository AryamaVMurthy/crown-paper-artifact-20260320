import csv
import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "generate_sm8750_cases_latex_assets.py"
    )
    spec = importlib.util.spec_from_file_location(
        "generate_sm8750_cases_latex_assets",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class GenerateSm8750CasesLatexAssetsTest(unittest.TestCase):
    def test_parse_fastvlm_budget_rows_reads_known_budgets(self):
        module = load_module()
        report_path = (
            pathlib.Path(__file__).resolve().parents[2]
            / "docs/reports/2026-03-08-fastvlm-budget-sweep.md"
        )

        rows = module.parse_fastvlm_budget_rows(report_path)

        self.assertEqual(rows[0]["budget"], 96)
        self.assertAlmostEqual(rows[0]["ttft_ms"], 101.029)
        self.assertEqual(rows[-1]["budget"], 256)
        self.assertAlmostEqual(rows[-1]["ttft_ms"], 280.211)

    def test_generate_assets_writes_expected_csvs(self):
        module = load_module()
        repo_root = pathlib.Path(__file__).resolve().parents[2]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            manifest = module.generate_assets(output_dir=output_dir, repo_root=repo_root)

            expected_files = {
                "cache_state_speedups.csv",
                "backend_win_regions.csv",
                "fastvlm_budget_tradeoff.csv",
                "fastvlm_state_comparison.csv",
                "heterogeneous_decomposition.csv",
                "heterogeneous_ownership_summary.csv",
                "knob_speedups.csv",
                "knobpilot_workload_comparisons.csv",
                "live_scheduler_policies.csv",
                "measured_vs_live_speedups.csv",
                "mixed_stream_pressure.csv",
                "preload_first_request_latencies.csv",
                "repeated_backend_state.csv",
                "resident_window_drift.csv",
                "resident_window_speedups.csv",
                "scheduler_ablation.csv",
                "selected_prediction_errors.csv",
                "simulator_error_stage_groups.csv",
                "state_robustness_summary.csv",
                "stream_drift.csv",
                "stream_policies_pass_only.csv",
                "stream_policy_failures.csv",
                "npu_pressure.csv",
                "workload_scheduler_results.csv",
                "manifest.json",
            }
            self.assertEqual(set(manifest["files"]), expected_files)
            for name in expected_files:
                self.assertTrue((output_dir / name).is_file(), name)

            with (output_dir / "knobpilot_workload_comparisons.csv").open(
                encoding="utf-8"
            ) as handle:
                workload_rows = list(csv.DictReader(handle))
            voice_row = next(row for row in workload_rows if row["workload_id"] == "voice_assistant")
            self.assertEqual(voice_row["candidate_label"], "voice-assistant-hybrid-small")
            self.assertAlmostEqual(float(voice_row["latency_speedup"]), 1.6720317126474598)

            with (output_dir / "fastvlm_state_comparison.csv").open(
                encoding="utf-8"
            ) as handle:
                state_rows = list(csv.DictReader(handle))
            reset_npu = next(
                row for row in state_rows if row["state"] == "true_reset" and row["backend"] == "npu"
            )
            self.assertAlmostEqual(float(reset_npu["latency_ms"]), 5637.013664803817)

            with (output_dir / "live_scheduler_policies.csv").open(
                encoding="utf-8"
            ) as handle:
                live_policy_rows = list(csv.DictReader(handle))
            static_row = next(row for row in live_policy_rows if row["policy_id"] == "static_isolated_best")
            self.assertEqual(static_row["status"], "fail")
            self.assertAlmostEqual(float(static_row["total_latency_ms"]), 12426.5781)

            with (output_dir / "cache_state_speedups.csv").open(
                encoding="utf-8"
            ) as handle:
                cache_rows = list(csv.DictReader(handle))
            stage_ids = {row["stage_id"] for row in cache_rows}
            self.assertIn("fastvlm.cpu", stage_ids)
            self.assertIn("gemma1b.cpu", stage_ids)
            self.assertNotIn("fastvlm.npu", stage_ids)
            gemma1b_cpu = next(row for row in cache_rows if row["stage_id"] == "gemma1b.cpu")
            self.assertAlmostEqual(float(gemma1b_cpu["best_speedup_vs_baseline"]), 8.389624474865569)

            with (output_dir / "knob_speedups.csv").open(encoding="utf-8") as handle:
                knob_rows = list(csv.DictReader(handle))
            top_row = max(knob_rows, key=lambda row: float(row["speedup"]))
            self.assertEqual(top_row["knob"], "Gemma1B CPU cache")
            self.assertAlmostEqual(float(top_row["speedup"]), 8.389624474865569)

            with (output_dir / "preload_first_request_latencies.csv").open(
                encoding="utf-8"
            ) as handle:
                preload_rows = list(csv.DictReader(handle))
            vlm_preload = next(row for row in preload_rows if row["workload_id"] == "vlm_one_shot")
            self.assertAlmostEqual(float(vlm_preload["first_request_speedup"]), 1.1018656046380098)

            with (output_dir / "resident_window_speedups.csv").open(
                encoding="utf-8"
            ) as handle:
                resident_rows = list(csv.DictReader(handle))
            req64 = next(row for row in resident_rows if row["request_count"] == "64")
            self.assertEqual(req64["num_cpu_threads"], "8")
            self.assertAlmostEqual(
                float(req64["preload_inclusive_speedup"]),
                16.050009211767804,
            )

            with (output_dir / "backend_win_regions.csv").open(
                encoding="utf-8"
            ) as handle:
                win_rows = list(csv.DictReader(handle))
            reset_vlm = next(
                row for row in win_rows if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "true_reset"
            )
            self.assertEqual(reset_vlm["winner_backend_family"], "npu_only")
            resident = next(
                row for row in win_rows if row["workload_id"] == "gemma1b_cpu_resident_window"
            )
            self.assertAlmostEqual(float(resident["headline_speedup"]), 16.050009211767804)

            with (output_dir / "state_robustness_summary.csv").open(
                encoding="utf-8"
            ) as handle:
                robustness_rows = list(csv.DictReader(handle))
            direct_warm_vlm = next(
                row
                for row in robustness_rows
                if row["workload_id"] == "vlm_one_shot"
                and row["state_regime"] == "warm_cache"
                and row["evidence_class"] == "direct_live"
            )
            self.assertEqual(direct_warm_vlm["winner_backend_family"], "cpu")
            modeled_vlm = next(
                row
                for row in robustness_rows
                if row["workload_id"] == "vlm_one_shot"
                and row["state_regime"] == "warm_cache_headroom"
            )
            self.assertEqual(modeled_vlm["winner_backend_family"], "npu_only")
            thermal_voice = next(
                row
                for row in robustness_rows
                if row["workload_id"] == "voice_assistant"
                and row["state_regime"] == "thermal_pressure"
            )
            self.assertEqual(thermal_voice["winner_backend_family"], "heterogeneous_cpu_npu")

            with (output_dir / "repeated_backend_state.csv").open(
                encoding="utf-8"
            ) as handle:
                repeated_rows = list(csv.DictReader(handle))
            repeated_vlm_warm = next(
                row
                for row in repeated_rows
                if row["workload_id"] == "vlm_one_shot"
                and row["state_regime"] == "warm_cache"
            )
            self.assertEqual(repeated_vlm_warm["winner_backend_family"], "cpu")
            self.assertEqual(repeated_vlm_warm["repeat_count"], "3")
            repeated_vlm_reset = next(
                row
                for row in repeated_rows
                if row["workload_id"] == "vlm_one_shot"
                and row["state_regime"] == "true_reset"
            )
            self.assertEqual(repeated_vlm_reset["winner_backend_family"], "npu_only")

            with (output_dir / "mixed_stream_pressure.csv").open(
                encoding="utf-8"
            ) as handle:
                mixed_stream_rows = list(csv.DictReader(handle))
            rag_reference = next(
                row
                for row in mixed_stream_rows
                if row["policy_id"] == "scheduler_support_cache_aware"
                and row["step_id"] == "step-001-rag-cold"
            )
            self.assertEqual(rag_reference["selected_manifest_id"], "multimodal-rag-mixed-cpu")
            self.assertEqual(rag_reference["stable_selected_manifest"], "True")

            with (output_dir / "scheduler_ablation.csv").open(
                encoding="utf-8"
            ) as handle:
                ablation_rows = list(csv.DictReader(handle))
            voice_budgeted = next(
                row
                for row in ablation_rows
                if row["scenario_id"] == "voice_repeat_hot"
                and row["policy_id"] == "scheduler_support_warmset_budgeted"
            )
            self.assertGreater(float(voice_budgeted["speedup_vs_cache_aware"]), 1.0)
            mixed_budgeted = next(
                row
                for row in ablation_rows
                if row["scenario_id"] == "mixed_default"
                and row["policy_id"] == "scheduler_support_warmset_budgeted"
            )
            self.assertLess(float(mixed_budgeted["speedup_vs_cache_aware"]), 1.0)

            with (output_dir / "stream_drift.csv").open(
                encoding="utf-8"
            ) as handle:
                drift_rows = list(csv.DictReader(handle))
            rag_drift = next(row for row in drift_rows if row["step_id"] == "step-001-rag-cold")
            self.assertEqual(rag_drift["selected_manifest_id"], "multimodal-rag-mixed-cpu")

            with (output_dir / "npu_pressure.csv").open(
                encoding="utf-8"
            ) as handle:
                pressure_rows = list(csv.DictReader(handle))
            baseline_signal = next(row for row in pressure_rows if row["signal_id"] == "baseline_winner")
            self.assertEqual(baseline_signal["winner_manifest_id"], "multimodal-rag-mixed-cpu")

            with (output_dir / "simulator_error_stage_groups.csv").open(
                encoding="utf-8"
            ) as handle:
                simulator_group_rows = list(csv.DictReader(handle))
            fastvlm_group = next(row for row in simulator_group_rows if row["group_id"] == "fastvlm")
            self.assertEqual(fastvlm_group["source_family"], "live_workload_proxy")
            self.assertGreater(float(fastvlm_group["mean_latency_ape"]), 10.0)

            with (output_dir / "resident_window_drift.csv").open(
                encoding="utf-8"
            ) as handle:
                drift_rows = list(csv.DictReader(handle))
            drift_64_preloaded = next(
                row
                for row in drift_rows
                if row["request_count"] == "64" and row["mode"] == "preloaded_warm"
            )
            self.assertLess(abs(float(drift_64_preloaded["steady_late_vs_steady_early_ratio"]) - 1.0), 0.01)

            with (output_dir / "workload_scheduler_results.csv").open(
                encoding="utf-8"
            ) as handle:
                baseline_rows = list(csv.DictReader(handle))
            rag_row = next(row for row in baseline_rows if row["workload_id"] == "multimodal_rag")
            self.assertEqual(rag_row["baseline_label"], "best_alternative")
            self.assertAlmostEqual(float(rag_row["speedup_vs_baseline"]), 1.267771160437528)

            with (output_dir / "heterogeneous_ownership_summary.csv").open(
                encoding="utf-8"
            ) as handle:
                ownership_rows = list(csv.DictReader(handle))
            voice_ownership = next(row for row in ownership_rows if row["workload_id"] == "voice_assistant")
            self.assertEqual(voice_ownership["best_manifest_id"], "voice-assistant-hybrid-small")
            self.assertEqual(voice_ownership["best_backend_pattern"], "cpu->npu")
            self.assertEqual(voice_ownership["ownership_class"], "heterogeneous")

            with (output_dir / "heterogeneous_decomposition.csv").open(
                encoding="utf-8"
            ) as handle:
                decomposition_rows = list(csv.DictReader(handle))
            rag_decomposition = next(
                row for row in decomposition_rows if row["manifest_id"] == "multimodal-rag-mixed-cpu"
            )
            self.assertEqual(rag_decomposition["backend_pattern"], "npu->cpu->npu")
            decomposition_report = json.loads(
                (
                    repo_root
                    / "docs/reports/heterogeneous_stage_decomposition_20260318/report.json"
                ).read_text(encoding="utf-8")
            )
            expected_rag = next(
                row
                for row in decomposition_report["rows"]
                if row["manifest_id"] == "multimodal-rag-mixed-cpu"
            )
            self.assertAlmostEqual(
                float(rag_decomposition["primary_latency_ms"]),
                float(expected_rag["primary_latency_ms"]),
            )
            self.assertAlmostEqual(
                float(rag_decomposition["validation_latency_ms"]),
                float(expected_rag["validation_latency_ms"]),
            )
            self.assertAlmostEqual(
                float(rag_decomposition["validation_share_pct"]),
                float(expected_rag["validation_share_pct"]),
            )
            self.assertAlmostEqual(
                float(rag_decomposition["predicted_transfer_mb"]),
                float(expected_rag["predicted_transfer_mb"]),
            )


if __name__ == "__main__":
    unittest.main()
