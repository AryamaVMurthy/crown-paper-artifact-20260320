"""Default workload manifests for the current paper scope."""

from __future__ import annotations

from executor.manifests import BenchmarkRunManifest, StageExecutionSpec


def build_default_workload_manifests() -> list[BenchmarkRunManifest]:
    """Build the three canonical paper workloads using feasible current lanes."""

    return [
        BenchmarkRunManifest(
            manifest_id="vlm-one-shot-default",
            workload_id="vlm_one_shot",
            stages=(
                StageExecutionSpec(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                ),
            ),
        ),
        BenchmarkRunManifest(
            manifest_id="voice-assistant-default",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                ),
                StageExecutionSpec(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                ),
            ),
        ),
        BenchmarkRunManifest(
            manifest_id="multimodal-rag-default",
            workload_id="multimodal_rag",
            stages=(
                StageExecutionSpec(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                ),
                StageExecutionSpec(
                    stage_id="embeddinggemma.gpu",
                    variant_id="embedding.topk8.rerank4.chunk256",
                ),
                StageExecutionSpec(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                ),
            ),
        ),
    ]


def build_candidate_workload_manifests() -> dict[str, list[BenchmarkRunManifest]]:
    """Build candidate manifest sets for scheduler and robustness studies."""

    return {
        "vlm_one_shot": [
            BenchmarkRunManifest(
                manifest_id="vlm-one-shot-cpu-small",
                workload_id="vlm_one_shot",
                stages=(
                    StageExecutionSpec(
                        stage_id="fastvlm.cpu",
                        variant_id="fastvlm.img512.tokens96.frames1",
                    ),
                ),
                metadata={"policy": "static_cpu"},
            ),
            BenchmarkRunManifest(
                manifest_id="vlm-one-shot-npu-small",
                workload_id="vlm_one_shot",
                stages=(
                    StageExecutionSpec(
                        stage_id="fastvlm.npu",
                        variant_id="fastvlm.img512.tokens96.frames1",
                    ),
                ),
                metadata={"policy": "support_aware"},
            ),
        ],
        "voice_assistant": [
            BenchmarkRunManifest(
                manifest_id="voice-assistant-cpu-small",
                workload_id="voice_assistant",
                stages=(
                    StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                    StageExecutionSpec("gemma270.cpu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "static_cpu"},
            ),
            BenchmarkRunManifest(
                manifest_id="voice-assistant-cpu-large",
                workload_id="voice_assistant",
                stages=(
                    StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                    StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "static_quality"},
            ),
            BenchmarkRunManifest(
                manifest_id="voice-assistant-hybrid-small",
                workload_id="voice_assistant",
                stages=(
                    StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                    StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "support_aware"},
            ),
            BenchmarkRunManifest(
                manifest_id="voice-assistant-npu-small",
                workload_id="voice_assistant",
                stages=(
                    StageExecutionSpec("whisper.npu", "whisper.chunk1.overlap_small"),
                    StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "latency_first"},
            ),
            BenchmarkRunManifest(
                manifest_id="voice-assistant-npu-large",
                workload_id="voice_assistant",
                stages=(
                    StageExecutionSpec("whisper.npu", "whisper.chunk1.overlap_small"),
                    StageExecutionSpec("gemma1b.npu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "quality_first"},
            ),
        ],
        "multimodal_rag": [
            BenchmarkRunManifest(
                manifest_id="multimodal-rag-cpu",
                workload_id="multimodal_rag",
                stages=(
                    StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
                    StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                    StageExecutionSpec("gemma270.cpu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "static_cpu"},
            ),
            BenchmarkRunManifest(
                manifest_id="multimodal-rag-mixed-gpu",
                workload_id="multimodal_rag",
                stages=(
                    StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                    StageExecutionSpec("embeddinggemma.gpu", "embedding.topk8.rerank4.chunk256"),
                    StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "support_aware"},
            ),
            BenchmarkRunManifest(
                manifest_id="multimodal-rag-mixed-cpu",
                workload_id="multimodal_rag",
                stages=(
                    StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                    StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                    StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "fallback_retrieval_cpu"},
            ),
            BenchmarkRunManifest(
                manifest_id="multimodal-rag-large",
                workload_id="multimodal_rag",
                stages=(
                    StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                    StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                    StageExecutionSpec("gemma1b.npu", "gemma.greedy.ctx1024.out32"),
                ),
                metadata={"policy": "quality_first"},
            ),
        ],
    }


def build_live_scheduler_candidate_manifests() -> dict[str, list[BenchmarkRunManifest]]:
    """Build the workload-level candidate sets that are currently bounded-quality-feasible live."""

    return build_quality_bounded_candidate_manifests()


def build_quality_bounded_candidate_manifests() -> dict[str, list[BenchmarkRunManifest]]:
    """Build candidate workload manifests filtered by checked-in bounded-quality exclusions."""

    candidate_manifests = build_candidate_workload_manifests()
    exclusions = build_live_scheduler_exclusions()
    excluded_manifest_ids = {
        workload_id: {row["manifest_id"] for row in rows}
        for workload_id, rows in exclusions.items()
    }
    return {
        workload_id: [
            manifest
            for manifest in manifests
            if manifest.manifest_id not in excluded_manifest_ids.get(workload_id, set())
        ]
        for workload_id, manifests in candidate_manifests.items()
    }


def build_live_scheduler_exclusions() -> dict[str, tuple[dict[str, str], ...]]:
    """Document the measured exclusions for the current live scheduler suite."""

    return {
        "voice_assistant": (),
        "multimodal_rag": (
            {
                "manifest_id": "multimodal-rag-cpu",
                "reason": (
                    "Excluded from the live scheduler suite because Gemma270 CPU fails the retained "
                    "caption negative-control prompt in the multimodal RAG workload."
                ),
                "evidence_log": (
                    "docs/reports/live_scheduler_baselines_rag_small_20260316/logs/"
                    "multimodal_rag/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log"
                ),
            },
        ),
    }


def infer_warm_preserved_stage_ids(manifest: BenchmarkRunManifest) -> tuple[str, ...]:
    """Return the stages that the current executor preserves as warm across requests."""

    if manifest.workload_id == "vlm_one_shot":
        if len(manifest.stages) != 1:
            raise ValueError("vlm_one_shot requires exactly one stage")
        return (manifest.stages[0].stage_id,)

    if manifest.workload_id == "voice_assistant":
        if len(manifest.stages) != 2:
            raise ValueError("voice_assistant requires exactly two stages")
        return (manifest.stages[1].stage_id,)

    if manifest.workload_id == "multimodal_rag":
        if len(manifest.stages) != 3:
            raise ValueError("multimodal_rag requires exactly three stages")
        return tuple(stage.stage_id for stage in manifest.stages)

    return tuple(stage.stage_id for stage in manifest.stages)
