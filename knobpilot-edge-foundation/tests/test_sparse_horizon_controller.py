"""Tests for sparse profile gating and repeat-horizon control."""

from __future__ import annotations

from pathlib import Path
import unittest

from scheduler.profile_gate import load_npu_combo_bank, load_phase_ownership_bank, load_sparse_controller_bank


class SparseHorizonControllerTest(unittest.TestCase):
    def test_load_sparse_controller_bank_reads_retained_profile_ids(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        bank = load_sparse_controller_bank(repo_root=repo_root)

        self.assertEqual(
            bank.sparse_profile_ids,
            (
                "doc_modeled_cache_hot",
                "measured_cpu_cache_warm",
                "measured_npu_vtcm_8mb",
            ),
        )
        self.assertEqual(bank.profile_family_reduction_ratio, 7.0)
        self.assertEqual(bank.exact_winner_match_rate, 1.0)

    def test_load_sparse_controller_bank_fails_fast_when_report_missing(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_sparse_controller_bank(repo_root=Path("/tmp/definitely-not-a-repo"))

    def test_load_phase_ownership_bank_reads_retained_backend_regions(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        bank = load_phase_ownership_bank(repo_root=repo_root)

        self.assertEqual(bank.row_count, 6)
        self.assertEqual(
            bank.winner_backend_family_by_workload_state[("voice_assistant", "cold_cache")],
            "heterogeneous_cpu_npu",
        )
        self.assertEqual(
            bank.winner_manifest_id_by_workload_state[("gemma1b_cpu_resident_window", "warm_resident")],
            "gemma1b.cpu.resident_window",
        )
        self.assertEqual(bank.headline_speedup_by_workload_state[("multimodal_rag", "cold_cache")], 1.267771160437528)

    def test_load_phase_ownership_bank_fails_fast_when_report_missing(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_phase_ownership_bank(repo_root=Path("/tmp/definitely-not-a-repo"))

    def test_load_npu_combo_bank_reads_gemma1b_and_gemma270_surfaces(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        bank = load_npu_combo_bank(repo_root=repo_root)

        self.assertEqual(bank.row_count_by_stage["gemma1b.npu"], 12)
        self.assertEqual(bank.best_combo_by_stage["gemma1b.npu"], ("burst", 0))
        self.assertEqual(bank.best_speedup_by_stage["gemma1b.npu"], 1.0)
        self.assertEqual(bank.best_combo_by_stage["gemma270.npu"], ("burst", 0))
        self.assertGreater(bank.best_speedup_by_stage["gemma270.npu"], 6.0)

    def test_load_npu_combo_bank_fails_fast_when_report_missing(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_npu_combo_bank(repo_root=Path("/tmp/definitely-not-a-repo"))


if __name__ == "__main__":
    unittest.main()
