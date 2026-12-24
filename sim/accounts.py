"""Financial stocks, transfers, and real-resource accounting."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Accounts:
    beneficiary_funding: float
    beneficiary_residual_value: float
    beneficiary_payoff: float
    treasury_cash_before: float
    escrow_liability_before: float
    treasury_payment: float
    treasury_refund: float
    treasury_default: float
    treasury_payoff: float
    operator_receipts: float
    operator_effort_cost: float
    operator_financing_cost: float
    operator_liability_cost: float
    operator_payoff: float
    working_capital_requirement: float
    real_resource_use: float
    social_value: float
    social_surplus: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def settle(
    *,
    success: bool,
    value: float,
    promised_reward: float,
    deposit: float,
    effort: float,
    financing_cost: float = 0.0,
    liability_cost: float = 0.0,
    other_real_cost: float = 0.0,
) -> Accounts:
    for amount in (
        value,
        promised_reward,
        deposit,
        effort,
        financing_cost,
        liability_cost,
        other_real_cost,
    ):
        if amount < 0.0:
            raise ValueError("accounting amounts must be nonnegative")

    payment = min(deposit, promised_reward) if success else 0.0
    refund = deposit - payment
    default = promised_reward - payment if success else 0.0
    operator_payoff = payment - effort - financing_cost - liability_cost
    beneficiary_payoff = value * float(success) - deposit + refund
    beneficiary_residual_value = value * float(success) + refund
    treasury_payoff = deposit - payment - refund
    real_use = effort + financing_cost + liability_cost + other_real_cost
    social_value = value * float(success)

    return Accounts(
        beneficiary_funding=deposit,
        beneficiary_residual_value=beneficiary_residual_value,
        beneficiary_payoff=beneficiary_payoff,
        treasury_cash_before=deposit,
        escrow_liability_before=promised_reward,
        treasury_payment=payment,
        treasury_refund=refund,
        treasury_default=default,
        treasury_payoff=treasury_payoff,
        operator_receipts=payment,
        operator_effort_cost=effort,
        operator_financing_cost=financing_cost,
        operator_liability_cost=liability_cost,
        operator_payoff=operator_payoff,
        working_capital_requirement=effort,
        real_resource_use=real_use,
        social_value=social_value,
        social_surplus=social_value - real_use,
    )


def reconciles(accounts: Accounts, tolerance: float = 1e-10) -> bool:
    private_total = (
        accounts.beneficiary_payoff
        + accounts.operator_payoff
        + accounts.treasury_payoff
    )
    return (
        abs(private_total - accounts.social_surplus) <= tolerance
        and abs(
            accounts.beneficiary_funding
            - accounts.treasury_payment
            - accounts.treasury_refund
            - accounts.treasury_payoff
        )
        <= tolerance
    )
