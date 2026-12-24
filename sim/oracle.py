"""Benchmark forecasts that never inspect the realized shock."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from sim.model import success_probability


@dataclass(frozen=True)
class Forecasts:
    no_response: float
    named_action: float
    committed_policy: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def forecasts(
    *,
    p0: float,
    named_effort: float,
    performed_effort: float,
    kappa: float,
) -> Forecasts:
    return Forecasts(
        no_response=success_probability(p0, 0.0, kappa),
        named_action=success_probability(p0, named_effort, kappa),
        committed_policy=success_probability(p0, performed_effort, kappa),
    )
