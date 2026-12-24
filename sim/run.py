"""Write the deterministic phase-1 artifact at the repository edge."""

from __future__ import annotations

import json
from pathlib import Path

from sim.experiment import run_experiment
from sim.failures import run_failure_probes


def build_results() -> dict[str, object]:
    results = run_experiment()
    results["failure_probes"] = run_failure_probes()
    return results


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "results" / "phase1.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(build_results(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(output.relative_to(output.parents[1]))


if __name__ == "__main__":
    main()
