"""Rental Real Estate Calculator — premium Streamlit dashboard.

MAXD 5213 Special Topics in Applied Data Science, Lab Exercise.
Financial logic lives in calculator.py; custom animated widgets in components/.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from calculator import Inputs, amortization, calculate, validate
from components import liquid_gauge, split_flap_board

ROOT = Path(__file__).parent
st.set_page_config(page_title="Rental Real Estate Calculator", page_icon="🏙️",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown(f"<style>{(ROOT / 'assets' / 'style.css').read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True)

# ---------------------------------------------------------------- state ----
DEFAULTS = dict(price=500_000, rent=3_000, down=100_000, term=30, rate=5.00, tax=250)  # Figure 1
PRESETS = {
    "Figure 1 (PDF)": DEFAULTS,
    "Starter condo": dict(price=300_000, rent=1_900, down=60_000, term=30, rate=4.25, tax=150),
    "Family home": dict(price=750_000, rent=4_200, down=187_500, term=25, rate=5.50, tax=400),
    "Luxury villa": dict(price=1_800_000, rent=9_500, down=400_000, term=30, rate=6.25, tax=950),
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)
st.session_state.setdefault("currency", "$")


def apply_preset(values: dict) -> None:
    for k, v in values.items():
        st.session_state[k] = v


def clamp_down() -> None:
    """Keep down payment ≤ house price when the price slider moves."""
    if st.session_state.down > st.session_state.price:
        st.session_state.down = st.session_state.price


# -------------------------------------------------------------- sidebar ----
with st.sidebar:
    st.markdown('<div class="brand">Rent<span>Board</span></div>', unsafe_allow_html=True)
    st.caption("Tune the deal — every figure updates live.")
    st.selectbox("Currency", ["$", "RM", "€", "£"], key="currency")
    st.slider("House Price", 200_000, 2_000_000, step=5_000, key="price", on_change=clamp_down,
              help="The value (purchase price) of the real estate.")
    st.slider("Monthly Rent", 1_000, 10_000, step=50, key="rent",
              help="Rent charged to the tenant each month.")
    st.slider("Down Payment", 0, int(st.session_state.price), step=5_000, key="down",
              help="Upfront amount paid; the rest is borrowed from the bank.")
    st.slider("Loan Term in Years", 1, 30, key="term", help="How many years the bank finances the loan.")
    st.slider("Annual Interest (%)", 0.0, 10.0, step=0.05, key="rate", format="%.2f",
              help="Annual interest rate charged by the bank.")
    st.slider("Monthly Taxes", 0, 1_000, step=10, key="tax",
              help="Landlord taxes paid to the local authority each month.")

    st.markdown("**Scenario presets**")
    cols = st.columns(2)
    for i, (name, vals) in enumerate(PRESETS.items()):
        cols[i % 2].button(name, on_click=apply_preset, args=(vals,), use_container_width=True)
    st.button("↺  Reset to defaults", on_click=apply_preset, args=(DEFAULTS,), use_container_width=True)

# ---------------------------------------------------------- calculation ----
s = st.session_state
inp = Inputs(s.price, s.rent, s.down, s.term, s.rate, s.tax)
errors = validate(inp)
if errors:
    for e in errors:
        st.error(e)
    st.stop()
res = calculate(inp)
cur = s.currency


def money(x: float, dec: int = 0) -> str:
    sign = "-" if x < 0 else ""
    return f"{sign}{cur}{abs(x):,.{dec}f}"


coverage = s.rent / (res.monthly_mortgage + s.tax) * 100 if (res.monthly_mortgage + s.tax) else 999.0
positive = res.annual_profit >= 0

# ----------------------------------------------------------------- hero ----
tone = "pos" if positive else "neg"
verdict = "Cash-flow positive" if positive else "Cash-flow negative"
st.markdown(f"""
<div class="hero"><div class="blob"></div>
  <div class="eyebrow">Investment analysis · live</div>
  <h1>Rental Real Estate Calculator</h1>
  <p>Model the purchase, mortgage and rental yield of a property — and watch the numbers settle
  on the board as you move each lever.</p>
  <div class="chips">
    <span class="chip {tone}"><span class="pulse"></span>{verdict} · {money(res.monthly_cash_flow)}/mo</span>
    <span class="chip">Rent-to-value {res.rent_to_value_pct:.2f}%</span>
    <span class="chip">{s.term}-yr loan @ {s.rate:.2f}%</span>
    <span class="chip">{'Meets' if res.rent_to_value_pct >= 1 else 'Below'} the 1% rule</span>
  </div>
</div>""", unsafe_allow_html=True)
st.write("")

tab_overview, tab_breakdown, tab_whatif, tab_formulas = st.tabs(
    ["◉  Overview", "◔  Breakdown", "⇄  What-if", "ƒ  Formulas"])

# ------------------------------------------------------------- overview ----
with tab_overview:
    prev = s.get("_flap_prev", {})
    board = [
        ("House Price", money(res.house_price), "", "gold"),
        ("Down Payment", money(res.down_payment), f"{res.down_payment_pct:.1f}% of price", ""),
        ("Principal (Loan)", money(res.principal), f"{res.principal_pct:.1f}% of price", ""),
        ("Monthly Mortgage", money(res.monthly_mortgage), f"{s.term * 12} payments", "gold"),
        ("Monthly Rent-to-Value", f"{res.rent_to_value_pct:.2f}%", "rent ÷ price", ""),
        ("Annual Gross Rental", money(res.annual_gross_rental), "rent × 12", ""),
        ("Annual Profit", money(res.annual_profit), "after mortgage + tax", tone),
        ("Monthly Cash Flow", money(res.monthly_cash_flow), "profit ÷ 12", tone),
    ]
    items = [dict(label=l, value=v, sub=sub, tone=t, prev=prev.get(l, "")) for l, v, sub, t in board]
    split_flap_board(items)
    s["_flap_prev"] = {l: v for l, v, *_ in board}

    c1, c2 = st.columns([1, 1.6], gap="large")
    with c1:
        st.markdown('<div class="section-title">Rent coverage</div>'
                    '<div class="section-sub">Rent ÷ (mortgage + taxes). Above 100% the tenant pays the whole bill.</div>',
                    unsafe_allow_html=True)
        liquid_gauge(min(coverage, 200) / 200, s.get("_cov_prev"), f"{min(coverage, 999):.0f}%",
                     "coverage", positive=coverage >= 100)
        s["_cov_prev"] = min(coverage, 200) / 200
    with c2:
        st.markdown('<div class="section-title">Where each month\'s rent goes</div>'
                    '<div class="section-sub">Monthly rent split into mortgage, tax and what is left over.</div>',
                    unsafe_allow_html=True)
        surplus = s.rent - res.monthly_mortgage - s.tax
        fig = go.Figure(go.Waterfall(
            orientation="v", measure=["absolute", "relative", "relative", "total"],
            x=["Rent", "Mortgage", "Taxes", "Cash flow"],
            y=[s.rent, -res.monthly_mortgage, -s.tax, surplus],
            text=[money(s.rent), money(-res.monthly_mortgage), money(-s.tax), money(surplus)],
            textposition="outside", connector={"line": {"color": "rgba(255,255,255,.2)"}},
            increasing={"marker": {"color": "#4ade9a"}}, decreasing={"marker": {"color": "#ff7a6b"}},
            totals={"marker": {"color": "#d4af6a" if surplus >= 0 else "#ff7a6b"}}))
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=20, b=10), showlegend=False,
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="#cfd6e6", family="Inter"),
                          yaxis=dict(gridcolor="rgba(255,255,255,.06)", tickprefix=cur),
                          transition=dict(duration=600, easing="cubic-in-out"))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    if res.rent_to_value_pct < 0.5:
        st.warning("Rent-to-value is below 0.5% — rental yield is weak for this price.")
    if not positive:
        st.error(f"This deal loses {money(-res.annual_profit)} a year. Try a larger down payment, "
                 "a lower rate or higher rent.")

# ------------------------------------------------------------ breakdown ----
LAYOUT = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
              font=dict(color="#cfd6e6", family="Inter"), margin=dict(l=10, r=10, t=30, b=10),
              legend=dict(orientation="h", y=-0.15))
with tab_breakdown:
    a, b = st.columns([1, 1.5], gap="large")
    with a:
        st.markdown('<div class="section-title">Annual cash split</div>', unsafe_allow_html=True)
        parts = {"Mortgage": res.monthly_mortgage * 12, "Taxes": s.tax * 12,
                 "Profit": max(res.annual_profit, 0)}
        donut = go.Figure(go.Pie(labels=list(parts), values=list(parts.values()), hole=.68,
                                 marker=dict(colors=["#6b7cff", "#ff7a6b", "#4ade9a"],
                                             line=dict(color="#0a0e18", width=3)),
                                 textinfo="percent", sort=False))
        donut.update_layout(height=330, annotations=[dict(text=f"<b>{money(res.annual_gross_rental)}</b><br>gross / yr",
                                                          showarrow=False, font=dict(size=15, color="#fff"))], **LAYOUT)
        st.plotly_chart(donut, use_container_width=True, config={"displayModeBar": False})
    with b:
        st.markdown('<div class="section-title">Loan amortization</div>', unsafe_allow_html=True)
        sched = pd.DataFrame(amortization(res.principal, s.rate, s.term))
        am = go.Figure()
        am.add_bar(x=sched.year, y=sched.principal, name="Principal repaid", marker_color="#d4af6a")
        am.add_bar(x=sched.year, y=sched.interest, name="Interest", marker_color="#6b7cff")
        am.add_scatter(x=sched.year, y=sched.balance, name="Balance", yaxis="y2",
                       line=dict(color="#4ade9a", width=3, shape="spline"))
        am.update_layout(barmode="stack", height=330, xaxis_title="Year",
                         yaxis=dict(gridcolor="rgba(255,255,255,.06)", tickprefix=cur),
                         yaxis2=dict(overlaying="y", side="right", showgrid=False, tickprefix=cur), **LAYOUT)
        st.plotly_chart(am, use_container_width=True, config={"displayModeBar": False})

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total paid to bank", money(res.total_paid))
    m2.metric("Total interest", money(res.total_interest))
    m3.metric("Interest / principal", f"{(res.total_interest / res.principal * 100) if res.principal else 0:.1f}%")
    m4.metric("Gross yield (annual)", f"{res.annual_gross_rental / s.price * 100:.2f}%")
    with st.expander("Yearly amortization table"):
        show = sched.copy()
        for c in ("interest", "principal", "balance"):
            show[c] = show[c].map(lambda x: money(x))
        st.dataframe(show, hide_index=True, use_container_width=True)

# -------------------------------------------------------------- what-if ----
with tab_whatif:
    st.markdown('<div class="section-title">Profit sensitivity: interest × rent</div>'
                '<div class="section-sub">Annual profit for every combination around your current deal. '
                'Green = profit, red = loss. ◆ marks your current inputs.</div>', unsafe_allow_html=True)
    rates = [round(x * 0.5, 2) for x in range(0, 21)]
    rents = sorted({max(0, round(s.rent * f / 50) * 50) for f in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4]})
    z = [[calculate(Inputs(s.price, r, s.down, s.term, rt, s.tax)).annual_profit for rt in rates] for r in rents]
    lim = max(abs(v) for row in z for v in row) or 1
    hm = go.Figure(go.Heatmap(z=z, x=rates, y=rents, zmin=-lim, zmax=lim, zmid=0,
                              colorscale=[[0, "#9f1239"], [.5, "#141a29"], [1, "#0f9f6e"]],
                              hovertemplate=f"Rate %{{x}}%<br>Rent {cur}%{{y:,}}<br>Profit {cur}%{{z:,.0f}}<extra></extra>",
                              colorbar=dict(tickprefix=cur)))
    hm.add_scatter(x=[s.rate], y=[s.rent], mode="markers", marker=dict(symbol="diamond", size=14, color="#fff",
                   line=dict(color="#d4af6a", width=2)), showlegend=False, hoverinfo="skip")
    hm.update_layout(height=380, xaxis_title="Annual interest (%)", yaxis_title="Monthly rent",
                     yaxis_tickprefix=cur, **LAYOUT)
    st.plotly_chart(hm, use_container_width=True, config={"displayModeBar": False})

    be_rent = res.monthly_mortgage + s.tax
    st.info(f"**Break-even rent:** {money(be_rent)}/month — rent must cover mortgage + taxes. "
            f"You are {money(abs(s.rent - be_rent))} {'above' if s.rent >= be_rent else 'below'} it.")

    st.markdown('<div class="section-title">Compare scenarios</div>'
                '<div class="section-sub">Pin the current deal, change the sliders, and see the difference.</div>',
                unsafe_allow_html=True)
    p1, p2 = st.columns([1, 4])
    if p1.button("📌 Pin current deal", use_container_width=True):
        s["_pinned"] = {"inputs": dict(price=s.price, rent=s.rent, down=s.down, term=s.term, rate=s.rate, tax=s.tax),
                        "res": res.as_dict()}
        st.toast("Scenario pinned")
    if "_pinned" in s:
        pin = s["_pinned"]["res"]
        p2.button("Restore pinned inputs", on_click=apply_preset, args=(s["_pinned"]["inputs"],))
        keys = [("monthly_mortgage", "Monthly mortgage"), ("annual_gross_rental", "Annual gross rental"),
                ("annual_profit", "Annual profit"), ("monthly_cash_flow", "Monthly cash flow"),
                ("total_interest", "Total interest")]
        cols = st.columns(len(keys))
        for col, (k, lbl) in zip(cols, keys):
            now = res.as_dict()[k]
            delta = now - pin[k]
            inverse = k in ("monthly_mortgage", "total_interest")
            col.metric(lbl, money(now), f"{'+' if delta >= 0 else '-'}{cur}{abs(delta):,.0f} vs pinned",
                       delta_color="inverse" if inverse else "normal")
    else:
        p2.caption("No scenario pinned yet.")

# ------------------------------------------------------------- formulas ----
with tab_formulas:
    r = s.rate / 100 / 12
    n = s.term * 12
    pw = (1 + r) ** (-n) if r else 1.0
    st.markdown('<div class="section-title">How every number is calculated</div>'
                '<div class="section-sub">Formulas from the lab specification, evaluated with your inputs.</div>',
                unsafe_allow_html=True)
    st.markdown(f"""<div class="formula">
<b>Principal</b> = House Price − Down Payment = {money(s.price)} − {money(s.down)} = <b>{money(res.principal)}</b><br>
<b>Down Payment %</b> = {money(s.down)} ÷ {money(s.price)} × 100 = <b>{res.down_payment_pct:.1f}%</b><br>
<b>Monthly Rent-to-Value</b> = (Monthly Rent ÷ House Price) × 100% = <b>{res.rent_to_value_pct:.2f}%</b><br>
<b>Annual Gross Rental</b> = Monthly Rent × 12 = <b>{money(res.annual_gross_rental)}</b><br>
<b>Annual Profit</b> = Gross − (Mortgage + Taxes) × 12 = {money(res.annual_gross_rental)} − ({money(res.monthly_mortgage, 2)} + {money(s.tax)}) × 12 = <b>{money(res.annual_profit, 2)}</b>
</div>""", unsafe_allow_html=True)
    with st.expander("Monthly mortgage — the 7-step method", expanded=True):
        if r:
            st.markdown(f"""<div class="formula">
1. Monthly rate r = {s.rate:.2f}% ÷ 12 = <b>{r:.6f}</b><br>
2. 1 + r = <b>{1 + r:.6f}</b><br>
3. Number of payments n = {s.term} × 12 = <b>{n}</b><br>
4. (1 + r)<sup>−n</sup> = <b>{pw:.4f}</b><br>
5. 1 − {pw:.4f} = <b>{1 - pw:.4f}</b><br>
6. r ÷ {1 - pw:.4f} = <b>{r / (1 - pw):.8f}</b><br>
7. Monthly Mortgage = {r / (1 - pw):.8f} × {money(res.principal)} = <b>{money(res.monthly_mortgage, 2)}</b>
</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="formula">Interest is 0%, so the loan is repaid in equal parts: '
                        f'{money(res.principal)} ÷ {n} = <b>{money(res.monthly_mortgage, 2)}</b></div>',
                        unsafe_allow_html=True)
    with st.expander("Glossary"):
        st.markdown("""
- **Principal** – the amount borrowed from the bank.
- **Rent-to-value** – monthly rent as a % of the price; the "1% rule" is a common quick screen.
- **Gross rental** – rent before any costs.
- **Cash flow** – what is left each month after mortgage and taxes (maintenance, vacancy and insurance are not in the lab spec).
- **Amortization** – how each payment splits into interest and principal over the loan's life.
""")

st.markdown('<div class="footer">MAXD 5213 · Special Topics in Applied Data Science · Rental Real Estate Calculator</div>',
            unsafe_allow_html=True)
