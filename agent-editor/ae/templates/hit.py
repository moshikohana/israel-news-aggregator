from . import esc, fit, word_times, sticker, extra

def render(sc, ctx):
    i = sc["id"]; W, H = ctx["W"], ctx["H"]
    wt = word_times(sc)
    longest = max((len(w) for w, _ in wt), default=4)
    fs = min(int((W - 180) / (longest * 0.56)), 330, int((H - 640 - extra(sc)) / max(1, len(wt)) / 1.05))
    html = "".join(f'<div class="hl" id="s{i}w{j}" style="font-size:{fs}px">{esc(w)}</div>' for j, (w, t) in enumerate(wt))
    js = "".join(f'P("#s{i}w{j}",{t:.3f},0.5,0.28);' for j, (w, t) in enumerate(wt))
    if wt:
        ctx["sfx"].append((wt[0][1], "boom", 0.8)); js += f'S({wt[0][1]:.3f},16);F({wt[0][1]:.3f},0.25);'
    sh, sj = sticker(sc, ctx, i)
    return f'<div class="inner">{sh}{html}</div>', js + sj
