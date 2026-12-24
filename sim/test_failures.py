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


if __name__ == "__main__":
    unittest.main()
