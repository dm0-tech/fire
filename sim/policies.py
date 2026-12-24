"""Policy arms evaluated on common shocks."""

from __future__ import annotations

from dataclasses import dataclass

from sim.accounts import Accounts, settle
from sim.model import expected_operator_payoff, optimal_effort, success_probability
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
) -> dict[str, PolicyResult]:
    if not 0.0 <= shock < 1.0:
        raise ValueError("shock must be in [0, 1)")
    deposit = reward if deposit is None else deposit
    working_capital = action_capacity if working_capital is None else working_capital

    desired_contract_effort = optimal_effort(
        reward, p0, kappa, action_capacity
    )
    solvent = deposit >= reward
    feasible_contract_effort = min(desired_contract_effort, working_capital)
    expected_profit = expected_operator_payoff(
        reward, p0, feasible_contract_effort, kappa
    )
    accepted = solvent and expected_profit >= 0.0
    contract_effort = feasible_contract_effort if accepted else 0.0
    planner_effort = optimal_effort(value, p0, kappa, action_capacity)

    efforts = {
        "none": 0.0,
        "fixed": min(fixed_effort, action_capacity),
        "contract": contract_effort,
        "planner": planner_effort,
    }
    results: dict[str, PolicyResult] = {}
    for name, effort in efforts.items():
        probability = success_probability(p0, effort, kappa)
        success = shock < probability
        is_contract = name == "contract" and accepted
        promised = reward if is_contract else 0.0
        funded = deposit if is_contract else 0.0
        account = settle(
            success=success,
            value=value,
            promised_reward=promised,
            deposit=funded,
            effort=effort,
        )
        arm_expected_profit = (
            expected_operator_payoff(reward, p0, effort, kappa)
            if is_contract
            else -effort
        )
        results[name] = PolicyResult(
            name=name,
            accepted=accepted if name == "contract" else True,
            effort=effort,
            probability=probability,
            success=success,
            expected_operator_profit=arm_expected_profit,
            operator_rent=arm_expected_profit if is_contract else 0.0,
            forecasts=forecasts(
                p0=p0,
                named_effort=effort,
                performed_effort=effort,
                kappa=kappa,
            ),
            accounts=account,
        )
    return results
