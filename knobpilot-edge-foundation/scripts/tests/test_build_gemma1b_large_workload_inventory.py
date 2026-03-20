import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "build_gemma1b_large_workload_inventory.py"
    spec = importlib.util.spec_from_file_location("build_gemma1b_large_workload_inventory", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildGemma1BLargeWorkloadInventoryTest(unittest.TestCase):
    def test_build_inventory_collects_large_gemma1b_manifests(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            for relative_path in module.REPORT_SOURCES:
                report_path = root / relative_path
                report_path.parent.mkdir(parents=True, exist_ok=True)
                payload = {
                    "summary": [
                        {
                            "manifest_id": "voice_assistant__whisper.cpu@whisper.chunk2__gemma1b.npu@gemma.beam2.ctx1024.out128"
                        }
                    ],
                    "rows": [
                        {
                            "manifest_id": "multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128"
                        }
                    ],
                    "steps": [
                        {
                            "selected_manifest_id": "vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1"
                        }
                    ],
                }
                report_path.write_text(json.dumps(payload), encoding="utf-8")
            output_dir = root / "inventory"
            payload = module.build_inventory(repo_root=root, output_dir=output_dir)
            self.assertEqual({row["workload_id"] for row in payload["summary"]}, {"multimodal_rag", "voice_assistant"})
            self.assertTrue((output_dir / "report.md").is_file())
            self.assertTrue((output_dir / "rows.csv").is_file())
            detail_ids = {row["manifest_id"] for row in payload["rows"]}
            self.assertIn(
                "multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128",
                detail_ids,
            )
            self.assertIn(
                "voice_assistant__whisper.cpu@whisper.chunk2__gemma1b.npu@gemma.beam2.ctx1024.out128",
                detail_ids,
            )


if __name__ == "__main__":
    unittest.main()
