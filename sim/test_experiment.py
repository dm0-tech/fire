import unittest

from sim.experiment import run_experiment
from sim.oracle import forecasts


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.results = run_experiment(seeds=(101, 211), draws_per_seed=5_000)

    def test_common_shock_gaps_match_probability_gaps(self) -> None:
        for check in self.results["causal_checks"]:
            with self.subTest(
                p0=check["p0"], comparator=check["comparator"]
            ):
                self.assertTrue(check["within_predeclared_tolerance"])

    def test_acceptance_checks(self) -> None:
        checks = self.results["hypothesis_checks"]
        self.assertTrue(checks["worsening_baseline_induces_weakly_more_effort"])
        self.assertTrue(checks["all_causal_gaps_within_tolerance"])
        self.assertTrue(checks["treasury_defaults_are_zero"])
        self.assertTrue(
            checks[
                "aligned_reward_matches_planner_but_fails_beneficiary_participation"
            ]
        )
        self.assertTrue(
            checks[
                "underprovision_reward_shows_effort_gap_and_partial_beneficiary_gain"
            ]
        )

    def test_underprovision_regime_checks(self) -> None:
        regime = self.results["underprovision_regime"]
        for check in regime["causal_checks"]:
            with self.subTest(
                p0=check["p0"], comparator=check["comparator"]
            ):
                self.assertTrue(check["within_predeclared_tolerance"])
        by_p0 = {
            row["p0"]: row for row in regime["beneficiary_participation"]
        }
        self.assertTrue(by_p0[0.2]["beneficiary_prefers_contract"])
        self.assertFalse(by_p0[0.5]["beneficiary_prefers_contract"])
        self.assertFalse(by_p0[0.8]["beneficiary_prefers_contract"])
        for row in regime["beneficiary_participation"]:
            self.assertLess(row["private_planner_effort_gap"], 0.0)

    def test_forecast_labels_separate_promised_and_performed_action(self) -> None:
        values = forecasts(
            p0=0.2,
            named_effort=2.0,
            performed_effort=0.0,
            kappa=1.0,
        )
        self.assertEqual(values.no_response, values.committed_policy)
        self.assertGreater(values.named_action, values.committed_policy)


if __name__ == "__main__":
    unittest.main()
