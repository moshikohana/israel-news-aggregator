"""Scene templates. Each `render(scene, ctx) -> (html, js)`; the assembler stitches scenes into one composition."""
import math, re, html as _h
from ..util import is_rtl

def esc(s): return _h.escape(s, quote=False)

def fit(text, maxw, maxh, fmax, fmin, lh=1.12):
    """largest font size where the wrapped text fits the box (rough char-width model)."""
    n = max(1, len(text))
    for fs in range(fmax, fmin - 1, -4):
        cpl = max(1, int(maxw / (fs * 0.5)))
        lines = math.ceil(n / cpl) + (len(text.split()) > 1 and 0)
        if lines * fs * lh <= maxh: return fs
    return fmin

def word_times(sc):
    ws = sc.get("words") or []
    toks = sc["text"].split()
    if ws and len(ws) == len(toks): return [(w["w"], w["t0"]) for w in ws]
    if not toks: return []
    a, b = sc["t0"] + 0.12, max(sc["t0"] + 0.5, sc["t1"] - 0.4)
    wts = [len(re.sub(r"\W", "", w)) + 2 for w in toks]; tot = sum(wts); acc = 0; out = []
    for w, c in zip(toks, wts): out.append((w, round(a + (b - a) * acc / tot, 3))); acc += c
    return out

def _is_em(word, emph):
    n = lambda s: re.sub(r"[^\w֐-׿]", "", s.lower())
    return bool(emph) and n(word) == n(emph)

def extra(sc):
    return 230 if sc["spec"].get("emoji") else 0

def sticker(sc, ctx, i):
    e = sc["spec"].get("emoji")
    if not e: return "", ""
    html = f'<div class="stk" id="s{i}e">{e}</div>'
    js = f'P("#s{i}e",{sc["t0"]+0.12:.2f},0.3,0.45);W("#s{i}e",{sc["t0"]+0.7:.2f});'
    ctx["sfx"].append((sc["t0"] + 0.12, "pop", 0.5))
    return html, js

from . import kinetic, hit, stat, bubble, question, listt
REGISTRY = {"kinetic": kinetic.render, "hit": hit.render, "stat": stat.render, "bubble": bubble.render, "question": question.render, "list": listt.render}
