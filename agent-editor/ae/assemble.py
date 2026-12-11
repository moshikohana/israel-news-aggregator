"""Stitch scene fragments + audio into a Hyperframes composition (index.html)."""
import os, json, shutil, subprocess, urllib.request, glob, html as _h
from .util import run, log, save

HEEBO = "https://raw.githubusercontent.com/google/fonts/main/ofl/heebo/Heebo%5Bwght%5D.ttf"
EMOJI = "https://raw.githubusercontent.com/google/fonts/main/ofl/notocoloremoji/NotoColorEmoji-Regular.ttf"

def _download(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 10000: return True
    try:
        urllib.request.urlretrieve(url, dst); return os.path.getsize(dst) > 10000
    except Exception as e:
        log("download failed", url, e); return False

def ensure_assets(proj):
    fonts = os.path.join(proj, "assets", "fonts"); os.makedirs(fonts, exist_ok=True)
    ok = _download(HEEBO, os.path.join(fonts, "Heebo.ttf"))
    if not ok:
        sys = (glob.glob("/usr/share/fonts/**/LiberationSans-Bold.ttf", recursive=True) or [None])[0]
        if sys: shutil.copy(sys, os.path.join(fonts, "Heebo.ttf"))
    dst = os.path.join(fonts, "NotoColorEmoji.ttf")
    cand = glob.glob("/usr/share/fonts/**/NotoColorEmoji*.ttf", recursive=True)
    if cand and not os.path.exists(dst): shutil.copy(cand[0], dst)
    if not os.path.exists(dst): _download(EMOJI, dst)
    g = os.path.join(proj, "assets", "gsap.min.js")
    if not os.path.exists(g):
        tmp = os.path.join(proj, ".gsap"); os.makedirs(tmp, exist_ok=True)
        run(["npm", "pack", "gsap@3.12.5", "--silent"], cwd=tmp)
        tgz = glob.glob(os.path.join(tmp, "gsap-*.tgz"))[0]
        run(["tar", "xzf", tgz, "-C", tmp]); shutil.copy(os.path.join(tmp, "package", "dist", "gsap.min.js"), g); shutil.rmtree(tmp)
    for name, data in (("hyperframes.json", {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry", "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}}),
                       ("package.json", {"name": "ae-project", "private": True, "type": "module", "scripts": {"check": "npx --yes hyperframes check", "render": "npx --yes hyperframes render"}}),
                       ("meta.json", {"id": "ae", "name": "ae"})):
        p = os.path.join(proj, name)
        if not os.path.exists(p): save(p, data)

CSS = """
@font-face{font-family:"AEFont";src:url("assets/fonts/Heebo.ttf");font-weight:100 900}
@font-face{font-family:"AEEmoji";src:url("assets/fonts/NotoColorEmoji.ttf")}
*{margin:0;padding:0;box-sizing:border-box}
html,body{margin:0;width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:#000}
#root{position:relative;width:100%%;height:100%%;overflow:hidden;font-family:"AEFont","AEEmoji",sans-serif}
#shake{position:absolute;inset:0}
.scene{position:absolute;inset:0;overflow:hidden;background:var(--bg);color:var(--fg)}
.inner{position:absolute;left:90px;right:90px;top:%(top)dpx;bottom:%(bot)dpx;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:26px}
.txt{font-weight:900;line-height:1.12;letter-spacing:-0.01em}
.w{display:inline-block;opacity:0;margin:0 .1em}
.w.em{background:var(--hl);color:var(--hlfg);padding:0 .16em;border-radius:.2em}
.hl{font-weight:900;line-height:1.0;opacity:0}
.num{font-weight:900;line-height:1;opacity:0}
.lab{font-weight:700;opacity:0}
.bub{max-width:84%%;padding:36px 46px;border-radius:44px;font-weight:700;opacity:0;line-height:1.2}
.bub.me{align-self:flex-end;background:var(--hl);color:var(--hlfg);border-bottom-right-radius:12px}
.bub.you{align-self:flex-start;background:#fff;color:#111;border-bottom-left-radius:12px}
.qm{font-weight:900;font-size:360px;opacity:0;color:var(--hl);line-height:1}
.li{display:flex;gap:30px;align-items:center;font-weight:800;font-size:84px;opacity:0}
.ck{background:var(--hl);color:var(--hlfg);border-radius:50%%;width:110px;height:110px;display:grid;place-items:center;font-size:64px;flex:none}
.stk{font-family:"AEEmoji";font-size:170px;opacity:0;line-height:1;height:190px}
.swipe{position:absolute;inset:0}
.deco{position:absolute;inset:0;pointer-events:none}
.sh{position:absolute;opacity:0}
.sh.ring{border-radius:50%%;border:22px solid var(--hl)}
.sh.dot{border-radius:50%%;background:var(--hl)}
.sh.bar{border-radius:40px;background:var(--hl)}
.badge{position:absolute;left:44px;top:56px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:30px;letter-spacing:.12em;opacity:.8}
.badge i{width:22px;height:22px;border-radius:50%%;background:var(--hl);display:inline-block}
#flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}
#fill{position:absolute;left:0;bottom:0;height:8px;width:100%%;background:#fff;opacity:.85}
"""

JS = """
const tl=gsap.timeline({paused:true});
const EZ="%(pop)s";
function P(sel,t,from,dur){tl.fromTo(sel,{opacity:0,scale:from,y:30},{opacity:1,scale:1,y:0,duration:dur,ease:EZ,immediateRender:false},t);}
function W(sel,t){tl.to(sel,{rotation:9,duration:0.16,yoyo:true,repeat:5,ease:"sine.inOut"},t);}
function F(t,a){tl.fromTo("#flash",{opacity:a},{opacity:0,duration:0.22,ease:"none",immediateRender:false},t);}
function S(t,a){tl.fromTo("#shake",{x:0,y:0},{x:a,y:-a*0.6,duration:0.04,ease:"none",immediateRender:false},t);tl.to("#shake",{x:-a*0.8,y:a*0.5,duration:0.05,ease:"none"},t+0.04);tl.to("#shake",{x:0,y:0,duration:0.08,ease:"power2.out"},t+0.09);}
function C(sel,t,to,d,dec){const el=document.querySelector(sel),o={v:0};tl.to(o,{v:to,duration:d,ease:"power3.out",onUpdate:()=>{el.textContent=o.v.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec});}},t);}
function D(sel,t,d){tl.fromTo(sel,{opacity:0,scale:0.2},{opacity:0.9,scale:1,duration:0.5,ease:"back.out(1.7)",stagger:0.08,immediateRender:false},t);tl.to(sel,{y:"+=70",rotation:24,duration:d,ease:"none"},t);}
function PU(sel,t){tl.fromTo(sel+" .inner",{scale:1.12},{scale:1,duration:0.4,ease:"power3.out",immediateRender:false},t);}
"""

def assemble(proj, scenes, built, style, W, H, total, audio_file):
    ensure_assets(proj)
    pal = style["palette"]; top, bot = (220, 380) if H > W else (110, 110)
    bgs = []; prev = -1
    for sc in scenes:
        k = (prev + 1 + (sc["id"] * 2 % max(1, len(pal) - 1))) % len(pal)
        if k == prev: k = (k + 1) % len(pal)
        if sc["spec"]["template"] == "hit" and pal[k]["bg"].lower() in ("#f3eee3",): k = (k + 1) % len(pal)
        bgs.append(k); prev = k
    parts = []; js = []; sfx = []
    for sc, k in zip(scenes, bgs):
        p = pal[k]; b = built[sc["id"]]; d = round(sc["t1"] - sc["t0"], 3)
        sw = ""
        rtl = ' dir="rtl"' if sc["rtl"] else ""
        import random
        rg = random.Random(sc["id"] * 7919 + 13); shp = []
        for q in range(3):
            kind = rg.choice(["ring", "dot", "bar"]); size = rg.randint(180, 420)
            x = rg.choice([-0.1, 0.62, 0.78]) if q != 1 else rg.choice([-0.12, 0.7]); y = rg.choice([0.02, 0.78, 0.05, 0.83][q % 4:q % 4 + 1] + [0.4])[0] if False else [0.04, 0.80, 0.02][q] + rg.uniform(-0.02, 0.04)
            w_, h_ = (size, size) if kind != "bar" else (size * 1.6, 56)
            shp.append(f'<div class="sh {kind}" style="left:{int(x*W)}px;top:{int(y*H)}px;width:{int(w_)}px;height:{int(h_)}px"></div>')
        deco = f'<div class="deco" id="dc{sc["id"]}">{"".join(shp)}</div>'
        badge = f'<div class="badge"><i></i>AGENT {sc["id"]+1:02d}</div>' if style.get("badges", True) else ""
        parts.append(f'<div id="sc{sc["id"]}" class="clip scene"{rtl} data-start="{sc["t0"]}" data-duration="{d}" data-track-index="1" style="--bg:{p["bg"]};--fg:{p["fg"]};--hl:{p["hl"]};--hlfg:{p["hlfg"]}">{deco}{b["html"]}{badge}{sw}</div>')
        js.append(f'D("#dc{sc["id"]} .sh",{sc["t0"]+0.05:.3f},{d});')
        js.append(b["js"])
        if sc["id"]:  # hard cut + punch-in + whoosh (no overlay, so nothing ever hides text)
            js.append(f'PU("#sc{sc["id"]}",{sc["t0"]:.3f});'); sfx.append((sc["t0"], "whoosh", 0.5))
        sfx += b["sfx"]
    css = CSS % {"W": W, "H": H, "top": top, "bot": bot}
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width={W}, height={H}"><title>ae</title>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="ae" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
<div id="shake">{chr(10).join(parts)}</div>
<div id="flash"></div><div id="fill"></div>
<audio id="mix" src="assets/{audio_file}" data-start="0" data-duration="{total}" data-volume="1"></audio>
</div>
<script>{JS % {"pop": style.get("ease", {}).get("pop", "back.out(2.2)")}}
{chr(10).join(js)}
tl.set("#flash",{{opacity:0}},0);
tl.fromTo("#fill",{{scaleX:0,transformOrigin:"0 50%"}},{{scaleX:1,duration:{total},ease:"none"}},0);
window.__timelines={{ae:tl}};
</script></body></html>'''
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(doc)
    return sfx
