"""Pure choice and physical-response functions."""

from __future__ import annotations

import math


def success_probability(p0: float, effort: float, kappa: float) -> float:
    if not 0.0 < p0 < 1.0:
        raise ValueError("p0 must be strictly between zero and one")
    if effort < 0.0 or kappa < 0.0:
        raise ValueError("effort and kappa must be nonnegative")
    return 1.0 - (1.0 - p0) * math.exp(-kappa * effort)


def baseline_entry_fee(reward: float, p0: float) -> float:
    """Entry fee equal to the expected reward under no-response baseline p0."""
    if reward < 0.0:
        raise ValueError("reward must be nonnegative")
    if not 0.0 < p0 < 1.0:
        raise ValueError("p0 must be strictly between zero and one")
    return reward * p0


def expected_operator_payoff(
    reward: float,
    p0: float,
    effort: float,
    kappa: float,
    financing_cost: float = 0.0,
    expected_liability_cost: float = 0.0,
    failure_exposure: float = 0.0,
    entry_fee: float = 0.0,
) -> float:
    if entry_fee < 0.0:
        raise ValueError("entry_fee must be nonnegative")
    probability = success_probability(p0, effort, kappa)
    receipts = reward * probability + failure_exposure * (1.0 - probability)
    return receipts - entry_fee - effort - financing_cost - expected_liability_cost


def optimal_effort(
    reward: float,
    p0: float,
    kappa: float,
    action_capacity: float,
    failure_exposure: float = 0.0,
) -> float:
    """Closed-form optimum with a payment on success and optional failure."""
    if reward < 0.0 or action_capacity < 0.0 or failure_exposure < 0.0:
        raise ValueError("payments and capacity must be nonnegative")
    if kappa == 0.0 or action_capacity == 0.0:
        return 0.0
    effective_reward = reward - failure_exposure
    marginal_scale = effective_reward * kappa * (1.0 - p0)
    if marginal_scale <= 1.0:
        return 0.0
    return min(action_capacity, math.log(marginal_scale) / kappa)


def grid_optimal_effort(
    reward: float,
    p0: float,
    kappa: float,
    action_capacity: float,
    failure_exposure: float = 0.0,
    entry_fee: float = 0.0,
    steps: int = 100_000,
) -> float:
    """Independent transparent grid check of the closed-form choice."""
    if steps <= 0:
        raise ValueError("steps must be positive")
    best_effort = 0.0
    best_payoff = -math.inf
    for index in range(steps + 1):
        effort = action_capacity * index / steps
        payoff = expected_operator_payoff(
            reward,
            p0,
            effort,
            kappa,
            failure_exposure=failure_exposure,
            entry_fee=entry_fee,
        )
        if payoff > best_payoff:
            best_payoff = payoff
            best_effort = effort
    return best_effort
