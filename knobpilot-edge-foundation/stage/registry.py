"""Verified stage registry for the current SM8750 repo surface."""

from __future__ import annotations

from stage.models import StageDefinition


def build_default_registry() -> dict[str, StageDefinition]:
    """Return the concrete stage registry for the current verified matrix."""

    return {
        "fastvlm.cpu": StageDefinition(
            stage_id="fastvlm.cpu",
            family="fastvlm",
            backend="cpu",
            description="FastVLM end-to-end on CPU",
        ),
        "fastvlm.npu": StageDefinition(
            stage_id="fastvlm.npu",
            family="fastvlm",
            backend="npu",
            description="FastVLM end-to-end on NPU with accepted hybrid helpers",
            hybrid_allowed=True,
        ),
        "gemma1b.cpu": StageDefinition(
            stage_id="gemma1b.cpu",
            family="gemma",
            backend="cpu",
            description="Gemma 1B on CPU",
            notes="Semantically caveated but executable",
        ),
        "gemma1b.npu": StageDefinition(
            stage_id="gemma1b.npu",
            family="gemma",
            backend="npu",
            description="Gemma 1B on hybrid NPU path",
            hybrid_allowed=True,
        ),
        "gemma270.cpu": StageDefinition(
            stage_id="gemma270.cpu",
            family="gemma",
            backend="cpu",
            description="Gemma 270M on CPU",
        ),
        "gemma270.npu": StageDefinition(
            stage_id="gemma270.npu",
            family="gemma",
            backend="npu",
            description="Gemma 270M on hybrid NPU path",
            hybrid_allowed=True,
        ),
        "embeddinggemma.cpu": StageDefinition(
            stage_id="embeddinggemma.cpu",
            family="embedding_retrieval",
            backend="cpu",
            description="EmbeddingGemma retrieval on CPU",
        ),
        "embeddinggemma.gpu": StageDefinition(
            stage_id="embeddinggemma.gpu",
            family="embedding_retrieval",
            backend="gpu",
            description="EmbeddingGemma retrieval on GPU",
        ),
        "whisper.cpu": StageDefinition(
            stage_id="whisper.cpu",
            family="whisper",
            backend="cpu",
            description="Whisper Tiny STT on CPU",
        ),
        "whisper.npu": StageDefinition(
            stage_id="whisper.npu",
            family="whisper",
            backend="npu",
            description="Whisper Tiny STT on hybrid NPU path",
            hybrid_allowed=True,
        ),
    }
