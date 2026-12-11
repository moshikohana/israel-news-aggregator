from . import esc, fit, word_times, _is_em, sticker

def render(sc, ctx):
    i = sc["id"]; W, H = ctx["W"], ctx["H"]; emph = sc["spec"].get("emphasis")
    wt = word_times(sc); fs = fit(sc["text"], W - 180, H - 1000, 130, 56)
    spans = []; js = []
    for j, (w, t) in enumerate(wt):
        cls = "w em" if _is_em(w, emph) else "w"
        spans.append(f'<span class="{cls}" id="s{i}w{j}">{esc(w)}</span>'); js.append(f'P("#s{i}w{j}",{t:.3f},0.6,0.3);')
    tq = max(sc["t0"] + 0.4, sc["t1"] - 1.0)
    js.append(f'P("#s{i}q",{tq:.2f},0.3,0.5);W("#s{i}q",{tq+0.5:.2f});S({tq:.2f},12);')
    ctx["sfx"].append((tq, "ding", 0.7))
    html = f'<div class="inner"><div class="txt" style="font-size:{fs}px">{" ".join(spans)}</div><div class="qm" id="s{i}q">?</div></div>'
    return html, "".join(js)
