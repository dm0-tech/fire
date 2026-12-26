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
adequate working capital. Values such as `V = 20`, `B ∈ {20, 10}`, `kappa = 1`,
and `A_max = 5` are toy assumptions, not estimates.

## Saved findings

The predeclared run uses eight seeds and 5,000 common shocks per seed and
baseline state, plus 5,000 common-shock draws (seed `101`) for the failure
probes. Complete intervals and accounts are in
[`results/phase1.json`](results/phase1.json).

- **Aligned reward (`B = V = 20`):** as baseline success fell from `0.8` to
  `0.5` to `0.2`, chosen contract effort rose from `1.386` to `2.303` to
  `2.773`, matching planner effort (`gap = 0`). Modeled success probability was
  `0.95`; observed mean success frequency was `0.94975`.
- **Common-shock gains (`B = 20`):** observed success gains over no
  intervention were `0.149425`, `0.449`, and `0.748975` for baselines `0.8`,
  `0.5`, and `0.2`. Gains over one unit of fixed maintenance were `0.02265`,
  `0.133225`, and `0.2433`.
- **Rent and beneficiary participation (`B = 20`):** expected operator rent was
  `17.614`, `16.697`, and `16.227` as baseline success fell. Because the gross
  reward transfers `V` on success, beneficiary payoff was `0.0` in every state
  — strictly below the `none` baseline (`16.007`, `10.015`, `4.016`). Matching
  marginal conditions did not satisfy voluntary beneficiary participation.
- **Under-provision regime (`B = 10 < V = 20`):** private effort fell below the
  planner by `-0.693` (`log 2`) at every baseline, targeting `p = 0.90` instead
  of `0.95` (at `p0 = 0.8`, contract effort `0.693` was below fixed maintenance
  `1.0`, yielding a `-0.0266` success difference vs. fixed maintenance). In
  exchange, beneficiary mean payoff rose to `9.005`, yielding a strict net gain
  of `+4.990` over `none` when baseline reliability was poor (`p0 = 0.2`), while
  still losing at `p0 = 0.5` (`-1.010`) and `p0 = 0.8` (`-7.002`).
- **Two-part contract with baseline-priced entry fee (`F = B p0`):** charging
  an upfront operator-to-beneficiary entry fee equal to baseline expected
  reward leaves optimal effort and realized success identical to the pure-bonus
  arm while removing baseline-success rent:
  - At `B = V = 20` (`F = 4.0, 10.0, 16.0` for `p0 = 0.2, 0.5, 0.8`), private
    effort still matches the planner (`gap = 0`), beneficiary payoff is
    identically `V p0` (`4.0, 10.0, 16.0`) in both states with zero variance
    (weak participation in expectation), and operator rent falls to pure
    incremental surplus (`12.227, 6.697, 1.614` as `p0` rises).
  - At `B = 10 < V = 20` (`F = 2.0, 5.0, 8.0`), both parties strictly gain over
    `none` at every baseline: beneficiary mean payoff is `11.005, 14.005,
    17.005` (`+7.0, +4.0, +1.0` expected; `+6.990, +3.990, +0.9985` realized)
    while operator rent remains positive (`4.921, 2.391, 0.307`).
  - The trade-off is operator capital and downside exposure: at `B = 20`,
    required working capital rises from `a*` to `F + a*` (`6.773, 12.303,
    17.386`), and failure produces an operator loss of `-(F + a*)`.
- **Calibration and solvency:** every observed causal gap across both reward
  regimes was within `0.0011` of its exact model-probability gap (inside the
  predeclared `0.03` threshold). Full escrow produced zero treasury default,
  and all four-actor accounts (`beneficiary`, `operator`, `treasury`, and
  external `counterparty`) reconciled transfers (including entry fees) and real
  costs without double counting.
- **Visible failure probes (all reconciled):**
  - *Ineffective action (`kappa = 0`):* chosen effort is `0.0`; forced spending
    of `2.0` reduces mean social surplus from `4.0` to `2.0` with no success
    gain.
  - *Strategic shirking:* under an upfront reimbursement contract (`a*` paid
    unconditionally), shirking raises operator mean profit from `0.0` to
    `2.773` while cutting realized success from `0.9536` to `0.20` and costing
    `12.299` in social surplus (even though the promised-action forecast stays
    `0.95`); by contrast, shirking cuts operator mean profit from `16.299` to
    `4.0` under the pure outcome-contingent `B = 20` contract, and from
    `12.299` to `0.0` under the two-part `B = 20, F = 4.0` contract.
  - *Quote manipulation:* a reporter paid for optimism reports `1.0` while a
    proper Brier-scored reporter reports `0.2`, with physical success and all
    oracle forecasts unchanged at `0.2`.
  - *Adverse exposure:* an outside failure payout of `25.0` drives optimal
    effort to `0.0`, lifting operator mean payoff to `24.0` (counterparty
    `-20.0`) while collapsing social surplus to `4.0`.
  - *Capacity exhaustion (`A_max = 0.5`):* effort binds at `0.5`, attaining
    `0.5148` modeled probability (`0.505` realized) against the `0.95` target.
  - *Commitment failure:* withdrawing escrow after seeing the `0.95` committed
    forecast drops effort from `2.773` to `0.0` and mean social surplus from
    `16.299` to `4.0`.
  - *Two-window delay:* when window-1 effort affects only window 2, a myopic
    window-1 reward (`B_1 = 20, B_2 = 0`) induces `0.0` effort (`0.1996`
    window-2 success), whereas a lag-spanning window-2 reward (`B_1 = 0, B_2 =
    20`) induces `2.773` effort and lifts window-2 success to `0.9498` while
    leaving window 1 at `0.20`.
  - *Funding and participation stress:* an underfunded deposit (`15.0 < 20.0`)
    is rejected under both pure-bonus and two-part contracts
    (`hypothetical_success_default = 5.0`). With working capital of `0.5`,
    pure-bonus effort is capped at `0.5` (mean social surplus `9.6`) while the
    two-part contract (`F = 4.0`) is rejected outright; with working capital of
    `5.0` (enough for unconstrained pure-bonus effort `2.773`), two-part effort
    is rationed to `1.0` (mean social surplus `12.888`).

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
