"""Transcript -> scene plan. Each scene is an independent unit of work for one agent."""
import json, re, subprocess, shutil, concurrent.futures as cf
from .util import log, is_rtl

NUM = re.compile(r"\d[\d,\.]*")
STOP = set("the a an and or of to in on at for with is are was were it this that you your i we they he she be been do does did not no so but if as by from have has had will would can could just my our their his her them me us what who why how when".split())
EMOJI = {  # tiny multilingual starter map; extend via style.json "emoji"
    "money": "💰", "dollar": "💵", "phone": "📱", "chat": "💬", "group": "👥", "agent": "🤖", "agents": "🤖", "video": "🎬", "edit": "✂️",
    "fast": "⚡", "speed": "⚡", "time": "⏱️", "book": "📖", "fire": "🔥", "idea": "💡", "love": "❤️", "warning": "⚠️", "stop": "🛑",
    "target": "🎯", "world": "🌍", "star": "⭐", "rocket": "🚀", "magic": "✨", "code": "💻", "scene": "🎞️", "style": "🎨", "sound": "🔊",
    "ישראל": "🇮🇱", "כסף": "💰", "טלפון": "📱", "ספר": "📖", "וידאו": "🎬", "עריכה": "✂️",
    "dinheiro": "💰", "grupo": "👥", "celular": "📱", "print": "📸",
}
TEMPLATES = ["hit", "kinetic", "stat", "bubble", "question", "list"]

def _split(seg, max_len):
    """recursively split a segment at the best punctuation near its middle until every piece fits max_len."""
    words = seg.get("words") or []
    if (seg["end"] - seg["start"]) <= max_len or len(words) < 4: return [seg]
    mid = (seg["start"] + seg["end"]) / 2
    def score(i):
        w = words[i]["w"]; p = 0 if re.search(r"[.?!]$", w) else 1 if re.search(r"[,;:]$", w) else 3
        return p * 10 + abs(words[i]["t1"] - mid)
    cand = [i for i in range(1, len(words) - 1)]
    k = min(cand, key=score)
    a, b = words[:k + 1], words[k + 1:]
    out = []
    for part in (a, b):
        out += _split({"start": part[0]["t0"], "end": part[-1]["t1"], "text": " ".join(w["w"] for w in part), "words": part}, max_len)
    return out

def split_scenes(transcript, min_len=1.0, max_len=3.8):
    segs = []
    for s in transcript["segments"]: segs += _split(s, max_len)
    out = []
    for s in segs:  # merge very short neighbours
        if out and (s["end"] - s["start"] < min_len) and (s["start"] - out[-1]["end"] < 0.45):
            o = out[-1]; o["end"] = s["end"]; o["text"] += " " + s["text"]; o["words"] = (o.get("words") or []) + (s.get("words") or [])
        else:
            out.append(dict(s))
    scenes = []
    bounds = [0.0]
    for i in range(len(out) - 1):
        gap_mid = (out[i]["end"] + out[i + 1]["start"]) / 2
        bounds.append(round(max(out[i]["end"] + 0.02, min(gap_mid, out[i + 1]["start"] - 0.04)), 3))
    bounds.append(round(max(transcript["duration"], out[-1]["end"] + 0.1), 3) if out else 0.0)
    for i, s in enumerate(out):
        t1 = max(bounds[i + 1], bounds[i] + 0.3)
        scenes.append({"id": i, "t0": bounds[i], "t1": t1, "text": s["text"].strip(), "words": s.get("words") or [], "rtl": is_rtl(s["text"])})
    return scenes

def _keyword(text):
    n = NUM.search(text)
    if n: return n.group(0).strip(",.")
    cands = [w for w in re.findall(r"[\w'֐-׿]+", text) if w.lower() not in STOP and len(w) > 3]
    return max(cands, key=len) if cands else (text.split()[-1] if text.split() else "")

def _emoji(text, extra):
    m = {**EMOJI, **extra}
    for w in re.findall(r"[\w֐-׿]+", text.lower()):
        if w in m: return m[w]
    return None

def rules_spec(sc, style):
    t = sc["text"]; wc = len(t.split()); key = _keyword(t)
    q = t.rstrip().endswith("?")
    quoted = bool(re.search(r"[\"“”«»]|^\s*[-–—]", t)) or t.count(":") == 1
    if len(NUM.findall(t)) == 1 and wc <= 7 and re.search(r"\d", key): tpl = "stat"
    elif q: tpl = "question"
    elif quoted and wc >= 4: tpl = "bubble"
    elif wc <= 3: tpl = "hit"
    elif (t.count(",") >= 2 or re.search(r"\b(first|second|third|1\.|2\.)\b", t.lower())) and wc >= 6: tpl = "list"
    else: tpl = "kinetic"
    return {"template": tpl, "emphasis": key, "emoji": _emoji(t, style.get("emoji", {}))}

CLAUDE_PROMPT = """You are one of many parallel editing agents. Return ONLY JSON, no prose.
Pick how ONE scene of a short vertical video should look.
Templates: {templates}.  hit=1-3 giant words; kinetic=sentence with word-synced pop and one highlighted word; stat=a big count-up number; bubble=chat bubbles for dialogue/quotes; question=question with animated ?; list=short bullet reveal.
Scene text ({lang}): {text!r}
Previous scene template: {prev}.  Avoid repeating it twice in a row.
JSON schema: {{"template": one of templates, "emphasis": one word or number from the text, "emoji": optional single emoji or null, "lines": optional list of <=3 short strings to show instead of the raw text}}"""

def claude_spec(sc, style, prev, timeout=90):
    prompt = CLAUDE_PROMPT.format(templates=TEMPLATES, text=sc["text"], prev=prev, lang="rtl" if sc["rtl"] else "ltr")
    r = subprocess.run(["claude", "-p", prompt], capture_output=True, text=True, timeout=timeout)
    m = re.search(r"\{.*\}", r.stdout, re.S)
    spec = json.loads(m.group(0))
    if spec.get("template") not in TEMPLATES: raise ValueError("bad template")
    return spec

def plan(transcript, style, planner="auto", workers=8):
    scenes = split_scenes(transcript)
    use_llm = planner == "claude" or (planner == "auto" and shutil.which("claude"))
    for i, sc in enumerate(scenes): sc["spec"] = rules_spec(sc, style)
    if use_llm:
        def job(i):
            try: return i, claude_spec(scenes[i], style, scenes[i - 1]["spec"]["template"] if i else None)
            except Exception as e: return i, None
        with cf.ThreadPoolExecutor(workers) as ex:
            for i, spec in ex.map(job, range(len(scenes))):
                if spec: scenes[i]["spec"] = {**scenes[i]["spec"], **{k: v for k, v in spec.items() if v}}; scenes[i]["spec"]["by"] = "claude"
    prev = None
    for sc in scenes:  # no identical neighbours (keeps rhythm)
        if sc["spec"]["template"] == prev and sc["spec"]["template"] in ("hit", "kinetic"):
            sc["spec"]["template"] = "kinetic" if prev == "hit" else "hit" if len(sc["text"].split()) <= 4 else prev
        prev = sc["spec"]["template"]
    log(f"plan: {len(scenes)} scenes -> " + ", ".join(s['spec']['template'] for s in scenes))
    return scenes
