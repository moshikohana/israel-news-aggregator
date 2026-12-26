import json, random
random.seed(5)
D=25.94
BEAT0,BP=0.38,0.3925
beats=[round(BEAT0+k*BP,3) for k in range(int((D-BEAT0)/BP))]
# lines: (start,end,[(word,emph,t or None)],extra)
L=[
 (0.38,3.2,[("ממשלת",0,.38),("הונאה,",1,.95),("<br>",0,None),("אתם",0,1.96),("כולם",0,2.3),("שקרנים!",1,2.62)],"lie"),
 (3.1,6.1,[("הלכתם",0,3.15),("וישבתם",0,3.65),("עם",0,4.2),("תומכי",1,4.45),("המחבלים!",1,5.1)],"sit"),
 (6.1,9.0,[("איך",0,6.15),("אתם",0,6.55),("לא",0,6.9),("זוכרים",0,7.25),("את",0,7.7),("השביעי",1,7.95),("לעשירי?",1,8.45)],"oct"),
 (9.06,12.3,[("כולכם",0,9.1),("חבורה",0,9.8),("של",0,10.45),("הבאסים!",1,10.85)],"boss"),
 (12.4,15.7,[("מוצאי",0,12.45),("שבת,",0,13.0),("<br>",0,None),("כל",0,13.75),("הימים",0,14.15),("בהפגנה!",1,14.75)],"sat"),
 (15.85,18.9,[("באים",0,15.9),("לתל",0,16.45),("אביב",1,16.85),("<br>",0,None),("כולם",0,17.5),("מכל",0,17.95),("המדינה!",1,18.4)],"ta"),
 (19.0,22.2,[("את",0,19.0),("הקול",1,19.3),("שלנו",1,19.75),("<br>",0,None),("אף",0,20.4),("אחד",0,20.75),("פה",0,21.1),("לא",0,21.4),("ישתיק!",1,21.65)],"voice"),
 (22.3,26.0,[("לא",0,22.35),("אף",0,23.0),("שמאלן",1,23.7),("<br>",0,None),("מלשין!",1,24.45)],"final"),
]
# crowd
def flag(x,y,s=1.0):
    return f'''<g class="flag" transform="translate({x},{y}) scale({s})"><line x1="0" y1="0" x2="0" y2="-210" stroke="#222" stroke-width="7"/><g class="fl" style="transform-origin:0 -210px"><rect x="0" y="-210" width="150" height="104" fill="#fff"/><rect x="0" y="-196" width="150" height="14" fill="#1d4fbf"/><rect x="0" y="-134" width="150" height="14" fill="#1d4fbf"/><polygon points="75,-188 88,-165 62,-165" fill="none" stroke="#1d4fbf" stroke-width="5"/><polygon points="75,-128 88,-151 62,-151" fill="none" stroke="#1d4fbf" stroke-width="5"/></g></g>'''
def sign(x,y,col,s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})"><line x1="0" y1="0" x2="0" y2="-180" stroke="#222" stroke-width="7"/><rect x="-60" y="-260" width="120" height="90" rx="6" fill="{col}" transform="rotate({random.randint(-6,6)} 0 -215)"/><rect x="-44" y="-240" width="88" height="10" fill="#0003"/><rect x="-44" y="-218" width="64" height="10" fill="#0003"/></g>'
def person(x,y,s,col):
    return f'<g class="ppl" transform="translate({x},{y}) scale({s})"><circle cx="0" cy="-118" r="30" fill="{col}"/><path d="M-52,0 C-52,-60 -40,-92 0,-92 C40,-92 52,-60 52,0 Z" fill="{col}"/></g>'
crowd=[]
back=[(x,1700,0.9) for x in range(20,1100,92)]
mid=[(x+30,1800,1.1) for x in range(0,1100,104)]
front=[(x+10,1930,1.35) for x in range(-20,1120,130)]
rows=[]
for (row,col) in ((back,'#0b1226'),(mid,'#070b16'),(front,'#03050b')):
    g=''
    for i,(x,y,s) in enumerate(row):
        x+=random.randint(-14,14)
        g+=person(x,y,s,col)
        r=random.random()
        if r<0.17: g+=flag(x+10,y-90*s,s*0.8)
        elif r<0.3: g+=sign(x,y-90*s,random.choice(['#f5c518','#e63946','#fff','#1d4fbf']),s*0.9)
    rows.append(g)
# html
words_js=[]; lines_html=''
for i,(s,e,ws,ex) in enumerate(L):
    sp=''
    k=0
    for w,em,t in ws:
        if w=="<br>": sp+='<br>'; continue
        sp+=f'<span class="w{" em" if em else ""}" id="w{i}_{k}">{w}</span> '; k+=1
    lines_html+=f'<div class="line" id="ln{i}"><div class="txt">{sp}</div></div>'
spec=[]
for i,(s,e,ws,ex) in enumerate(L):
    spec.append({"s":s,"e":e,"t":[t for w,em,t in ws if t is not None],"ex":ex})
parts=[]
for p in range(26):
    parts.append(f'<circle class="ember" id="em{p}" r="{random.choice([3,4,5,6])}" cx="{random.randint(0,1080)}" cy="1950" fill="{random.choice(["#ff8a3d","#ffd166","#ff5d3d"])}"/>')
html=f'''<!doctype html>
<html lang="he" dir="rtl" data-resolution="portrait"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Heebo";src:url("assets/fonts/Heebo.ttf");font-weight:100 900}}
@font-face{{font-family:"Emo";src:url("assets/fonts/NotoColorEmoji.ttf")}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#04060d}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Heebo","Emo",sans-serif;color:#fff;background:linear-gradient(180deg,#05070f 0%,#0c1530 50%,#1a1022 78%,#2a0f14 100%)}}
.abs{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#glow{{background:radial-gradient(70% 38% at 50% 100%,rgba(255,120,40,.75),rgba(255,80,40,.0) 70%);opacity:.5}}
#stripe{{background:repeating-linear-gradient(115deg,rgba(255,255,255,.035) 0 60px,rgba(255,255,255,0) 60px 120px)}}
.beam{{position:absolute;top:-200px;width:520px;height:2300px;background:linear-gradient(180deg,rgba(255,255,255,.22),rgba(255,255,255,0));clip-path:polygon(46% 0,54% 0,100% 100%,0 100%);opacity:.0;transform-origin:50% 0}}
#strobeL,#strobeR{{position:absolute;top:0;width:340px;height:1920px;opacity:0}}
#strobeL{{left:0;background:linear-gradient(90deg,rgba(40,90,255,.7),rgba(40,90,255,0))}}
#strobeR{{right:0;background:linear-gradient(270deg,rgba(255,40,70,.7),rgba(255,40,70,0))}}
.line{{position:absolute;left:90px;right:90px;top:300px;height:1000px;display:flex;align-items:center;justify-content:center;text-align:center;opacity:0}}
.txt{{font-size:150px;font-weight:900;line-height:1.08;letter-spacing:-.01em;text-shadow:0 10px 0 rgba(0,0,0,.55),0 0 50px rgba(0,0,0,.6)}}
.w{{display:inline-block;opacity:0;margin:0 10px}}
.w.em{{color:#0b1226;background:#ffd426;padding:0 22px;border-radius:26px;text-shadow:none;transform:rotate(-1.5deg)}}
.big{{position:absolute;left:0;width:1080px;text-align:center;font-weight:900;opacity:0}}
.emo{{position:absolute;font-family:"Emo";opacity:0}}
#crowd{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.fl{{}}
#vig{{background:radial-gradient(120% 90% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.65) 100%)}}
#grain{{opacity:.0}}
</style></head><body>
<div id="root" data-composition-id="protest" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
<div id="shake" class="abs">
<div id="bg" class="abs"></div>
<div id="stripe" class="abs"></div>
<div id="glow" class="abs"></div>
<div class="beam" id="bm1" style="left:-80px"></div><div class="beam" id="bm2" style="right:-80px"></div>
<div id="strobeL"></div><div id="strobeR"></div>
<svg class="abs" id="fxsvg" viewBox="0 0 1080 1920" width="1080" height="1920">
 {''.join(parts)}
 <g id="rings" fill="none" stroke="#ffd426" stroke-width="10" opacity="0"><circle id="r1" cx="540" cy="640" r="120"/><circle id="r2" cx="540" cy="640" r="120"/><circle id="r3" cx="540" cy="640" r="120"/></g>
 <g id="arrows" opacity="0" fill="#ffd426"><path id="a1" d="M60,380 L330,640 L60,900 Z" /><path id="a2" d="M1020,380 L750,640 L1020,900 Z"/></g>
</svg>
<div class="big" id="b_oct" style="top:520px;font-size:560px;color:rgba(255,255,255,.3);direction:ltr">7.10</div>
<div class="big" id="b_ta" style="top:230px;font-size:110px;color:#ffd426">📍 תל אביב</div>
<div class="emo" id="e_mega" style="left:120px;top:1000px;font-size:200px">📢</div>
<div class="emo" id="e_fist" style="left:760px;top:1000px;font-size:220px">✊</div>
<div class="emo" id="e_flag" style="left:120px;top:1000px;font-size:200px">🇮🇱</div>
<div id="beatwrap" class="abs">{lines_html}</div>
<div id="crowd"><g></g>
<svg class="abs" id="crsvg" viewBox="0 0 1080 1920" width="1080" height="1920"><g id="c1">{rows[0]}</g><g id="c2">{rows[1]}</g><g id="c3">{rows[2]}</g></svg></div>

</div>
<div class="abs" id="flash" style="background:#fff;opacity:0"></div>
<audio id="song" src="assets/song.m4a" data-start="0" data-duration="{D}" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
const SPEC={json.dumps(spec)};
const BEATS={json.dumps(beats)};
gsap.set(".word,.w",{{opacity:0}});
// ambience
document.querySelectorAll(".ember").forEach((e,i)=>{{const d=6+i%5*1.3;for(let t=(i*0.7)%d;t<{D};t+=d){{tl.fromTo(e,{{y:0,x:0,opacity:.9}},{{y:-(900+i*20),x:(i%2?1:-1)*(60+i*5),opacity:0,duration:d,ease:"none",immediateRender:false}},t);}}}});
tl.to("#bm1",{{rotation:18,opacity:.5,duration:6,yoyo:true,repeat:4,ease:"sine.inOut"}},0);
tl.to("#bm2",{{rotation:-18,opacity:.5,duration:6.5,yoyo:true,repeat:4,ease:"sine.inOut"}},0);
document.querySelectorAll(".fl").forEach((f,i)=>{{tl.fromTo(f,{{skewY:-7,scaleX:.94}},{{skewY:7,scaleX:1.04,duration:.55+(i%4)*.07,yoyo:true,repeat:Math.ceil({D}/.6),ease:"sine.inOut"}},i*.05);}});
// beats
BEATS.forEach((t,i)=>{{
  tl.fromTo("#glow",{{opacity:.95}},{{opacity:.5,duration:.35,ease:"power2.out",immediateRender:false}},t);
  tl.fromTo("#c3",{{y:0}},{{y:-22,duration:.09,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},t);
  tl.fromTo("#c2",{{y:0}},{{y:-14,duration:.1,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},t+.02);
  tl.fromTo("#c1",{{y:0}},{{y:-9,duration:.11,yoyo:true,repeat:1,ease:"power1.out",immediateRender:false}},t+.04);
  tl.fromTo("#beatwrap",{{scale:1.035}},{{scale:1,duration:.3,ease:"power2.out",svgOrigin:"540 800",immediateRender:false}},t);
  if(i%2==0) tl.fromTo("#strobeL",{{opacity:.55}},{{opacity:0,duration:.25,immediateRender:false}},t); else tl.fromTo("#strobeR",{{opacity:.55}},{{opacity:0,duration:.25,immediateRender:false}},t);
}});
// lines
SPEC.forEach((L,i)=>{{
  const ln="#ln"+i;
  tl.set(ln,{{opacity:1}},L.s-.04);
  L.t.forEach((t,k)=>{{
    tl.fromTo("#w"+i+"_"+k,{{opacity:0,scale:.3,y:70,rotation:(k%2?-6:6)}},{{opacity:1,scale:1,y:0,rotation:0,duration:.38,ease:"back.out(2.4)",immediateRender:false}},t);
  }});
  const nxt=SPEC[i+1]?SPEC[i+1].s:{D};
  if(i<SPEC.length-1) tl.to(ln,{{opacity:0,scale:.92,duration:.14,ease:"power2.in"}},nxt-.18);
  // line shake on last word
  const lt=L.t[L.t.length-1];
  tl.fromTo("#shake",{{x:0,y:0}},{{x:14,y:-10,duration:.05,yoyo:true,repeat:5,ease:"none",immediateRender:false}},lt);
  tl.fromTo("#flash",{{opacity:.35}},{{opacity:0,duration:.25,immediateRender:false}},lt);
}});
// extras
tl.fromTo("#b_oct",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.6,ease:"power3.out"}},6.1);
tl.to("#b_oct",{{opacity:0,duration:.25}},8.85);
tl.fromTo("#b_ta",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:.5,ease:"back.out(2)"}},15.85);
tl.to("#b_ta",{{opacity:0,duration:.25}},18.8);
tl.set("#arrows",{{opacity:.45}},15.9);
tl.fromTo("#a1",{{x:-200}},{{x:90,duration:2.6,ease:"power2.out"}},15.9);
tl.fromTo("#a2",{{x:200}},{{x:-90,duration:2.6,ease:"power2.out"}},15.9);
tl.to("#arrows",{{opacity:0,duration:.25}},18.8);
tl.set("#rings",{{opacity:1}},19.0);
["#r1","#r2","#r3"].forEach((r,k)=>tl.fromTo(r,{{attr:{{r:80}},opacity:.9}},{{attr:{{r:560}},opacity:0,duration:1.1,repeat:2,ease:"power1.out"}},19.0+k*.35));
tl.set("#rings",{{opacity:0}},22.2);
tl.fromTo("#e_mega",{{opacity:0,scale:.2,rotation:-20}},{{opacity:1,scale:1,rotation:0,duration:.5,ease:"back.out(2.5)"}},19.0);
tl.to("#e_mega",{{opacity:0,duration:.2}},22.1);
tl.fromTo("#e_fist",{{opacity:0,scale:.2,y:80}},{{opacity:1,scale:1,y:0,duration:.5,ease:"back.out(2.5)"}},22.35);
tl.fromTo("#e_flag",{{opacity:0,scale:.2,y:80}},{{opacity:1,scale:1,y:0,duration:.5,ease:"back.out(2.5)"}},22.5);
tl.to("#glow",{{opacity:1,duration:2,ease:"none"}},22.6);
tl.to({{}},{{duration:.01}},{D});
window.__timelines["protest"]=tl;
</script></body></html>'''
open('index.html','w').write(html)
