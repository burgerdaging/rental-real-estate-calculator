"""Animated liquid-fill gauge: the liquid level glides from the previous value
to the new one, with continuously moving waves."""
from __future__ import annotations

import streamlit.components.v1 as components

_T = r"""
<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700&display=swap" rel="stylesheet">
<style>
body{margin:0;background:transparent;font-family:Inter,sans-serif;display:flex;justify-content:center}
.wrap{position:relative;width:210px;height:210px}
svg{width:100%;height:100%}
.level{transition:transform 1.4s cubic-bezier(.22,1,.36,1)}
.w1{animation:wave 3.2s linear infinite}.w2{animation:wave 5s linear infinite reverse;opacity:.55}
@keyframes wave{from{transform:translateX(0)}to{transform:translateX(-200px)}}
.txt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.5)}
.big{font-size:34px;font-weight:700}.small{font-size:11px;letter-spacing:.14em;text-transform:uppercase;opacity:.85}
</style></head><body><div class="wrap">
<svg viewBox="0 0 200 200"><defs><clipPath id="c"><circle cx="100" cy="100" r="92"/></clipPath>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="__C1__"/><stop offset="1" stop-color="__C2__"/></linearGradient></defs>
<circle cx="100" cy="100" r="97" fill="none" stroke="rgba(255,255,255,.12)" stroke-width="3"/>
<circle cx="100" cy="100" r="92" fill="#0f1422"/>
<g clip-path="url(#c)"><g class="level" id="lvl" style="transform:translateY(__FROM__px)">
<path class="w2" fill="url(#g)" d="M0 10 Q25 0 50 10 T100 10 T150 10 T200 10 T250 10 T300 10 T350 10 T400 10 V400 H0Z"/>
<path class="w1" fill="url(#g)" d="M0 14 Q25 4 50 14 T100 14 T150 14 T200 14 T250 14 T300 14 T350 14 T400 14 V400 H0Z"/>
</g></g></svg>
<div class="txt"><div class="big">__VAL__</div><div class="small">__LBL__</div></div></div>
<script>requestAnimationFrame(()=>requestAnimationFrame(()=>{document.getElementById('lvl').style.transform='translateY(__TO__px)';}));</script>
</body></html>
"""


def _y(frac: float) -> float:
    frac = max(0.0, min(1.0, frac))
    return 190 - frac * 185  # 0 -> near bottom, 1 -> brim


def liquid_gauge(frac: float, prev_frac: float | None, value_text: str, label: str,
                 positive: bool = True, height: int = 220) -> None:
    c1, c2 = ("#4ade9a", "#0f766e") if positive else ("#ff8a7a", "#9f1239")
    src = (_T.replace("__C1__", c1).replace("__C2__", c2)
           .replace("__FROM__", f"{_y(prev_frac if prev_frac is not None else 0):.1f}")
           .replace("__TO__", f"{_y(frac):.1f}")
           .replace("__VAL__", value_text).replace("__LBL__", label))
    components.html(src, height=height)
