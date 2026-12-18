"""Pure financial logic for the Rental Real Estate Calculator.

All formulas follow the MAXD 5213 lab specification (Table 2 + mortgage note).
No Streamlit imports here, so the logic is unit-testable in isolation.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Inputs:
    house_price: float
    monthly_rent: float
    down_payment: float
    loan_term_years: int
    annual_interest_pct: float  # e.g. 5.0 for 5 %
    monthly_taxes: float


@dataclass(frozen=True)
class Results:
    house_price: float
    down_payment: float
    down_payment_pct: float
    principal: float
    principal_pct: float
    monthly_mortgage: float
    rent_to_value_pct: float
    annual_gross_rental: float
    annual_costs: float
    annual_profit: float
    monthly_cash_flow: float
    total_interest: float
    total_paid: float

    def as_dict(self) -> dict:
        return asdict(self)


def validate(inp: Inputs) -> list[str]:
    """Return a list of human-readable validation errors (empty = valid)."""
    errors = []
    if inp.house_price <= 0:
        errors.append("House price must be greater than zero.")
    if inp.down_payment < 0:
        errors.append("Down payment cannot be negative.")
    if inp.down_payment > inp.house_price:
        errors.append("Down payment cannot exceed the house price.")
    if inp.loan_term_years < 1:
        errors.append("Loan term must be at least 1 year.")
    if inp.annual_interest_pct < 0:
        errors.append("Annual interest cannot be negative.")
    if inp.monthly_rent < 0 or inp.monthly_taxes < 0:
        errors.append("Rent and taxes cannot be negative.")
    return errors


def monthly_mortgage(principal: float, annual_interest_pct: float, years: int) -> float:
    """Monthly payment per the PDF's 7-step method.

    r = annual/12 ; n = years*12 ; payment = principal * r / (1 - (1+r)^-n)
    Zero-interest loans fall back to straight-line repayment (principal / n).
    """
    n = years * 12
    if principal <= 0 or n <= 0:
        return 0.0
    r = annual_interest_pct / 100 / 12
    if r == 0:
        return principal / n
    return principal * (r / (1 - (1 + r) ** (-n)))


def calculate(inp: Inputs) -> Results:
    principal = inp.house_price - inp.down_payment
    mortgage = monthly_mortgage(principal, inp.annual_interest_pct, inp.loan_term_years)
    gross = inp.monthly_rent * 12
    costs = (mortgage + inp.monthly_taxes) * 12
    total_paid = mortgage * inp.loan_term_years * 12
    return Results(
        house_price=inp.house_price,
        down_payment=inp.down_payment,
        down_payment_pct=inp.down_payment / inp.house_price * 100,
        principal=principal,
        principal_pct=principal / inp.house_price * 100,
        monthly_mortgage=mortgage,
        rent_to_value_pct=inp.monthly_rent / inp.house_price * 100,
        annual_gross_rental=gross,
        annual_costs=costs,
        annual_profit=gross - costs,
        monthly_cash_flow=(gross - costs) / 12,
        total_interest=total_paid - principal,
        total_paid=total_paid,
    )


def amortization(principal: float, annual_interest_pct: float, years: int) -> list[dict]:
    """Yearly amortization schedule: interest, principal repaid, closing balance."""
    pay = monthly_mortgage(principal, annual_interest_pct, years)
    r = annual_interest_pct / 100 / 12
    bal = principal
    rows = []
    for y in range(1, years + 1):
        yi = yp = 0.0
        for _ in range(12):
            i = bal * r
            p = min(pay - i, bal)
            bal -= p
            yi += i
            yp += p
        rows.append({"year": y, "interest": yi, "principal": yp, "balance": max(bal, 0.0)})
    return rows
