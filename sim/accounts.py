"""Financial stocks, transfers, and real-resource accounting."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Accounts:
    beneficiary_funding: float
    beneficiary_upfront_transfer: float
    beneficiary_other_real_cost: float
    beneficiary_residual_value: float
    beneficiary_payoff: float
    treasury_cash_before: float
    escrow_liability_before: float
    treasury_payment: float
    treasury_refund: float
    treasury_default: float
    treasury_payoff: float
    operator_receipts: float
    operator_entry_fee: float
    operator_effort_cost: float
    operator_financing_cost: float
    operator_liability_cost: float
    operator_payoff: float
    counterparty_payoff: float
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
    entry_fee: float = 0.0,
    upfront_payment: float = 0.0,
    failure_side_payment: float = 0.0,
    financing_cost: float = 0.0,
    liability_cost: float = 0.0,
    other_real_cost: float = 0.0,
) -> Accounts:
    for amount in (
        value,
        promised_reward,
        deposit,
        effort,
        entry_fee,
        upfront_payment,
        failure_side_payment,
        financing_cost,
        liability_cost,
        other_real_cost,
    ):
        if amount < 0.0:
            raise ValueError("accounting amounts must be nonnegative")

    payment = min(deposit, promised_reward) if success else 0.0
    refund = deposit - payment
    default = promised_reward - payment if success else 0.0
    side_payout = 0.0 if success else failure_side_payment

    operator_receipts = payment + upfront_payment + side_payout
    operator_payoff = (
        operator_receipts
        - entry_fee
        - effort
        - financing_cost
        - liability_cost
    )
    beneficiary_residual_value = value * float(success) + refund
    beneficiary_payoff = (
        beneficiary_residual_value
        + entry_fee
        - deposit
        - upfront_payment
        - other_real_cost
    )
    treasury_payoff = deposit - payment - refund
    counterparty_payoff = -side_payout

    real_use = effort + financing_cost + liability_cost + other_real_cost
    social_value = value * float(success)

    return Accounts(
        beneficiary_funding=deposit,
        beneficiary_upfront_transfer=upfront_payment,
        beneficiary_other_real_cost=other_real_cost,
        beneficiary_residual_value=beneficiary_residual_value,
        beneficiary_payoff=beneficiary_payoff,
        treasury_cash_before=deposit,
        escrow_liability_before=promised_reward,
        treasury_payment=payment,
        treasury_refund=refund,
        treasury_default=default,
        treasury_payoff=treasury_payoff,
        operator_receipts=operator_receipts,
        operator_entry_fee=entry_fee,
        operator_effort_cost=effort,
        operator_financing_cost=financing_cost,
        operator_liability_cost=liability_cost,
        operator_payoff=operator_payoff,
        counterparty_payoff=counterparty_payoff,
        working_capital_requirement=entry_fee + effort,
        real_resource_use=real_use,
        social_value=social_value,
        social_surplus=social_value - real_use,
    )


def reconciles(accounts: Accounts, tolerance: float = 1e-10) -> bool:
    private_total = (
        accounts.beneficiary_payoff
        + accounts.operator_payoff
        + accounts.treasury_payoff
        + accounts.counterparty_payoff
    )
    expected_beneficiary_payoff = (
        accounts.beneficiary_residual_value
        + accounts.operator_entry_fee
        - accounts.beneficiary_funding
        - accounts.beneficiary_upfront_transfer
        - accounts.beneficiary_other_real_cost
    )
    expected_operator_payoff = (
        accounts.operator_receipts
        - accounts.operator_entry_fee
        - accounts.operator_effort_cost
        - accounts.operator_financing_cost
        - accounts.operator_liability_cost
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
        and abs(accounts.beneficiary_payoff - expected_beneficiary_payoff)
        <= tolerance
        and abs(accounts.operator_payoff - expected_operator_payoff)
        <= tolerance
        and abs(
            accounts.working_capital_requirement
            - (accounts.operator_entry_fee + accounts.operator_effort_cost)
        )
        <= tolerance
        and abs(
            accounts.social_surplus
            - (accounts.social_value - accounts.real_resource_use)
        )
        <= tolerance
        and accounts.treasury_cash_before >= -tolerance
        and accounts.treasury_payment
        <= accounts.treasury_cash_before + tolerance
    )
