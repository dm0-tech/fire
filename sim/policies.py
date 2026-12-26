"""Policy arms evaluated on common shocks."""

from __future__ import annotations

from dataclasses import dataclass

from sim.accounts import Accounts, settle
from sim.model import (
    baseline_entry_fee,
    expected_operator_payoff,
    optimal_effort,
    success_probability,
)
from sim.oracle import Forecasts, forecasts


@dataclass(frozen=True)
class PolicyResult:
    name: str
    accepted: bool
    effort: float
    probability: float
    success: bool
    expected_operator_profit: float
    operator_rent: float
    forecasts: Forecasts
    accounts: Accounts


def evaluate_policies(
    *,
    shock: float,
    p0: float,
    value: float,
    reward: float,
    kappa: float,
    action_capacity: float,
    fixed_effort: float,
    deposit: float | None = None,
    working_capital: float | None = None,
    two_part_entry_fee: float | None = None,
) -> dict[str, PolicyResult]:
    if not 0.0 <= shock < 1.0:
        raise ValueError("shock must be in [0, 1)")
    deposit = reward if deposit is None else deposit
    entry_fee = (
        baseline_entry_fee(reward, p0)
        if two_part_entry_fee is None
        else two_part_entry_fee
    )
    if entry_fee < 0.0:
        raise ValueError("two_part_entry_fee must be nonnegative")
    if working_capital is not None and working_capital < 0.0:
        raise ValueError("working_capital must be nonnegative")

    contract_wc = action_capacity if working_capital is None else working_capital
    two_part_wc = (
        action_capacity + entry_fee
        if working_capital is None
        else working_capital
    )

    desired_contract_effort = optimal_effort(
        reward, p0, kappa, action_capacity
    )
    solvent = deposit >= reward

    feasible_contract_effort = min(desired_contract_effort, contract_wc)
    expected_profit = expected_operator_payoff(
        reward, p0, feasible_contract_effort, kappa
    )
    accepted = solvent and expected_profit >= 0.0
    contract_effort = feasible_contract_effort if accepted else 0.0

    two_part_affordable = two_part_wc >= entry_fee
    feasible_two_part_effort = (
        min(desired_contract_effort, two_part_wc - entry_fee)
        if two_part_affordable
        else 0.0
    )
    two_part_expected_profit = expected_operator_payoff(
        reward, p0, feasible_two_part_effort, kappa, entry_fee=entry_fee
    )
    two_part_accepted = (
        solvent and two_part_affordable and two_part_expected_profit >= 0.0
    )
    two_part_effort = feasible_two_part_effort if two_part_accepted else 0.0

    planner_effort = optimal_effort(value, p0, kappa, action_capacity)

    efforts = {
        "none": 0.0,
        "fixed": min(fixed_effort, action_capacity),
        "contract": contract_effort,
        "two_part": two_part_effort,
        "planner": planner_effort,
    }
    accepted_by_arm = {
        "none": True,
        "fixed": True,
        "contract": accepted,
        "two_part": two_part_accepted,
        "planner": True,
    }
    results: dict[str, PolicyResult] = {}
    for name, effort in efforts.items():
        probability = success_probability(p0, effort, kappa)
        success = shock < probability
        arm_accepted = accepted_by_arm[name]
        is_contract_arm = name in ("contract", "two_part") and arm_accepted
        promised = reward if is_contract_arm else 0.0
        funded = deposit if is_contract_arm else 0.0
        fee = entry_fee if (name == "two_part" and arm_accepted) else 0.0
        account = settle(
            success=success,
            value=value,
            promised_reward=promised,
            deposit=funded,
            effort=effort,
            entry_fee=fee,
        )
        arm_expected_profit = (
            expected_operator_payoff(
                reward, p0, effort, kappa, entry_fee=fee
            )
            if is_contract_arm
            else -effort
        )
        results[name] = PolicyResult(
            name=name,
            accepted=arm_accepted,
            effort=effort,
            probability=probability,
            success=success,
            expected_operator_profit=arm_expected_profit,
            operator_rent=arm_expected_profit if is_contract_arm else 0.0,
            forecasts=forecasts(
                p0=p0,
                named_effort=effort,
                performed_effort=effort,
                kappa=kappa,
            ),
            accounts=account,
        )
    return results
