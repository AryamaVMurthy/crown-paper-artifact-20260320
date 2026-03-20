"""Discrete variant catalog used by manifests and scheduler."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StageVariant:
    variant_id: str
    family: str
    knobs: dict[str, object]
    quality_prior: float


class VariantCatalog:
    """In-memory catalog of discrete compiled variants."""

    def __init__(self, variants: list[StageVariant]):
        self._variants = {variant.variant_id: variant for variant in variants}

    def get(self, variant_id: str) -> StageVariant:
        try:
            return self._variants[variant_id]
        except KeyError as exc:
            raise ValueError(f"Variant {variant_id!r} not found in catalog") from exc

    def variants_for_family(self, family: str) -> list[StageVariant]:
        return [variant for variant in self._variants.values() if variant.family == family]

    def all(self) -> list[StageVariant]:
        return list(self._variants.values())


def _fastvlm_variants() -> list[StageVariant]:
    variants: list[StageVariant] = []
    for image_size in (384, 512, 768):
        for visual_tokens in (96, 128, 160, 192, 224, 256):
            variant_id = f"fastvlm.img{image_size}.tokens{visual_tokens}.frames1"
            quality = 0.86 + (image_size / 7680.0) + (visual_tokens / 3200.0)
            variants.append(
                StageVariant(
                    variant_id=variant_id,
                    family="fastvlm",
                    knobs={
                        "image_size": image_size,
                        "visual_tokens": visual_tokens,
                        "frames": 1,
                    },
                    quality_prior=round(min(0.99, quality), 4),
                )
            )
    return variants


def _gemma_variants() -> list[StageVariant]:
    variants: list[StageVariant] = []
    for decode_mode in ("greedy", "beam2", "beam4"):
        for max_output_tokens in (32, 64, 128):
            beam_width = 1 if decode_mode == "greedy" else int(decode_mode[-1])
            variant_id = f"gemma.{decode_mode}.ctx1024.out{max_output_tokens}"
            quality = 0.82 + (beam_width * 0.02) + (max_output_tokens / 2048.0)
            variants.append(
                StageVariant(
                    variant_id=variant_id,
                    family="gemma",
                    knobs={
                        "decode_mode": decode_mode,
                        "beam_width": beam_width,
                        "max_output_tokens": max_output_tokens,
                        "context_tokens": 1024,
                    },
                    quality_prior=round(min(0.99, quality), 4),
                )
            )
    return variants


def _whisper_variants() -> list[StageVariant]:
    variants: list[StageVariant] = []
    overlaps = {"none": 0.0, "small": 0.1, "medium": 0.2}
    for chunk_seconds in (0.5, 1.0, 2.0):
        chunk_label = "0p5" if chunk_seconds == 0.5 else str(int(chunk_seconds))
        for overlap_label, overlap_fraction in overlaps.items():
            variant_id = f"whisper.chunk{chunk_label}.overlap_{overlap_label}"
            quality = 0.84 + min(0.08, chunk_seconds * 0.03 + overlap_fraction * 0.1)
            variants.append(
                StageVariant(
                    variant_id=variant_id,
                    family="whisper",
                    knobs={
                        "chunk_seconds": chunk_seconds,
                        "overlap_fraction": overlap_fraction,
                    },
                    quality_prior=round(min(0.98, quality), 4),
                )
            )
    return variants


def _retrieval_variants() -> list[StageVariant]:
    variants: list[StageVariant] = []
    for top_k in (4, 8, 16):
        for rerank_depth in (0, 4, 8):
            variant_id = f"embedding.topk{top_k}.rerank{rerank_depth}.chunk256"
            quality = 0.78 + (top_k / 128.0) + (rerank_depth / 256.0)
            variants.append(
                StageVariant(
                    variant_id=variant_id,
                    family="embedding_retrieval",
                    knobs={
                        "top_k": top_k,
                        "rerank_depth": rerank_depth,
                        "chunk_tokens": 256,
                    },
                    quality_prior=round(min(0.97, quality), 4),
                )
            )
    return variants


def build_default_catalog(_registry: dict[str, object]) -> VariantCatalog:
    """Build the default discrete catalog for the current paper scope."""

    variants = (
        _fastvlm_variants()
        + _gemma_variants()
        + _whisper_variants()
        + _retrieval_variants()
    )
    return VariantCatalog(variants)
