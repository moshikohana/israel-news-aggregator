import re
from . import esc, word_times, sticker

def render(sc, ctx):
    i = sc["id"]; W, H = ctx["W"], ctx["H"]
    text = sc["text"].replace("“", '"').replace("”", '"')
    parts = [p.strip(' "-–—') for p in re.split(r'(?<=[.!?:])\s+|"\s*', text) if p.strip(' "-–—')]
    parts = (parts or [text])[:3]
    wt = word_times(sc); n = len(wt) or 1
    html = []; js = []
    t0, t1 = sc["t0"] + 0.15, max(sc["t0"] + 0.6, sc["t1"] - 0.5)
    for k, p in enumerate(parts):
        side = (k % 2 == 0) != bool(sc["rtl"])
        t = t0 + (t1 - t0) * k / max(1, len(parts))
        # time of the bubble's first word if we can match it
        first = p.split()[0] if p.split() else ""
        for w, tw in wt:
            if re.sub(r"\W", "", w).lower() == re.sub(r"\W", "", first).lower(): t = max(t0, tw - 0.1); break
        fs = 74 if len(p) < 28 else 62
        html.append(f'<div class="bub {"me" if side else "you"}" id="s{i}b{k}" style="font-size:{fs}px">{esc(p)}</div>')
        js.append(f'P("#s{i}b{k}",{t:.3f},0.7,0.3);')
        ctx["sfx"].append((t, "pop", 0.7))
    sh, sj = sticker(sc, ctx, i)
    return f'<div class="inner" style="align-items:stretch;gap:34px">{sh}{"".join(html)}</div>', "".join(js) + sj
