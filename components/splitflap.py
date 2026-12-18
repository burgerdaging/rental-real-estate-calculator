"""Reusable split-flap (airport departure board) display.

Streamlit re-renders a components.html iframe on every rerun, so the browser
keeps no memory of the previous number. We therefore pass both the previous
and the new display string from Python (session_state); the JS then flips each
character mechanically from old -> new.
"""
from __future__ import annotations

import html
import json

import streamlit.components.v1 as components

_TEMPLATE = r"""
<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet">
<style>
:root{--h:44px;--w:28px;--d:70ms}
*{box-sizing:border-box;margin:0;padding:0}
body{background:transparent;font-family:Inter,system-ui,sans-serif;color:#e8ecf4;overflow:hidden}
.board{display:grid;grid-template-columns:repeat(auto-fit,minmax(255px,1fr));gap:14px;padding:4px 2px 6px}
.card{background:linear-gradient(160deg,rgba(255,255,255,.06),rgba(255,255,255,.015));
  border:1px solid rgba(255,255,255,.08);border-radius:18px;padding:14px 16px 16px;
  box-shadow:0 10px 30px rgba(0,0,0,.25),inset 0 1px 0 rgba(255,255,255,.06);
  transition:transform .25s ease,border-color .25s ease}
.card:hover{transform:translateY(-3px);border-color:rgba(212,175,106,.45)}
.label{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8b95ab;margin-bottom:10px;
  display:flex;justify-content:space-between;align-items:center}
.sub{font-size:11px;letter-spacing:.02em;text-transform:none;color:#d4af6a}
.flaps{display:flex;gap:3px;width:100%}
.cell{position:relative;width:var(--w);height:var(--h);perspective:260px;flex:0 0 auto}
.cell span{position:absolute;left:0;right:0;height:50%;overflow:hidden;background:#141a29}
.cell .up,.cell .leaf{top:0;border-radius:5px 5px 0 0;background:linear-gradient(#1b2236,#151b2b)}
.cell .lo{bottom:0;border-radius:0 0 5px 5px;background:linear-gradient(#121828,#0f1422)}
.cell b{position:absolute;left:0;right:0;height:var(--h);line-height:var(--h);text-align:center;
  font:700 var(--fs,26px)/var(--h) 'JetBrains Mono',monospace;color:var(--c,#f3f5fa)}
.cell .up b,.cell .leaf b{top:0}
.cell .lo b{bottom:0}
.cell .leaf{transform-origin:bottom;backface-visibility:hidden;z-index:2;display:none}
.cell .leaf.go{display:block;animation:fold var(--d) ease-in forwards}
.cell::after{content:"";position:absolute;left:0;right:0;top:50%;height:1px;background:rgba(0,0,0,.65);z-index:3}
@keyframes fold{from{transform:rotateX(0)}to{transform:rotateX(-90deg)}}
.pos{--c:#4ade9a}.neg{--c:#ff7a6b}.gold{--c:#e7c88a}
</style></head><body>
<div class="board" id="board"></div>
<script>
const ITEMS = __ITEMS__;
const CHARS = " 0123456789$RM,.%-+";
const board = document.getElementById('board');
function cell(ch){
  const c=document.createElement('div');c.className='cell';
  c.innerHTML='<span class="up"><b></b></span><span class="lo"><b></b></span><span class="leaf"><b></b></span>';
  set(c,ch);return c;
}
function set(c,ch){c.cur=ch;c.querySelectorAll('.up b,.lo b').forEach(b=>b.textContent=ch);}
function flip(c,ch,d){
  const leaf=c.querySelector('.leaf');leaf.firstChild.textContent=c.cur;
  c.querySelector('.up b').textContent=ch;
  leaf.classList.remove('go');void leaf.offsetWidth;leaf.classList.add('go');
  setTimeout(()=>{c.querySelector('.lo b').textContent=ch;c.cur=ch;},d);
}
function spin(c,from,to,delay){
  let i=Math.max(0,CHARS.indexOf(from)),target=CHARS.indexOf(to);
  if(target<0){setTimeout(()=>set(c,to),delay);return;}
  const steps=[];while(i!==target){i=(i+1)%CHARS.length;steps.push(CHARS[i]);}
  steps.forEach((ch,k)=>setTimeout(()=>flip(c,ch,70),delay+k*75));
}
ITEMS.forEach((it,idx)=>{
  const card=document.createElement('div');card.className='card '+(it.tone||'');
  card.innerHTML='<div class="label"><span>'+it.label+'</span><span class="sub">'+(it.sub||'')+'</span></div><div class="flaps"></div>';
  board.appendChild(card);
  const len=Math.max(it.prev.length,it.value.length);
  const f=it.prev.padStart(len,' '),t=it.value.padStart(len,' ');
  const row=card.querySelector('.flaps');
  for(let i=0;i<len;i++){const c=cell(f[i]);row.appendChild(c);if(f[i]!==t[i])spin(c,f[i],t[i],idx*60+i*35);}
});
// Auto-fit the iframe to the board so responsive (1-4 column) layouts never clip.
function size(){document.querySelectorAll('.flaps').forEach(row=>{
  const n=row.children.length||1;const w=Math.max(12,Math.min(30,(row.clientWidth-(n-1)*3)/n));
  row.style.setProperty('--w',w+'px');row.style.setProperty('--h',(w*1.55)+'px');row.style.setProperty('--fs',(w*0.92)+'px');});}
function fit(){size();try{const f=window.frameElement;if(f){f.style.height=(board.scrollHeight+12)+'px';}}catch(e){}}
fit();window.addEventListener('resize',fit);
</script></body></html>
"""


def split_flap_board(items: list[dict], height: int = 380) -> None:
    """Render a board of split-flap metric cards.

    items: [{"label": str, "value": str, "prev": str, "sub": str, "tone": "pos|neg|gold|"}]
    """
    safe = [
        {
            "label": html.escape(i["label"]),
            "sub": html.escape(i.get("sub", "")),
            "value": i["value"],
            "prev": i.get("prev") or " " * len(i["value"]),
            "tone": i.get("tone", ""),
        }
        for i in items
    ]
    components.html(_TEMPLATE.replace("__ITEMS__", json.dumps(safe)), height=height, scrolling=False)
