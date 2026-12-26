# Phase-1 hypotheses and failure thresholds

These hypotheses were fixed before running the phase-1 experiments. Every
number below is a toy assumption, not an engineering estimate.

## Baseline parameters

- Service value: `V = 20` settlement units.
- Reward regimes: aligned `B = 20` (`B = V`) and under-provision `B = 10` (`B < V`).
- Action effectiveness: `kappa = 1`.
- Action capacity: `A_max = 5` effort units.
- Fixed-maintenance effort: `a_fixed = 1`.
- Baseline success probabilities: `p0 = 0.2, 0.5, 0.8`.
- Eight seeds: `101, 211, 307, 401, 503, 601, 701, 809`.
- Draws per seed and baseline: `5,000`.
- Failure-probe common-shock sample: seed `101`, `5,000` draws.

## Hypotheses

1. The analytic operator effort agrees with an independent grid maximization,
   including zero-effort and capacity-boundary cases.
2. With effective action, full escrow, and slack capacity, lower `p0` induces
   weakly greater operator effort in both reward regimes (`B = 20` and `B = 10`).
3. On common uniform shocks, the funded contract improves success frequency
   over no intervention and fixed maintenance by approximately the difference
   in their model probabilities.
4. With `B = V = 20`, private and planner effort agree (`gap = 0`), while
   operator rent absorbs all surplus and leaves the beneficiary with payoff `0`,
   strictly worse than no intervention (`V p0`).
5. With `B = 10 < V = 20`, private effort falls strictly below planner effort
   (`gap < 0`, under-provision), while under the pure-bonus contract the
   beneficiary strictly gains over no intervention when baseline reliability is
   poor (`p0 = 0.2`) and still loses when baseline reliability is high
   (`p0 = 0.5, 0.8`).
6. Adding a baseline-priced entry fee `F = B p0` (`two_part` arm) leaves
   optimal effort invariant and removes baseline-success rent: at `B = V = 20`,
   the beneficiary receives `V p0` deterministically in every state (zero
   variance, weak participation in expectation) while operator rent falls by
   `F` to pure incremental surplus; at `B = 10 < V = 20`, both beneficiary and
   operator strictly gain over no intervention at every baseline
   (`p0 = 0.2, 0.5, 0.8`), at the cost of higher working capital `F + a*` and
   downside failure loss `-(F + a*)`.
7. Full escrow produces no treasury default and all financial transfers (escrow
   payments, refunds, entry fees, upfront transfers, and outside side bets)
   cancel exactly in social surplus across all four actors, while every real
   resource cost has an explicit bearer.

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
