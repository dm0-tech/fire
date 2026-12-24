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

## D6 — Baseline costs

Financing cost, expected liability cost, and other real costs are zero in the
solvable baseline and explicit fields in accounts. Working-capital shortage is
a separate stress case.

## D7 — Fixed maintenance

The comparison policy spends one effort unit in every baseline state. It is a
declared counterfactual, not an optimizing actor.

## D8 — Intervals

The experiment reports the minimum and maximum seed-level means alongside
their mean. These are reproducible simulation intervals, not confidence
intervals for real-world quantities.

## D9 — Delayed action

For the one-window reward, effort whose physical effect begins next window has
zero current marginal benefit and therefore is not purchased.

## D10 — Insolvency

A deposit below the promised success reward is reported as an insolvent offer.
The baseline operator does not accept it as a credible funded contract.
