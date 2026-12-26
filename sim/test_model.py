import unittest

from sim.accounts import reconciles, settle
from sim.model import (
    baseline_entry_fee,
    expected_operator_payoff,
    grid_optimal_effort,
    optimal_effort,
    success_probability,
)
from sim.policies import evaluate_policies


class ChoiceTests(unittest.TestCase):
    def test_closed_form_matches_grid(self) -> None:
        cases = (
            (1.0, 0.2, 1.0, 5.0),
            (20.0, 0.5, 1.0, 5.0),
            (20.0, 0.2, 1.0, 0.5),
        )
        for reward, p0, kappa, capacity in cases:
            with self.subTest(reward=reward, p0=p0, capacity=capacity):
                analytic = optimal_effort(reward, p0, kappa, capacity)
                numerical = grid_optimal_effort(
                    reward, p0, kappa, capacity, steps=20_000
                )
                self.assertAlmostEqual(analytic, numerical, delta=0.0003)

    def test_boundary_cases(self) -> None:
        self.assertEqual(optimal_effort(1.0, 0.2, 1.0, 5.0), 0.0)
        self.assertEqual(optimal_effort(20.0, 0.2, 1.0, 0.5), 0.5)
        self.assertEqual(optimal_effort(20.0, 0.2, 0.0, 5.0), 0.0)

    def test_interior_probability_identity(self) -> None:
        effort = optimal_effort(20.0, 0.5, 1.0, 5.0)
        self.assertAlmostEqual(
            success_probability(0.5, effort, 1.0),
            1.0 - 1.0 / 20.0,
        )

    def test_expected_payoff_identity(self) -> None:
        effort = 2.0
        probability = success_probability(0.2, effort, 1.0)
        self.assertAlmostEqual(
            expected_operator_payoff(
                20.0,
                0.2,
                effort,
                1.0,
                financing_cost=0.25,
                expected_liability_cost=0.5,
            ),
            20.0 * probability - effort - 0.25 - 0.5,
        )

    def test_worse_baseline_raises_effort(self) -> None:
        efforts = [
            optimal_effort(20.0, p0, 1.0, 5.0)
            for p0 in (0.2, 0.5, 0.8)
        ]
        self.assertGreaterEqual(efforts[0], efforts[1])
        self.assertGreaterEqual(efforts[1], efforts[2])

    def test_entry_fee_leaves_optimal_effort_invariant_and_shifts_payoff(self) -> None:
        reward, p0, kappa, capacity = 20.0, 0.5, 1.0, 5.0
        fee = baseline_entry_fee(reward, p0)
        self.assertAlmostEqual(fee, 10.0)
        analytic = optimal_effort(reward, p0, kappa, capacity)
        numerical = grid_optimal_effort(
            reward, p0, kappa, capacity, entry_fee=fee, steps=20_000
        )
        self.assertAlmostEqual(analytic, numerical, delta=0.0003)
        self.assertAlmostEqual(
            expected_operator_payoff(reward, p0, analytic, kappa, entry_fee=fee),
            expected_operator_payoff(reward, p0, analytic, kappa) - fee,
        )

    def test_two_part_policy_working_capital_and_acceptance(self) -> None:
        low_wc = evaluate_policies(
            shock=0.5,
            p0=0.2,
            value=20.0,
            reward=20.0,
            kappa=1.0,
            action_capacity=5.0,
            fixed_effort=1.0,
            working_capital=3.5,
        )["two_part"]
        self.assertFalse(low_wc.accepted)
        self.assertEqual(low_wc.effort, 0.0)
        self.assertEqual(low_wc.accounts.operator_entry_fee, 0.0)

        mid_wc = evaluate_policies(
            shock=0.5,
            p0=0.2,
            value=20.0,
            reward=20.0,
            kappa=1.0,
            action_capacity=5.0,
            fixed_effort=1.0,
            working_capital=5.0,
        )["two_part"]
        self.assertTrue(mid_wc.accepted)
        self.assertAlmostEqual(mid_wc.effort, 1.0)
        self.assertAlmostEqual(mid_wc.accounts.operator_entry_fee, 4.0)
        self.assertAlmostEqual(mid_wc.accounts.working_capital_requirement, 5.0)
        self.assertTrue(reconciles(mid_wc.accounts))

        excessive_fee = evaluate_policies(
            shock=0.5,
            p0=0.2,
            value=20.0,
            reward=20.0,
            kappa=1.0,
            action_capacity=5.0,
            fixed_effort=1.0,
            two_part_entry_fee=19.0,
        )["two_part"]
        self.assertFalse(excessive_fee.accepted)
        self.assertEqual(excessive_fee.effort, 0.0)


class AccountingTests(unittest.TestCase):
    def test_accounts_reconcile_in_both_states(self) -> None:
        for success in (False, True):
            with self.subTest(success=success):
                accounts = settle(
                    success=success,
                    value=20.0,
                    promised_reward=20.0,
                    deposit=20.0,
                    effort=2.0,
                )
                self.assertTrue(reconciles(accounts))
                self.assertEqual(accounts.treasury_default, 0.0)
                self.assertEqual(
                    accounts.treasury_payment + accounts.treasury_refund,
                    20.0,
                )
                self.assertEqual(
                    accounts.beneficiary_payoff,
                    accounts.beneficiary_residual_value
                    - accounts.beneficiary_funding,
                )

    def test_underfunded_success_reports_default(self) -> None:
        accounts = settle(
            success=True,
            value=20.0,
            promised_reward=20.0,
            deposit=15.0,
            effort=0.0,
        )
        self.assertEqual(accounts.treasury_default, 5.0)
        self.assertTrue(reconciles(accounts))

    def test_transfers_cancel_and_other_real_costs_reconcile(self) -> None:
        for success in (False, True):
            with self.subTest(success=success):
                base = settle(
                    success=success,
                    value=20.0,
                    promised_reward=20.0,
                    deposit=20.0,
                    effort=2.0,
                )
                with_transfers = settle(
                    success=success,
                    value=20.0,
                    promised_reward=20.0,
                    deposit=20.0,
                    effort=2.0,
                    entry_fee=4.0,
                    upfront_payment=3.0,
                    failure_side_payment=25.0,
                )
                with_real_costs = settle(
                    success=success,
                    value=20.0,
                    promised_reward=20.0,
                    deposit=20.0,
                    effort=2.0,
                    financing_cost=0.5,
                    liability_cost=0.25,
                    other_real_cost=1.25,
                )
                self.assertTrue(reconciles(with_transfers))
                self.assertTrue(reconciles(with_real_costs))
                self.assertAlmostEqual(
                    with_transfers.working_capital_requirement, 6.0
                )
                self.assertAlmostEqual(
                    with_transfers.social_surplus, base.social_surplus
                )
                self.assertAlmostEqual(
                    with_real_costs.social_surplus,
                    base.social_surplus - 2.0,
                )

    def test_aligned_two_part_insures_beneficiary_at_baseline_value(self) -> None:
        for p0 in (0.2, 0.5, 0.8):
            fee = baseline_entry_fee(20.0, p0)
            for success in (False, True):
                with self.subTest(p0=p0, success=success):
                    accounts = settle(
                        success=success,
                        value=20.0,
                        promised_reward=20.0,
                        deposit=20.0,
                        effort=2.0,
                        entry_fee=fee,
                    )
                    self.assertTrue(reconciles(accounts))
                    self.assertAlmostEqual(
                        accounts.beneficiary_payoff, 20.0 * p0
                    )
                    if not success:
                        self.assertAlmostEqual(
                            accounts.operator_payoff, -(fee + 2.0)
                        )


if __name__ == "__main__":
    unittest.main()
