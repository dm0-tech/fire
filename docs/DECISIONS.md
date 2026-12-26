# Phase-1 decision record

All numerical choices are toy assumptions.

## D1 — Standard-library Python

The simulator uses Python 3 without third-party dependencies. Pure model
modules return values and perform no file I/O; `sim/run.py` is the output edge.

## D2 — One Bernoulli service threshold

One unit delivered at connection `F1` during toy hour `T1`, with voltage within
5 percent of nominal, resolves the binary service claim. Quantity has `0.01`
unit resolution and must read at least `1.00`. These thresholds are toy
assumptions. Fractional reporting and additional social objectives are
excluded.

## D3 — Uniform threshold coupling

Each counterfactual receives the same uniform shock `u`; policy `j` succeeds
when `u < p(a_j)`. This makes pathwise differences causal within the stated
model.

## D4 — Failure refund

The beneficiary deposits `B`. The treasury pays it to the operator on success
and refunds it on failure. This closes the escrow in both states.

## D5 — Rent and outside option

The operator is risk neutral with outside option zero. Expected rent is
`B p(a*) - a*` in the baseline. It includes payment for baseline success, which
keeps marginal alignment distinct from cost-effective procurement.

## D6 — Baseline costs and explicit bearers

Financing cost, deadweight liability cost, other real costs (such as
verification), upfront transfers, and outside failure side payments are zero in
the solvable baseline and explicit fields in `sim/accounts.py`. Every real
resource cost has a named bearer (`other_real_cost` is borne by the
beneficiary) and every external side bet has an explicit `counterparty_payoff`,
so private payoffs sum identically to social surplus across both baseline runs
and stress probes. Working-capital shortage is a separate stress case.

## D7 — Fixed maintenance

The comparison policy spends one effort unit in every baseline state. It is a
declared counterfactual, not an optimizing actor.

## D8 — Intervals

The experiment reports the minimum and maximum seed-level means alongside
their mean. These are reproducible simulation intervals, not confidence
intervals for real-world quantities.

## D9 — Delayed action

The delay probe uses a minimal two-window horizon where effort paid in window 1
affects only window 2 (`p_1 = p0`, `p_2 = p(a_1)`). A myopic window-1-only
reward (`B_1 = 20, B_2 = 0`) induces zero effort, whereas a window-2 reward
(`B_1 = 0, B_2 = 20`) spanning the lag induces effort `a*` for window 2 while
leaving window 1 at `p0`.

## D10 — Insolvency

A deposit below the promised success reward is reported as an insolvent offer.
The baseline operator does not accept it as a credible funded contract.

## D11 — Under-provision reward regime (`B < V`)

In addition to the marginally aligned `B = V = 20` baseline, the experiment
evaluates `B = 10 < V = 20` on identical shocks to expose both a nonzero
private-planner effort gap and voluntary beneficiary participation relative to
no intervention.

## D12 — Two-part contract with baseline-priced entry fee

Every common-shock run also evaluates a `two_part` arm alongside the pure-bonus
`contract` arm, charging an upfront operator-to-beneficiary entry fee
`F = B p0` on acceptance while keeping the full success reward `B` escrowed in
the treasury. Because `F` is independent of effort, marginal effort choice is
unchanged, baseline-success rent is eliminated, and operator working-capital
requirements (`F + a`) and failure-state losses (`-(F + a)`) become explicit.
Unconstrained baseline runs supply adequate working capital (`A_max + F`), while
the funding stress probe explicitly tests capital below `F` (rejection) and
between `F` and `F + a*` (effort rationing).
