import re
from . import esc, word_times

def render(sc, ctx):
    i = sc["id"]; W, H = ctx["W"], ctx["H"]
    items = [p.strip(" .") for p in re.split(r"[,;]|\band\b|\bthen\b|\band then\b", sc["text"]) if p.strip(" .")][:4] or [sc["text"]]
    wt = word_times(sc); html = []; js = []
    t0, t1 = sc["t0"] + 0.15, max(sc["t0"] + 0.6, sc["t1"] - 0.4)
    for k, it in enumerate(items):
        t = t0 + (t1 - t0) * k / len(items)
        first = it.split()[0]
        for w, tw in wt:
            if re.sub(r"\W", "", w).lower() == re.sub(r"\W", "", first).lower(): t = max(t0, tw - 0.08); break
        html.append(f'<div class="li" id="s{i}l{k}"><span class="ck">✓</span><span class="lt">{esc(it)}</span></div>')
        js.append(f'P("#s{i}l{k}",{t:.3f},0.8,0.3);'); ctx["sfx"].append((t, "pop", 0.6))
    return f'<div class="inner" style="align-items:stretch;gap:30px">{"".join(html)}</div>', "".join(js)
