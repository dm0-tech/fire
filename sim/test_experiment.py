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
