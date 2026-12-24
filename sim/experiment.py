"""Reproducible analytic and stochastic phase-1 checks."""

from __future__ import annotations

import random
import statistics
from collections.abc import Iterable

from sim import config
from sim.accounts import reconciles
from sim.model import grid_optimal_effort, optimal_effort, success_probability
from sim.policies import PolicyResult, evaluate_policies


def analytic_checks() -> list[dict[str, float | str]]:
    cases = (
        ("zero", 1.0, 0.2, 1.0, 5.0),
        ("interior_aligned", 20.0, 0.5, 1.0, 5.0),
        ("interior_underprovision", 10.0, 0.5, 1.0, 5.0),
        ("capacity", 20.0, 0.2, 1.0, 0.5),
    )
    checks: list[dict[str, float | str]] = []
    for name, reward, p0, kappa, capacity in cases:
        analytic = optimal_effort(reward, p0, kappa, capacity)
        numerical = grid_optimal_effort(reward, p0, kappa, capacity)
        checks.append(
            {
                "case": name,
                "reward": reward,
                "analytic_effort": analytic,
                "grid_effort": numerical,
                "absolute_error": abs(analytic - numerical),
                "success_probability": success_probability(p0, analytic, kappa),
            }
        )
    return checks


def _metrics(result: PolicyResult, planner_effort: float) -> dict[str, float]:
    account = result.accounts
    if not reconciles(account):
        raise AssertionError(f"accounts do not reconcile for {result.name}")
    return {
        "success_frequency": float(result.success),
        "effective_effort": result.effort,
        "real_effort_cost": account.operator_effort_cost,
        "no_response_forecast": result.forecasts.no_response,
        "action_forecast": result.forecasts.named_action,
        "committed_policy_forecast": result.forecasts.committed_policy,
        "operator_profit": account.operator_payoff,
        "operator_expected_profit": result.expected_operator_profit,
        "operator_rent": result.operator_rent,
        "operator_receipts": account.operator_receipts,
        "operator_financing_cost": account.operator_financing_cost,
        "operator_expected_liability_cost": account.operator_liability_cost,
        "working_capital_requirement": account.working_capital_requirement,
        "beneficiary_funding": account.beneficiary_funding,
        "beneficiary_residual_value": account.beneficiary_residual_value,
        "beneficiary_payoff": account.beneficiary_payoff,
        "counterparty_payoff": account.counterparty_payoff,
        "treasury_assets": account.treasury_cash_before,
        "treasury_liabilities": account.escrow_liability_before,
        "treasury_payments": account.treasury_payment,
        "treasury_refunds": account.treasury_refund,
        "treasury_defaults": account.treasury_default,
        "real_resource_use": account.real_resource_use,
        "social_value": account.social_value,
        "social_surplus": account.social_surplus,
        "private_planner_effort_gap": result.effort - planner_effort,
    }


def _mean_metrics(rows: Iterable[dict[str, float]]) -> dict[str, float]:
    rows = list(rows)
    return {
        key: statistics.fmean(row[key] for row in rows)
        for key in rows[0]
    }


def _interval(values: list[float]) -> dict[str, float]:
    return {
        "mean": statistics.fmean(values),
        "min_seed_mean": min(values),
        "max_seed_mean": max(values),
    }


def _run_reward_regime(
    *,
    reward: float,
    baselines: tuple[float, ...],
    seeds: tuple[int, ...],
    draws_per_seed: int,
) -> dict[str, object]:
    summaries: dict[str, dict[str, dict[str, dict[str, float]]]] = {}
    causal_checks: list[dict[str, float | bool | str]] = []
    beneficiary_participation: list[dict[str, float | bool]] = []

    for p0 in baselines:
        seed_means: dict[str, list[dict[str, float]]] = {
            name: [] for name in ("none", "fixed", "contract", "planner")
        }
        for seed in seeds:
            randomizer = random.Random(seed)
            rows: dict[str, list[dict[str, float]]] = {
                name: [] for name in seed_means
            }
            for _ in range(draws_per_seed):
                results = evaluate_policies(
                    shock=randomizer.random(),
                    p0=p0,
                    value=config.VALUE,
                    reward=reward,
                    kappa=config.KAPPA,
                    action_capacity=config.ACTION_CAPACITY,
                    fixed_effort=config.FIXED_EFFORT,
                )
                planner_effort = results["planner"].effort
                for name, result in results.items():
                    rows[name].append(_metrics(result, planner_effort))
            for name in seed_means:
                seed_means[name].append(_mean_metrics(rows[name]))

        baseline_summary: dict[str, dict[str, dict[str, float]]] = {}
        for name, means in seed_means.items():
            baseline_summary[name] = {
                metric: _interval([row[metric] for row in means])
                for metric in means[0]
            }
        summaries[str(p0)] = baseline_summary

        for comparator in ("none", "fixed"):
            observed = (
                baseline_summary["contract"]["success_frequency"]["mean"]
                - baseline_summary[comparator]["success_frequency"]["mean"]
            )
            expected = (
                baseline_summary["contract"]["committed_policy_forecast"]["mean"]
                - baseline_summary[comparator]["committed_policy_forecast"]["mean"]
            )
            causal_checks.append(
                {
                    "reward": reward,
                    "p0": p0,
                    "comparator": comparator,
                    "observed_success_gap": observed,
                    "exact_probability_gap": expected,
                    "absolute_error": abs(observed - expected),
                    "within_predeclared_tolerance": (
                        abs(observed - expected) <= config.SIMULATION_TOLERANCE
                    ),
                }
            )

        contract_payoff = baseline_summary["contract"]["beneficiary_payoff"]["mean"]
        none_payoff = baseline_summary["none"]["beneficiary_payoff"]["mean"]
        net_gain = contract_payoff - none_payoff
        beneficiary_participation.append(
            {
                "reward": reward,
                "p0": p0,
                "beneficiary_payoff_contract": contract_payoff,
                "beneficiary_payoff_none": none_payoff,
                "beneficiary_net_gain_over_none": net_gain,
                "beneficiary_prefers_contract": net_gain > 0.0,
                "operator_rent": baseline_summary["contract"]["operator_rent"]["mean"],
                "private_planner_effort_gap": (
                    baseline_summary["contract"]["private_planner_effort_gap"]["mean"]
                ),
            }
        )

    contract_efforts = [
        summaries[str(p0)]["contract"]["effective_effort"]["mean"]
        for p0 in baselines
    ]
    worsening_induces_more = all(
        earlier >= later
        for earlier, later in zip(contract_efforts, contract_efforts[1:])
    )
    return {
        "reward": reward,
        "summaries": summaries,
        "causal_checks": causal_checks,
        "beneficiary_participation": beneficiary_participation,
        "worsening_baseline_induces_weakly_more_effort": worsening_induces_more,
        "all_causal_gaps_within_tolerance": all(
            bool(check["within_predeclared_tolerance"])
            for check in causal_checks
        ),
        "treasury_defaults_are_zero": all(
            summaries[str(p0)]["contract"]["treasury_defaults"]["mean"] == 0.0
            for p0 in baselines
        ),
    }


def run_experiment(
    *,
    baselines: tuple[float, ...] = config.BASELINES,
    seeds: tuple[int, ...] = config.SEEDS,
    draws_per_seed: int = config.DRAWS_PER_SEED,
) -> dict[str, object]:
    aligned = _run_reward_regime(
        reward=config.REWARD,
        baselines=baselines,
        seeds=seeds,
        draws_per_seed=draws_per_seed,
    )
    underprovision = _run_reward_regime(
        reward=config.UNDERPROVISION_REWARD,
        baselines=baselines,
        seeds=seeds,
        draws_per_seed=draws_per_seed,
    )

    aligned_participation = aligned["beneficiary_participation"]
    under_participation = underprovision["beneficiary_participation"]
    assert isinstance(aligned_participation, list)
    assert isinstance(under_participation, list)

    aligned_matches_planner_fails_beneficiary = all(
        abs(float(row["private_planner_effort_gap"])) <= 1e-12
        and float(row["beneficiary_net_gain_over_none"]) < 0.0
        for row in aligned_participation
    )
    underprovision_tradeoff = (
        all(
            float(row["private_planner_effort_gap"]) < 0.0
            for row in under_participation
        )
        and any(
            bool(row["beneficiary_prefers_contract"])
            for row in under_participation
        )
        and any(
            not bool(row["beneficiary_prefers_contract"])
            for row in under_participation
        )
    )

    return {
        "toy_parameters": {
            "value": config.VALUE,
            "reward": config.REWARD,
            "underprovision_reward": config.UNDERPROVISION_REWARD,
            "kappa": config.KAPPA,
            "action_capacity": config.ACTION_CAPACITY,
            "fixed_effort": config.FIXED_EFFORT,
            "baselines": list(baselines),
            "seeds": list(seeds),
            "draws_per_seed": draws_per_seed,
        },
        "analytic_checks": analytic_checks(),
        "summaries": aligned["summaries"],
        "causal_checks": aligned["causal_checks"],
        "beneficiary_participation": aligned_participation,
        "underprovision_regime": {
            "reward": underprovision["reward"],
            "summaries": underprovision["summaries"],
            "causal_checks": underprovision["causal_checks"],
            "beneficiary_participation": under_participation,
        },
        "hypothesis_checks": {
            "worsening_baseline_induces_weakly_more_effort": (
                bool(aligned["worsening_baseline_induces_weakly_more_effort"])
                and bool(
                    underprovision[
                        "worsening_baseline_induces_weakly_more_effort"
                    ]
                )
            ),
            "all_causal_gaps_within_tolerance": (
                bool(aligned["all_causal_gaps_within_tolerance"])
                and bool(underprovision["all_causal_gaps_within_tolerance"])
            ),
            "treasury_defaults_are_zero": (
                bool(aligned["treasury_defaults_are_zero"])
                and bool(underprovision["treasury_defaults_are_zero"])
            ),
            "aligned_reward_matches_planner_but_fails_beneficiary_participation": (
                aligned_matches_planner_fails_beneficiary
            ),
            "underprovision_reward_shows_effort_gap_and_partial_beneficiary_gain": (
                underprovision_tradeoff
            ),
        },
    }
