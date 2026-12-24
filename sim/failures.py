"""Cheapest explicit countermodels required by the phase-1 prompt."""

from __future__ import annotations

import math

from sim import config
from sim.accounts import settle
from sim.model import expected_operator_payoff, optimal_effort, success_probability
from sim.oracle import forecasts
from sim.policies import evaluate_policies


def run_failure_probes() -> dict[str, object]:
    p0 = 0.2
    promised_effort = optimal_effort(
        config.REWARD, p0, config.KAPPA, config.ACTION_CAPACITY
    )

    ineffective_chosen = optimal_effort(
        config.REWARD, p0, 0.0, config.ACTION_CAPACITY
    )
    ineffective_forced_probability = success_probability(p0, 2.0, 0.0)

    shirking_forecasts = forecasts(
        p0=p0,
        named_effort=promised_effort,
        performed_effort=0.0,
        kappa=config.KAPPA,
    )

    quote_before = 0.3
    quote_after = 0.9
    physical_probability = success_probability(p0, 0.0, config.KAPPA)

    failure_exposure = 25.0
    adverse_effort = optimal_effort(
        config.REWARD,
        p0,
        config.KAPPA,
        config.ACTION_CAPACITY,
        failure_exposure=failure_exposure,
    )

    capacity = 0.5
    capacity_effort = optimal_effort(
        config.REWARD, p0, config.KAPPA, capacity
    )
    reliability_target = 1.0 - 1.0 / (config.REWARD * config.KAPPA)
    capacity_probability = success_probability(
        p0, capacity_effort, config.KAPPA
    )

    funded_effort = promised_effort
    withdrawn_effort = optimal_effort(
        0.0, p0, config.KAPPA, config.ACTION_CAPACITY
    )
    delayed_effort = optimal_effort(
        config.REWARD, p0, 0.0, config.ACTION_CAPACITY
    )

    insolvent_deposit = config.REWARD - 5.0
    insolvent_offer = evaluate_policies(
        shock=0.0,
        p0=p0,
        value=config.VALUE,
        reward=config.REWARD,
        kappa=config.KAPPA,
        action_capacity=config.ACTION_CAPACITY,
        fixed_effort=config.FIXED_EFFORT,
        deposit=insolvent_deposit,
    )["contract"]
    hypothetical_insolvent_settlement = settle(
        success=True,
        value=config.VALUE,
        promised_reward=config.REWARD,
        deposit=insolvent_deposit,
        effort=0.0,
    )
    capital_limited = evaluate_policies(
        shock=0.0,
        p0=p0,
        value=config.VALUE,
        reward=config.REWARD,
        kappa=config.KAPPA,
        action_capacity=config.ACTION_CAPACITY,
        fixed_effort=config.FIXED_EFFORT,
        working_capital=0.5,
    )["contract"]

    return {
        "ineffective_action": {
            "chosen_effort": ineffective_chosen,
            "forced_effort": 2.0,
            "baseline_probability": p0,
            "forced_effort_probability": ineffective_forced_probability,
            "failure_visible": (
                ineffective_chosen == 0.0
                and math.isclose(ineffective_forced_probability, p0)
            ),
        },
        "strategic_shirking": {
            "promised_effort": promised_effort,
            "performed_effort": 0.0,
            "promised_action_forecast": shirking_forecasts.named_action,
            "committed_policy_forecast": shirking_forecasts.committed_policy,
            "failure_visible": (
                shirking_forecasts.committed_policy
                < shirking_forecasts.named_action
            ),
        },
        "quote_manipulation": {
            "reported_quote_before": quote_before,
            "reported_quote_after": quote_after,
            "physical_probability_before": physical_probability,
            "physical_probability_after": physical_probability,
            "failure_visible": quote_after != quote_before,
        },
        "adverse_exposure": {
            "failure_payment": failure_exposure,
            "chosen_effort": adverse_effort,
            "expected_payoff_at_zero": expected_operator_payoff(
                config.REWARD,
                p0,
                0.0,
                config.KAPPA,
                failure_exposure=failure_exposure,
            ),
            "failure_visible": adverse_effort == 0.0,
        },
        "capacity_exhaustion": {
            "action_capacity": capacity,
            "chosen_effort": capacity_effort,
            "attained_probability": capacity_probability,
            "reliability_target": reliability_target,
            "failure_visible": capacity_probability < reliability_target,
        },
        "commitment_failure": {
            "no_response_forecast": p0,
            "forecast_with_escrow": success_probability(
                p0, funded_effort, config.KAPPA
            ),
            "effort_with_escrow": funded_effort,
            "effort_after_withdrawal": withdrawn_effort,
            "failure_visible": withdrawn_effort < funded_effort,
        },
        "delay": {
            "current_window_effectiveness": 0.0,
            "chosen_current_effort": delayed_effort,
            "failure_visible": delayed_effort == 0.0,
        },
        "funding_and_participation": {
            "promised_reward": config.REWARD,
            "deposit": insolvent_deposit,
            "insolvent_offer_accepted": insolvent_offer.accepted,
            "hypothetical_success_default": (
                hypothetical_insolvent_settlement.treasury_default
            ),
            "unconstrained_effort": promised_effort,
            "working_capital": 0.5,
            "capital_limited_effort": capital_limited.effort,
            "failure_visible": (
                not insolvent_offer.accepted
                and hypothetical_insolvent_settlement.treasury_default > 0.0
                and capital_limited.effort < promised_effort
            ),
        },
    }
