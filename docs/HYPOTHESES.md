# Phase-1 hypotheses and failure thresholds

These hypotheses were fixed before running the phase-1 experiments. Every
number below is a toy assumption, not an engineering estimate.

## Baseline parameters

- Service value and aligned reward: `V = B = 20` settlement units.
- Action effectiveness: `kappa = 1`.
- Action capacity: `A_max = 5` effort units.
- Fixed-maintenance effort: `a_fixed = 1`.
- Baseline success probabilities: `p0 = 0.2, 0.5, 0.8`.
- Eight seeds: `101, 211, 307, 401, 503, 601, 701, 809`.
- Draws per seed and baseline: `5,000`.

## Hypotheses

1. The analytic operator effort agrees with an independent grid maximization,
   including zero-effort and capacity-boundary cases.
2. With effective action, full escrow, and slack capacity, lower `p0` induces
   weakly greater operator effort.
3. On common uniform shocks, the funded contract improves success frequency
   over no intervention and fixed maintenance by approximately the difference
   in their model probabilities.
4. With `B = V`, private and planner effort agree, while operator rent remains
   positive because the gross reward also pays for baseline success.
5. Full escrow produces no treasury default and all financial transfers cancel
   exactly in social surplus.

## Refutation threshold

The scoped mechanism is refuted in its baseline domain if either:

- optimal effective effort fails to rise weakly as `p0` falls while capacity
  remains slack; or
- a common-shock success-frequency difference differs from its exact
  probability difference by more than `0.03`.

This threshold checks the simulation against its own toy probability law. It
does not establish an empirical effect.

## Required visible failures

The run must preserve, rather than tune away, ineffective action, shirking,
quote manipulation, adverse failure exposure, exhausted capacity, commitment
withdrawal, delayed action, incomplete funding, and insufficient working
capital.
