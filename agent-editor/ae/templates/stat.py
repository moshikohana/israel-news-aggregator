import re
from . import esc

def render(sc, ctx):
    i = sc["id"]; W, H = ctx["W"], ctx["H"]
    m = re.search(r"\d[\d,\.]*", sc["text"]); raw = m.group(0).strip(",.") if m else "0"
    plain = raw.replace(",", "")
    val = float(plain) if re.fullmatch(r"\d+(\.\d+)?", plain) else 0
    label = (sc["text"][:m.start()] + " " + sc["text"][m.end():]).strip() if m else sc["text"]
    fs = min(int((W - 180) / (max(2, len(raw) + 1) * 0.6)), 380)
    t = sc["t0"] + 0.12; dec = 1 if "." in plain else 0
    html = (f'<div class="inner"><div class="num" id="s{i}n" style="font-size:{fs}px">0</div>'
            f'<div class="lab" id="s{i}l" style="font-size:{max(48, int(fs * 0.26))}px">{esc(label)}</div></div>')
    js = f'P("#s{i}n",{t:.2f},0.7,0.3);C("#s{i}n",{t:.2f},{val},0.9,{dec});P("#s{i}l",{t + 0.5:.2f},0.8,0.3);F({t + 0.95:.2f},0.2);'
    ctx["sfx"].append((t, "pop", 0.6)); ctx["sfx"].append((t + 0.95, "ding", 0.8))
    return html, js
