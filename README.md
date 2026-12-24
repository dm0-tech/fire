# Funded protection

Can a solvent, pre-funded commitment make a self-interested actor choose a
costly action that causally preserves a specified desirable service?

Phase 1 studies one toy electrical-service threshold over one short window. A
beneficiary escrows a success reward in an outside settlement asset. A
risk-neutral operator chooses real protective effort to maximize its own
expected payoff. A treasury settles the reward, and a model oracle reports
separate no-response, named-action, and committed-policy probabilities.

## Mechanism

The toy response law and operator choice are

```text
p(a) = 1 - (1 - p0) exp(-kappa a)
a* = min(A_max, max(0, log(B kappa (1 - p0)) / kappa)).
```

The baseline assumes observable enforceable effort, credible settlement, no
sabotage or hidden failure position, risk neutrality, known effectiveness, and
adequate working capital. Values such as `V = B = 20`, `kappa = 1`, and
`A_max = 5` are toy assumptions, not estimates.

## Saved findings

The predeclared run uses eight seeds and 5,000 common shocks per seed and
baseline state. Its complete intervals and accounts are in
[`results/phase1.json`](results/phase1.json).

- As baseline success fell from `0.8` to `0.5` to `0.2`, chosen contract effort
  rose from `1.386` to `2.303` to `2.773`.
- With `B = V`, contract and planner effort agreed. Their modeled success
  probability was `0.95`; observed mean success frequency was `0.94975`.
- Against no intervention, observed common-shock success gains were `0.149425`,
  `0.449`, and `0.748975` for baselines `0.8`, `0.5`, and `0.2`.
- Against one unit of fixed maintenance, those gains were `0.02265`, `0.133225`,
  and `0.2433`.
- Every observed causal gap was within `0.0011` of its exact model-probability
  gap, inside the predeclared `0.03` threshold.
- Full escrow produced zero treasury default. Accounts reconciled transfers and
  real costs without subtracting the reward twice.
- Expected operator rent remained substantial: `17.614`, `16.697`, and
  `16.227` as baseline success fell. Matching marginal conditions did not make
  procurement rent-free.
- Ineffective action, shirking, quote manipulation, adverse exposure, capacity
  exhaustion, commitment withdrawal, delay, underfunding, and working-capital
  shortage all remained visible in their declared probes.

These findings pass the scoped phase-1 checks under the model assumptions.

## Run

Python 3 and the standard library are sufficient.

```text
python3 -m unittest discover -s sim
python3 -m sim.run
```

The first command runs specification and accounting tests. The second
deterministically regenerates `results/phase1.json`; model code itself performs
no file I/O.

## Documents

- [`docs/MODEL.md`](docs/MODEL.md) owns the model and accounting identities.
- [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md) records predeclared tests and
  refutation thresholds.
- [`docs/DECISIONS.md`](docs/DECISIONS.md) records consequential choices.
- [`docs/OPEN_PROBLEMS.md`](docs/OPEN_PROBLEMS.md) keeps unresolved issues
  graded as headline or serious.
- [`docs/ROADMAP.md`](docs/ROADMAP.md) gates later research phases.

## Non-claims

This toy result does not establish an empirical power-system intervention,
cost-effective procurement, hidden-action solution, strategic forecast market,
credit system, money, or institutional proposal. Promises and forecasts are
never treated as real resources or income.

The complete attempt-1 implementation remains at tag `attempt1` and branch
`attempt1-archive`, commit `8e88597`.
