import unittest

from sim.failures import run_failure_probes


class FailureProbeTests(unittest.TestCase):
    def test_every_required_failure_remains_visible(self) -> None:
        probes = run_failure_probes()
        expected = {
            "ineffective_action",
            "strategic_shirking",
            "quote_manipulation",
            "adverse_exposure",
            "capacity_exhaustion",
            "commitment_failure",
            "delay",
            "funding_and_participation",
        }
        self.assertEqual(set(probes), expected)
        for name, probe in probes.items():
            with self.subTest(name=name):
                self.assertTrue(probe["failure_visible"])
                if "all_accounts_reconciled" in probe:
                    self.assertTrue(probe["all_accounts_reconciled"])

    def test_probe_countermodel_mechanisms(self) -> None:
        probes = run_failure_probes(draws=1_000)
        shirking = probes["strategic_shirking"]
        self.assertGreater(
            shirking["upfront_contract_shirk_operator_profit"],
            shirking["upfront_contract_perform_operator_profit"],
        )
        self.assertLess(
            shirking["outcome_contract_shirk_operator_profit"],
            shirking["outcome_contract_perform_operator_profit"],
        )
        self.assertLess(
            shirking["two_part_contract_shirk_operator_profit"],
            shirking["two_part_contract_perform_operator_profit"],
        )
        self.assertAlmostEqual(
            shirking["two_part_contract_shirk_operator_profit"],
            0.0,
            delta=0.6,
        )

        funding = probes["funding_and_participation"]
        self.assertFalse(funding["insolvent_two_part_offer_accepted"])
        self.assertFalse(funding["two_part_low_capital_accepted"])
        self.assertTrue(funding["two_part_rationed_accepted"])
        self.assertAlmostEqual(funding["two_part_rationed_effort"], 1.0)

        quote = probes["quote_manipulation"]
        self.assertEqual(quote["optimism_incentivized_quote"], 1.0)
        self.assertAlmostEqual(quote["proper_brier_quote"], 0.2, delta=0.03)

        delay = probes["delay"]
        self.assertEqual(delay["myopic_window1_reward_effort"], 0.0)
        self.assertGreater(delay["lag_spanning_window1_effort"], 0.0)
        self.assertEqual(
            delay["myopic_window1_success_frequency"],
            delay["lag_spanning_window1_success_frequency"],
        )
        self.assertGreater(
            delay["lag_spanning_window2_success_frequency"],
            delay["myopic_window2_success_frequency"],
        )


if __name__ == "__main__":
    unittest.main()
