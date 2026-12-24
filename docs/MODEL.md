# Phase-1 model

This document specifies a toy, one-window funded-protection contract. Its
numbers are assumptions chosen to expose the mechanism, not engineering or
financial estimates.

## Service and physical state

The objective is binary: during toy hour `T1`, deliver at least one toy unit of
electrical energy at connection `F1`, while voltage stays within a toy band of
5 percent around nominal. A meter with toy resolution `0.01` unit supplies the
quantity reading; readings at or above `1.00` pass, with no rounding beyond the
meter output. The end-of-window meter and quality records are final for this
model. Success is `S = 1` only when both requirements pass; failure is `S = 0`.

The public initial state is summarized by `p0`, the success probability under
the baseline policy of no additional protection. The operator can perform real
protective effort `a` subject to `0 <= a <= A_max`. Effort uses `a` units of
real resources and action capacity. It raises success probability according to

```text
p(a) = 1 - (1 - p0) exp(-kappa a).
```

The experiment draws `u` uniformly on `[0,1)` and records success exactly when
`u < p(a)`. Every policy arm receives the same `u`.

The acceptable failure probability in the baseline experiment is `0.05`. At an
interior optimum with `B = 20` and `kappa = 1`, the contract targets success
probability `0.95`. Capacity exhaustion is reported when `p(A_max)` cannot
reach that target.

## Actors, rights, and timing

- The **beneficiary** owns `V` units of value conditional on successful
  service and funds the maximum reward.
- The **operator** owns its working capital and action capacity. It accepts or
  rejects the contract, chooses effort, pays its real cost, and receives the
  success reward.
- The **treasury** holds outside settlement assets in escrow. It has no power
  to create resources and reports any settlement shortfall as default.
- The **oracle** knows this action-response law and named actions. It cannot
  observe the future shock.

The baseline assumes enforceable property and contract rights, observable
effort, no sabotage or hidden offsetting position, risk neutrality, and
credible settlement. The operator's outside option is zero.

There is one bilateral contract and no market-clearing price. Physical action
is rationed first by `A_max` and then by available working capital. Settlement
amounts are denominated in units of an outside asset held by the treasury.

Timing is: publish state and terms; escrow the full reward `B`; accept or
reject; choose and pay for effort; realize the shock and meter service; pay `B`
on success or refund it to the beneficiary on failure.

## Choice

With zero baseline financing and liability costs, the operator solves

```text
max( B p(a) - a ) for 0 <= a <= A_max.
```

Its choice is

```text
a* = min(A_max, max(0, log(B kappa (1 - p0)) / kappa)).
```

For `kappa = 0`, action is ineffective and the optimum is zero. At an interior
optimum, `p(a*) = 1 - 1/(B kappa)`.

The planner replaces `B` with service value `V`. Thus `B = V` aligns marginal
conditions in this baseline. It does not procure effort at minimum rent:
operator rent is `B p(a*) - a*` above the zero outside option and includes the
reward attributable to baseline success.

Acceptance requires maximized expected payoff to meet the outside option.
Working capital restricts feasible paid effort even if physical capacity is
larger.

## Forecast semantics

- **No-response forecast:** `p(0)` under the baseline policy.
- **Action forecast:** `p(a_named)` if a named action is executed.
- **Committed-policy forecast:** `p(a_chosen)` after the actual mechanism
  response, using performed rather than merely promised effort.

A separately reported quote has no physical role. Moving it cannot change any
of these oracle probabilities.

## Accounting

Before settlement, treasury cash and escrow liability both equal the amount
actually deposited. A solvent contract deposits the full promised `B`.
Success causes a payment to the operator; failure returns the deposit to the
beneficiary. Default is the unpaid portion of a promised success payment.

```text
operator expected payoff
  = expected financial receipts
  - action cost
  - financing cost
  - expected liability cost

realized operator payoff
  = success payment - action cost

beneficiary payoff
  = V S - deposited funding + failure refund

treasury payoff
  = deposited funding - success payment - failure refund

social surplus
  = V S - real action cost - other real resource costs.
```

Therefore beneficiary, operator, and treasury realized payoffs sum to social
surplus. The success reward is a transfer and is not subtracted again.
Forecasts and promises never enter a resource constraint as income.

## Policies and welfare

The experiment compares no intervention, fixed effort independent of `p0`, the
operator's contract choice, and the full-information planner. Welfare is total
service value minus real resource costs. Distributional results, operator
rent, participation, treasury solvency, and the private-planner effort gap are
reported separately.
