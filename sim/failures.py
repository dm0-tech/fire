"""Cheapest explicit countermodels required by the phase-1 prompt."""

from __future__ import annotations

import math
import random
import statistics

from sim import config
from sim.accounts import Accounts, reconciles, settle
from sim.model import (
    baseline_entry_fee,
    expected_operator_payoff,
    optimal_effort,
    success_probability,
)
from sim.oracle import forecasts
from sim.policies import evaluate_policies


def _require_reconciled(accounts: list[Accounts], label: str) -> bool:
    for account in accounts:
        if not reconciles(account):
            raise AssertionError(f"accounts failed reconciliation in {label}")
    return True


def _mean(values: list[float]) -> float:
    return statistics.fmean(values)


def run_failure_probes(
    *,
    seed: int = config.FAILURE_PROBE_SEED,
    draws: int = config.FAILURE_PROBE_DRAWS,
) -> dict[str, object]:
    p0 = 0.2
    promised_effort = optimal_effort(
        config.REWARD, p0, config.KAPPA, config.ACTION_CAPACITY
    )
    reliability_target = 1.0 - 1.0 / (config.REWARD * config.KAPPA)

    rng = random.Random(seed)
    shocks = [rng.random() for _ in range(draws)]
    window2_shocks = [rng.random() for _ in range(draws)]

    # 1. Ineffective action (kappa = 0)
    ineffective_chosen = optimal_effort(
        config.REWARD, p0, 0.0, config.ACTION_CAPACITY
    )
    forced_effort = 2.0
    ineffective_forced_probability = success_probability(p0, forced_effort, 0.0)
    ineffective_zero_accounts: list[Accounts] = []
    ineffective_forced_accounts: list[Accounts] = []
    for u in shocks:
        s_zero = u < success_probability(p0, 0.0, 0.0)
        s_forced = u < ineffective_forced_probability
        ineffective_zero_accounts.append(
            settle(
                success=s_zero,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=0.0,
            )
        )
        ineffective_forced_accounts.append(
            settle(
                success=s_forced,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=forced_effort,
            )
        )
    ineffective_reconciled = _require_reconciled(
        ineffective_zero_accounts + ineffective_forced_accounts,
        "ineffective_action",
    )

    # 2. Strategic shirking on common noisy shocks
    shirking_forecasts = forecasts(
        p0=p0,
        named_effort=promised_effort,
        performed_effort=0.0,
        kappa=config.KAPPA,
    )
    p_promised = shirking_forecasts.named_action
    p_shirk = shirking_forecasts.committed_policy

    upfront_perform_accounts: list[Accounts] = []
    upfront_shirk_accounts: list[Accounts] = []
    outcome_perform_accounts: list[Accounts] = []
    outcome_shirk_accounts: list[Accounts] = []
    two_part_entry_fee = baseline_entry_fee(config.REWARD, p0)
    two_part_perform_accounts: list[Accounts] = []
    two_part_shirk_accounts: list[Accounts] = []
    for u in shocks:
        s_perform = u < p_promised
        s_shirk = u < p_shirk
        upfront_perform_accounts.append(
            settle(
                success=s_perform,
                value=config.VALUE,
                promised_reward=0.0,
                deposit=0.0,
                effort=promised_effort,
                upfront_payment=promised_effort,
            )
        )
        upfront_shirk_accounts.append(
            settle(
                success=s_shirk,
                value=config.VALUE,
                promised_reward=0.0,
                deposit=0.0,
                effort=0.0,
                upfront_payment=promised_effort,
            )
        )
        outcome_perform_accounts.append(
            settle(
                success=s_perform,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=promised_effort,
            )
        )
        outcome_shirk_accounts.append(
            settle(
                success=s_shirk,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=0.0,
            )
        )
        two_part_perform_accounts.append(
            settle(
                success=s_perform,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=promised_effort,
                entry_fee=two_part_entry_fee,
            )
        )
        two_part_shirk_accounts.append(
            settle(
                success=s_shirk,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=0.0,
                entry_fee=two_part_entry_fee,
            )
        )
    shirking_reconciled = _require_reconciled(
        upfront_perform_accounts
        + upfront_shirk_accounts
        + outcome_perform_accounts
        + outcome_shirk_accounts
        + two_part_perform_accounts
        + two_part_shirk_accounts,
        "strategic_shirking",
    )
    upfront_perform_profit = _mean(
        [a.operator_payoff for a in upfront_perform_accounts]
    )
    upfront_shirk_profit = _mean(
        [a.operator_payoff for a in upfront_shirk_accounts]
    )
    outcome_perform_profit = _mean(
        [a.operator_payoff for a in outcome_perform_accounts]
    )
    outcome_shirk_profit = _mean(
        [a.operator_payoff for a in outcome_shirk_accounts]
    )
    two_part_perform_profit = _mean(
        [a.operator_payoff for a in two_part_perform_accounts]
    )
    two_part_shirk_profit = _mean(
        [a.operator_payoff for a in two_part_shirk_accounts]
    )
    shirk_realized_success = _mean(
        [float(u < p_shirk) for u in shocks]
    )
    perform_realized_success = _mean(
        [float(u < p_promised) for u in shocks]
    )

    # 3. Quote manipulation: reporter optimizing optimism score vs proper Brier score
    physical_probability = success_probability(p0, 0.0, config.KAPPA)
    physical_outcomes = [float(u < physical_probability) for u in shocks]
    quote_grid = [i / 100.0 for i in range(101)]
    optimism_quote = max(quote_grid, key=lambda q: q)
    brier_quote = max(
        quote_grid,
        key=lambda q: _mean([-((s - q) ** 2) for s in physical_outcomes]),
    )
    quote_oracle = forecasts(
        p0=p0,
        named_effort=0.0,
        performed_effort=0.0,
        kappa=config.KAPPA,
    )

    # 4. Adverse exposure: outside failure bet reconciled with counterparty
    failure_exposure = 25.0
    adverse_effort = optimal_effort(
        config.REWARD,
        p0,
        config.KAPPA,
        config.ACTION_CAPACITY,
        failure_exposure=failure_exposure,
    )
    adverse_accounts: list[Accounts] = []
    for u in shocks:
        s_adverse = u < success_probability(p0, adverse_effort, config.KAPPA)
        adverse_accounts.append(
            settle(
                success=s_adverse,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=adverse_effort,
                failure_side_payment=failure_exposure,
            )
        )
    adverse_reconciled = _require_reconciled(
        adverse_accounts, "adverse_exposure"
    )

    # 5. Capacity exhaustion
    capacity = 0.5
    capacity_effort = optimal_effort(
        config.REWARD, p0, config.KAPPA, capacity
    )
    capacity_probability = success_probability(
        p0, capacity_effort, config.KAPPA
    )
    capacity_accounts: list[Accounts] = []
    for u in shocks:
        s_cap = u < capacity_probability
        capacity_accounts.append(
            settle(
                success=s_cap,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=capacity_effort,
            )
        )
    capacity_reconciled = _require_reconciled(
        capacity_accounts, "capacity_exhaustion"
    )

    # 6. Commitment failure: escrow withdrawn after seeing 0.95 forecast
    funded_effort = promised_effort
    withdrawn_effort = optimal_effort(
        0.0, p0, config.KAPPA, config.ACTION_CAPACITY
    )
    withdrawn_accounts: list[Accounts] = []
    for u in shocks:
        s_withdrawn = u < success_probability(p0, withdrawn_effort, config.KAPPA)
        withdrawn_accounts.append(
            settle(
                success=s_withdrawn,
                value=config.VALUE,
                promised_reward=0.0,
                deposit=0.0,
                effort=withdrawn_effort,
            )
        )
    commitment_reconciled = _require_reconciled(
        withdrawn_accounts, "commitment_failure"
    )

    # 7. Delay: minimal two-window model (window-1 effort affects only window 2)
    # Myopic window-1-only reward (B1 = 20, B2 = 0) gives zero incentive to pay a1.
    myopic_w1_effort = optimal_effort(
        0.0, p0, config.KAPPA, config.ACTION_CAPACITY
    )
    # Lag-spanning window-2 reward (B1 = 0, B2 = 20) induces optimal a1 for window 2.
    lag_spanning_w1_effort = optimal_effort(
        config.REWARD, p0, config.KAPPA, config.ACTION_CAPACITY
    )
    myopic_w1_accounts: list[Accounts] = []
    myopic_w2_accounts: list[Accounts] = []
    spanning_w1_accounts: list[Accounts] = []
    spanning_w2_accounts: list[Accounts] = []
    p_w1_fixed = success_probability(p0, 0.0, config.KAPPA)
    p_w2_myopic = success_probability(p0, myopic_w1_effort, config.KAPPA)
    p_w2_spanning = success_probability(
        p0, lag_spanning_w1_effort, config.KAPPA
    )
    for u1, u2 in zip(shocks, window2_shocks):
        s1 = u1 < p_w1_fixed
        s2_myopic = u2 < p_w2_myopic
        s2_spanning = u2 < p_w2_spanning
        myopic_w1_accounts.append(
            settle(
                success=s1,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=myopic_w1_effort,
            )
        )
        myopic_w2_accounts.append(
            settle(
                success=s2_myopic,
                value=config.VALUE,
                promised_reward=0.0,
                deposit=0.0,
                effort=0.0,
            )
        )
        spanning_w1_accounts.append(
            settle(
                success=s1,
                value=config.VALUE,
                promised_reward=0.0,
                deposit=0.0,
                effort=lag_spanning_w1_effort,
            )
        )
        spanning_w2_accounts.append(
            settle(
                success=s2_spanning,
                value=config.VALUE,
                promised_reward=config.REWARD,
                deposit=config.REWARD,
                effort=0.0,
            )
        )
    delay_reconciled = _require_reconciled(
        myopic_w1_accounts
        + myopic_w2_accounts
        + spanning_w1_accounts
        + spanning_w2_accounts,
        "delay",
    )

    # 8. Funding and participation stress
    insolvent_deposit = config.REWARD - 5.0
    insolvent_policies = evaluate_policies(
        shock=0.0,
        p0=p0,
        value=config.VALUE,
        reward=config.REWARD,
        kappa=config.KAPPA,
        action_capacity=config.ACTION_CAPACITY,
        fixed_effort=config.FIXED_EFFORT,
        deposit=insolvent_deposit,
    )
    insolvent_offer = insolvent_policies["contract"]
    insolvent_two_part_offer = insolvent_policies["two_part"]
    hypothetical_insolvent_settlement = settle(
        success=True,
        value=config.VALUE,
        promised_reward=config.REWARD,
        deposit=insolvent_deposit,
        effort=0.0,
    )
    capital_limited_accounts: list[Accounts] = []
    capital_limited_effort = 0.0
    two_part_rejected_accounts: list[Accounts] = []
    two_part_rejected_accepted = True
    two_part_rationed_wc = 5.0
    two_part_rationed_accounts: list[Accounts] = []
    two_part_rationed_effort = 0.0
    two_part_rationed_accepted = False
    for u in shocks:
        low_wc = evaluate_policies(
            shock=u,
            p0=p0,
            value=config.VALUE,
            reward=config.REWARD,
            kappa=config.KAPPA,
            action_capacity=config.ACTION_CAPACITY,
            fixed_effort=config.FIXED_EFFORT,
            working_capital=0.5,
        )
        res = low_wc["contract"]
        capital_limited_effort = res.effort
        capital_limited_accounts.append(res.accounts)
        tp_low = low_wc["two_part"]
        two_part_rejected_accepted = tp_low.accepted
        two_part_rejected_accounts.append(tp_low.accounts)

        mid_wc = evaluate_policies(
            shock=u,
            p0=p0,
            value=config.VALUE,
            reward=config.REWARD,
            kappa=config.KAPPA,
            action_capacity=config.ACTION_CAPACITY,
            fixed_effort=config.FIXED_EFFORT,
            working_capital=two_part_rationed_wc,
        )["two_part"]
        two_part_rationed_accepted = mid_wc.accepted
        two_part_rationed_effort = mid_wc.effort
        two_part_rationed_accounts.append(mid_wc.accounts)

    funding_reconciled = _require_reconciled(
        [
            insolvent_offer.accounts,
            insolvent_two_part_offer.accounts,
            hypothetical_insolvent_settlement,
        ]
        + capital_limited_accounts
        + two_part_rejected_accounts
        + two_part_rationed_accounts,
        "funding_and_participation",
    )

    return {
        "ineffective_action": {
            "chosen_effort": ineffective_chosen,
            "forced_effort": forced_effort,
            "baseline_probability": p0,
            "forced_effort_probability": ineffective_forced_probability,
            "mean_social_surplus_zero_effort": _mean(
                [a.social_surplus for a in ineffective_zero_accounts]
            ),
            "mean_social_surplus_forced_effort": _mean(
                [a.social_surplus for a in ineffective_forced_accounts]
            ),
            "all_accounts_reconciled": ineffective_reconciled,
            "failure_visible": (
                ineffective_chosen == 0.0
                and math.isclose(ineffective_forced_probability, p0)
                and _mean([a.social_surplus for a in ineffective_forced_accounts])
                < _mean([a.social_surplus for a in ineffective_zero_accounts])
            ),
        },
        "strategic_shirking": {
            "promised_effort": promised_effort,
            "performed_effort": 0.0,
            "promised_action_forecast": shirking_forecasts.named_action,
            "committed_policy_forecast": shirking_forecasts.committed_policy,
            "realized_success_when_performing": perform_realized_success,
            "realized_success_when_shirking": shirk_realized_success,
            "upfront_contract_perform_operator_profit": upfront_perform_profit,
            "upfront_contract_shirk_operator_profit": upfront_shirk_profit,
            "outcome_contract_perform_operator_profit": outcome_perform_profit,
            "outcome_contract_shirk_operator_profit": outcome_shirk_profit,
            "two_part_contract_perform_operator_profit": two_part_perform_profit,
            "two_part_contract_shirk_operator_profit": two_part_shirk_profit,
            "upfront_contract_social_surplus_loss": (
                _mean([a.social_surplus for a in upfront_perform_accounts])
                - _mean([a.social_surplus for a in upfront_shirk_accounts])
            ),
            "all_accounts_reconciled": shirking_reconciled,
            "failure_visible": (
                shirking_forecasts.committed_policy
                < shirking_forecasts.named_action
                and upfront_shirk_profit > upfront_perform_profit
                and outcome_shirk_profit < outcome_perform_profit
                and two_part_shirk_profit < two_part_perform_profit
                and shirk_realized_success < perform_realized_success
            ),
        },
        "quote_manipulation": {
            "optimism_incentivized_quote": optimism_quote,
            "proper_brier_quote": brier_quote,
            "no_response_forecast": quote_oracle.no_response,
            "committed_policy_forecast": quote_oracle.committed_policy,
            "realized_physical_success_frequency": _mean(physical_outcomes),
            "failure_visible": (
                optimism_quote > brier_quote
                and math.isclose(quote_oracle.committed_policy, p0)
                and abs(brier_quote - p0) <= 0.03
            ),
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
            "mean_operator_payoff": _mean(
                [a.operator_payoff for a in adverse_accounts]
            ),
            "mean_counterparty_payoff": _mean(
                [a.counterparty_payoff for a in adverse_accounts]
            ),
            "mean_social_surplus": _mean(
                [a.social_surplus for a in adverse_accounts]
            ),
            "all_accounts_reconciled": adverse_reconciled,
            "failure_visible": (
                adverse_effort == 0.0
                and _mean([a.operator_payoff for a in adverse_accounts])
                > outcome_perform_profit
                and _mean([a.counterparty_payoff for a in adverse_accounts]) < 0.0
            ),
        },
        "capacity_exhaustion": {
            "action_capacity": capacity,
            "chosen_effort": capacity_effort,
            "attained_probability": capacity_probability,
            "realized_success_frequency": _mean(
                [float(u < capacity_probability) for u in shocks]
            ),
            "reliability_target": reliability_target,
            "all_accounts_reconciled": capacity_reconciled,
            "failure_visible": capacity_probability < reliability_target,
        },
        "commitment_failure": {
            "no_response_forecast": p0,
            "forecast_with_escrow": success_probability(
                p0, funded_effort, config.KAPPA
            ),
            "effort_with_escrow": funded_effort,
            "effort_after_withdrawal": withdrawn_effort,
            "mean_social_surplus_with_escrow": _mean(
                [a.social_surplus for a in outcome_perform_accounts]
            ),
            "mean_social_surplus_after_withdrawal": _mean(
                [a.social_surplus for a in withdrawn_accounts]
            ),
            "all_accounts_reconciled": commitment_reconciled,
            "failure_visible": (
                withdrawn_effort < funded_effort
                and _mean([a.social_surplus for a in withdrawn_accounts])
                < _mean([a.social_surplus for a in outcome_perform_accounts])
            ),
        },
        "delay": {
            "myopic_window1_reward_effort": myopic_w1_effort,
            "myopic_window1_success_frequency": _mean(
                [float(u1 < p_w1_fixed) for u1 in shocks]
            ),
            "myopic_window2_success_frequency": _mean(
                [float(u2 < p_w2_myopic) for u2 in window2_shocks]
            ),
            "lag_spanning_window1_effort": lag_spanning_w1_effort,
            "lag_spanning_window1_success_frequency": _mean(
                [float(u1 < p_w1_fixed) for u1 in shocks]
            ),
            "lag_spanning_window2_success_frequency": _mean(
                [float(u2 < p_w2_spanning) for u2 in window2_shocks]
            ),
            "all_accounts_reconciled": delay_reconciled,
            "failure_visible": (
                myopic_w1_effort == 0.0
                and lag_spanning_w1_effort > 0.0
                and _mean([float(u2 < p_w2_myopic) for u2 in window2_shocks])
                < _mean([float(u2 < p_w2_spanning) for u2 in window2_shocks])
            ),
        },
        "funding_and_participation": {
            "promised_reward": config.REWARD,
            "deposit": insolvent_deposit,
            "insolvent_offer_accepted": insolvent_offer.accepted,
            "insolvent_two_part_offer_accepted": insolvent_two_part_offer.accepted,
            "hypothetical_success_default": (
                hypothetical_insolvent_settlement.treasury_default
            ),
            "unconstrained_effort": promised_effort,
            "working_capital": 0.5,
            "capital_limited_effort": capital_limited_effort,
            "capital_limited_mean_social_surplus": _mean(
                [a.social_surplus for a in capital_limited_accounts]
            ),
            "two_part_entry_fee": two_part_entry_fee,
            "two_part_unconstrained_working_capital": (
                two_part_entry_fee + promised_effort
            ),
            "two_part_low_capital_accepted": two_part_rejected_accepted,
            "two_part_rationed_working_capital": two_part_rationed_wc,
            "two_part_rationed_accepted": two_part_rationed_accepted,
            "two_part_rationed_effort": two_part_rationed_effort,
            "two_part_rationed_mean_social_surplus": _mean(
                [a.social_surplus for a in two_part_rationed_accounts]
            ),
            "all_accounts_reconciled": funding_reconciled,
            "failure_visible": (
                not insolvent_offer.accepted
                and not insolvent_two_part_offer.accepted
                and hypothetical_insolvent_settlement.treasury_default > 0.0
                and capital_limited_effort < promised_effort
                and not two_part_rejected_accepted
                and two_part_rationed_accepted
                and two_part_rationed_effort < promised_effort
            ),
        },
    }
