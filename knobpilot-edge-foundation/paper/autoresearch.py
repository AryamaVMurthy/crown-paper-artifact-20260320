"""Bounded autoresearch controller for the CASES paper workflow."""

from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass
from typing import Protocol


ROLE_ORDER = (
    "novelty_critic",
    "bottleneck_finder",
    "experiment_designer",
    "simulator_improver",
    "integration_planner",
    "paper_drafter",
)


ROLE_PROMPTS = {
    "novelty_critic": "Identify the single weakest novelty claim and tighten it.",
    "bottleneck_finder": "Identify the dominant measured bottleneck for latency, memory, and transfer.",
    "experiment_designer": "Design one decisive falsification experiment grounded in existing artifacts.",
    "simulator_improver": "Diagnose simulator error and propose one interpretable model improvement.",
    "integration_planner": "Accept at most one new integration; reject the rest with justification.",
    "paper_drafter": "Update abstract, contributions, and evaluation story without overclaiming.",
}


@dataclass(frozen=True)
class LoopOutput:
    critique: str
    idea: str
    experiment: str
    implementation_delta: str
    decision: str
    changed_metrics: bool


@dataclass(frozen=True)
class LoopRecord:
    index: int
    role: str
    output: LoopOutput
    measurement_required: bool = False


@dataclass(frozen=True)
class AutoresearchLedger:
    loops: tuple[LoopRecord, ...]

    def to_dict(self) -> dict[str, object]:
        return {"loops": [self._record_to_dict(record) for record in self.loops]}

    @staticmethod
    def _record_to_dict(record: LoopRecord) -> dict[str, object]:
        payload = asdict(record)
        payload["output"] = asdict(record.output)
        return payload


@dataclass(frozen=True)
class AutoresearchLoopConfig:
    min_loops: int = 25
    max_loops: int = 25
    stall_limit: int = 3


class LoopBackend(Protocol):
    def run_loop(
        self,
        role: str,
        prompt: str,
        context: dict[str, object],
        loop_index: int,
        prior_loops: tuple[LoopRecord, ...],
    ) -> LoopOutput:
        ...


class StaticLoopBackend:
    """Test helper backend that cycles through a predefined output list."""

    def __init__(self, outputs: list[LoopOutput]):
        if not outputs:
            raise ValueError("StaticLoopBackend requires at least one output")
        self._outputs = outputs
        self._index = 0

    def run_loop(
        self,
        role: str,
        prompt: str,
        context: dict[str, object],
        loop_index: int,
        prior_loops: tuple[LoopRecord, ...],
    ) -> LoopOutput:
        output = self._outputs[self._index % len(self._outputs)]
        self._index += 1
        return output


class SubprocessJsonBackend:
    """Run an external agent command that reads JSON on stdin and returns JSON."""

    def __init__(self, command: list[str]):
        if not command:
            raise ValueError("SubprocessJsonBackend requires a command")
        self._command = command

    def run_loop(
        self,
        role: str,
        prompt: str,
        context: dict[str, object],
        loop_index: int,
        prior_loops: tuple[LoopRecord, ...],
    ) -> LoopOutput:
        payload = {
            "role": role,
            "prompt": prompt,
            "context": context,
            "loop_index": loop_index,
            "prior_loops": AutoresearchLedger(prior_loops).to_dict()["loops"],
        }
        result = subprocess.run(
            self._command,
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"Autoresearch backend failed with rc={result.returncode}: {result.stderr.strip()}"
            )
        try:
            decoded = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Autoresearch backend returned invalid JSON") from exc
        return LoopOutput(
            critique=str(decoded["critique"]),
            idea=str(decoded["idea"]),
            experiment=str(decoded["experiment"]),
            implementation_delta=str(decoded["implementation_delta"]),
            decision=str(decoded["decision"]),
            changed_metrics=bool(decoded["changed_metrics"]),
        )


class AutoresearchController:
    """Run the bounded six-role research loop for a minimum number of iterations."""

    def __init__(self, backend: LoopBackend, config: AutoresearchLoopConfig | None = None):
        self.backend = backend
        self.config = config or AutoresearchLoopConfig()

    def build_prompt(self, role: str, context: dict[str, object]) -> str:
        return (
            f"Role: {role}\n"
            f"Task: {ROLE_PROMPTS[role]}\n"
            f"Current claim: {context['current_claim']}\n"
            f"Architecture: {context['architecture_summary']}\n"
            "Return exactly: critique, idea, experiment, implementation_delta, decision, changed_metrics."
        )

    def run(
        self,
        *,
        current_claim: str,
        architecture_summary: str,
        backend_matrix: dict[str, object],
        experiment_results: dict[str, object],
        simulator_error_report: dict[str, object],
        open_problems: list[str],
    ) -> AutoresearchLedger:
        context = {
            "current_claim": current_claim,
            "architecture_summary": architecture_summary,
            "backend_matrix": backend_matrix,
            "experiment_results": experiment_results,
            "simulator_error_report": simulator_error_report,
            "open_problems": open_problems,
        }

        loops: list[LoopRecord] = []
        stalled_loops = 0
        total_loops = max(self.config.min_loops, self.config.max_loops)
        for index in range(1, total_loops + 1):
            role = ROLE_ORDER[(index - 1) % len(ROLE_ORDER)]
            if stalled_loops >= self.config.stall_limit:
                loops.append(
                    LoopRecord(
                        index=index,
                        role=role,
                        output=LoopOutput(
                            critique="Measurement required before more research loops.",
                            idea="Pause new ideas until fresh empirical artifacts exist.",
                            experiment="Run new calibration or workload measurement.",
                            implementation_delta="none",
                            decision="measurement_required",
                            changed_metrics=False,
                        ),
                        measurement_required=True,
                    )
                )
                continue

            prompt = self.build_prompt(role=role, context=context)
            output = self.backend.run_loop(
                role=role,
                prompt=prompt,
                context=context,
                loop_index=index,
                prior_loops=tuple(loops),
            )
            loops.append(LoopRecord(index=index, role=role, output=output))
            if output.changed_metrics:
                stalled_loops = 0
            else:
                stalled_loops += 1

        return AutoresearchLedger(loops=tuple(loops))
