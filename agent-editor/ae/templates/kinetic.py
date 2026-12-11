from . import esc, fit, word_times, _is_em, sticker, extra

def render(sc, ctx):
    i = sc["id"]; W, H = ctx["W"], ctx["H"]; emph = sc["spec"].get("emphasis")
    lines = sc["spec"].get("lines")
    text = " ".join(lines) if lines else sc["text"]
    wt = word_times({**sc, "text": text, "words": [] if lines else sc["words"]})
    fs = fit(text, W - 180, H - 640 - extra(sc), 150, 60)
    spans = []; js = []
    for j, (w, t) in enumerate(wt):
        cls = "w em" if _is_em(w, emph) else "w"
        spans.append(f'<span class="{cls}" id="s{i}w{j}">{esc(w)}</span>')
        js.append(f'P("#s{i}w{j}",{t:.3f},0.6,0.32);')
        if cls == "w em": ctx["sfx"].append((t, "pop", 0.7)); js.append(f'S({t:.3f},9);')
    sh, sj = sticker(sc, ctx, i)
    html = f'<div class="inner">{sh}<div class="txt" style="font-size:{fs}px">{" ".join(spans)}</div></div>'
    return html, "".join(js) + sj
