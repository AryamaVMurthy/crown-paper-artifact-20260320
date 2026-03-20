"""Interval-aware autoresearch scheduling helpers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
import time

from .autoresearch import AutoresearchController, LoopOutput, LoopRecord, ROLE_ORDER


@dataclass(frozen=True)
class ScheduledLoopRecord:
    index: int
    role: str
    scheduled_at: str
    output: LoopOutput
    measurement_required: bool = False

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["output"] = asdict(self.output)
        return payload


@dataclass(frozen=True)
class IntervalAutoresearchSession:
    time_mode: str
    interval_minutes: int
    start_time: str
    loops: tuple[ScheduledLoopRecord, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "time_mode": self.time_mode,
            "interval_minutes": self.interval_minutes,
            "start_time": self.start_time,
            "loops": [loop.to_dict() for loop in self.loops],
        }


def run_interval_session(
    *,
    controller: AutoresearchController,
    interval_minutes: int,
    start_time: datetime,
    time_mode: str,
    current_claim: str,
    architecture_summary: str,
    backend_matrix: dict[str, object],
    experiment_results: dict[str, object],
    simulator_error_report: dict[str, object],
    open_problems: list[str],
) -> IntervalAutoresearchSession:
    if interval_minutes <= 0:
        raise ValueError("interval_minutes must be positive")
    if time_mode not in {"simulate", "sleep"}:
        raise ValueError("time_mode must be 'simulate' or 'sleep'")

    context = {
        "current_claim": current_claim,
        "architecture_summary": architecture_summary,
        "backend_matrix": backend_matrix,
        "experiment_results": experiment_results,
        "simulator_error_report": simulator_error_report,
        "open_problems": open_problems,
    }

    loops: list[ScheduledLoopRecord] = []
    prior_loops: list[LoopRecord] = []
    stalled_loops = 0
    total_loops = max(controller.config.min_loops, controller.config.max_loops)
    for index in range(1, total_loops + 1):
        role = ROLE_ORDER[(index - 1) % len(ROLE_ORDER)]
        scheduled_at = start_time + timedelta(minutes=interval_minutes * (index - 1))
        if time_mode == "sleep":
            now = datetime.now(tz=scheduled_at.tzinfo)
            delay_s = (scheduled_at - now).total_seconds()
            if delay_s > 0:
                time.sleep(delay_s)
        if stalled_loops >= controller.config.stall_limit:
            output = LoopOutput(
                critique="Measurement required before more research loops.",
                idea="Pause new ideas until fresh empirical artifacts exist.",
                experiment="Run new calibration or workload measurement.",
                implementation_delta="none",
                decision="measurement_required",
                changed_metrics=False,
            )
            loop = ScheduledLoopRecord(
                index=index,
                role=role,
                scheduled_at=scheduled_at.isoformat(),
                output=output,
                measurement_required=True,
            )
            loops.append(loop)
            prior_loops.append(LoopRecord(index=index, role=role, output=output, measurement_required=True))
            continue

        prompt = controller.build_prompt(role=role, context=context)
        output = controller.backend.run_loop(
            role=role,
            prompt=prompt,
            context=context,
            loop_index=index,
            prior_loops=tuple(prior_loops),
        )
        if output.changed_metrics:
            stalled_loops = 0
        else:
            stalled_loops += 1
        loop = ScheduledLoopRecord(
            index=index,
            role=role,
            scheduled_at=scheduled_at.isoformat(),
            output=output,
        )
        loops.append(loop)
        prior_loops.append(LoopRecord(index=index, role=role, output=output))

    return IntervalAutoresearchSession(
        time_mode=time_mode,
        interval_minutes=interval_minutes,
        start_time=start_time.isoformat(),
        loops=tuple(loops),
    )
