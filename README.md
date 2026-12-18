# Rental Real Estate Calculator · RentBoard

A premium, interactive Streamlit dashboard for analysing a rental property investment —
built for the **MAXD 5213 Special Topics in Applied Data Science** lab exercise.

## Features
- **All lab outputs**: house price, down payment (+% of price), principal, monthly mortgage,
  monthly rent-to-value, annual gross rental, annual profit (+ monthly cash flow).
- **Split-flap display** – a reusable airport-departure-board component; every figure flips
  mechanically from its previous value to the new one.
- **Liquid gauge** – rent-coverage tank whose level flows between values.
- Waterfall (where the rent goes), annual-split donut, loan amortization chart and table.
- **What-if**: profit heat-map across interest × rent, break-even rent, pin & compare scenarios.
- Scenario presets, reset, currency selector, tooltips, glossary and step-by-step formulas.

## Formulas (from the lab spec)
| Output | Formula |
|---|---|
| Principal | House Price − Down Payment |
| Monthly Rent-to-Value | Monthly Rent ÷ House Price × 100% |
| Annual Gross Rental | Monthly Rent × 12 |
| Monthly Mortgage | P · r / (1 − (1 + r)^−n), r = annual/12, n = years × 12 |
| Annual Profit | Gross − (Mortgage + Taxes) × 12 |

Verified against the PDF's worked example ($265,000 / 15 yrs / 4.32% → $2,002.93) and
Figure 1 ($2,147 mortgage, $7,233 annual profit) in `tests/`.

## Run locally
```bash
# conda (as specified in the lab)
conda create -n rentcalc python=3.12 -y && conda activate rentcalc
pip install -r requirements.txt
streamlit run app.py
```
or with venv: `python -m venv .venv && .venv/Scripts/activate && pip install -r requirements.txt`.

Tests: `pip install pytest && pytest -q`

## Structure
```
app.py                 # Streamlit UI (presentation)
calculator.py          # pure financial logic (no Streamlit)
components/splitflap.py# reusable split-flap board (HTML/CSS/JS)
components/liquid.py   # animated liquid-fill gauge
assets/style.css       # custom theme, liquid background, reveal animations
.streamlit/config.toml # dark theme
tests/                 # pytest checks against the PDF examples
```

## Notes
- Figure 1 in the brief labels the principal "(20.0%)"; that is the down-payment share.
  This app shows the principal's real share of the price (80%).
- Cash flow excludes maintenance, vacancy and insurance, as per the lab specification.
