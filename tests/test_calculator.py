import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pytest
from calculator import Inputs, calculate, monthly_mortgage, validate, amortization


def test_pdf_worked_example():
    # PDF note: $265,000, 15 years, 4.32 % -> $2,002.93
    assert monthly_mortgage(265_000, 4.32, 15) == pytest.approx(2002.93, abs=0.01)


def test_figure1_dashboard():
    r = calculate(Inputs(500_000, 3_000, 100_000, 30, 5.0, 250))
    assert r.principal == 400_000
    assert r.down_payment_pct == pytest.approx(20.0)
    assert round(r.monthly_mortgage) == 2147
    assert r.rent_to_value_pct == pytest.approx(0.60)
    assert r.annual_gross_rental == 36_000
    assert round(r.annual_profit) == 7233


def test_zero_interest():
    assert monthly_mortgage(120_000, 0, 10) == pytest.approx(1000)


def test_full_cash_purchase():
    r = calculate(Inputs(300_000, 2_000, 300_000, 30, 5, 100))
    assert r.monthly_mortgage == 0
    assert r.annual_profit == 24_000 - 1_200


def test_validation():
    assert validate(Inputs(100, 1, 200, 30, 5, 0))
    assert not validate(Inputs(500_000, 3_000, 100_000, 30, 5, 250))


def test_amortization_pays_off():
    rows = amortization(400_000, 5, 30)
    assert rows[-1]["balance"] == pytest.approx(0, abs=0.01)
    assert sum(x["principal"] for x in rows) == pytest.approx(400_000, abs=0.05)
