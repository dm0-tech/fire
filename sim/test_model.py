import unittest

from sim.accounts import reconciles, settle
from sim.model import (
    expected_operator_payoff,
    grid_optimal_effort,
    optimal_effort,
    success_probability,
)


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
                    with_transfers.social_surplus, base.social_surplus
                )
                self.assertAlmostEqual(
                    with_real_costs.social_surplus,
                    base.social_surplus - 2.0,
                )


if __name__ == "__main__":
    unittest.main()
