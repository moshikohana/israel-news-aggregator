import argparse, os, sys, json, shutil, subprocess
from .util import load, save, duration, log, run, which
from .transcribe import transcribe
from .script import align_script
from .plan import plan
from .workers import run_pool
from .assemble import assemble, ensure_assets
from .sfx import mix

def aspect(a):
    return {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}[a]

def cmd_run(a):
    work = os.path.abspath(a.dir); proj = os.path.join(work, "project"); os.makedirs(proj, exist_ok=True)
    style = load(a.style)
    W, H = aspect(a.aspect)
    # 1. transcript
    tpath = os.path.join(work, "transcript.json")
    if a.transcript: tr = load(a.transcript)
    elif a.script: tr = align_script(open(a.script, encoding='utf-8').read(), a.audio)
    elif os.path.exists(tpath) and not a.retranscribe: tr = load(tpath)
    else: tr = transcribe(a.audio, lang=a.lang)
    save(tpath, tr)
    # 2. plan
    scenes = plan(tr, style, planner=a.planner, workers=a.workers)
    save(os.path.join(work, "plan.json"), scenes)
    total = round(scenes[-1]["t1"], 2)
    # 3. parallel agents
    ctx = {"W": W, "H": H, "style": style}
    built = run_pool(scenes, ctx, workers=a.workers)
    # 4. assemble + audio
    ensure_assets(proj)
    audio = "mix.m4a"
    events = assemble(proj, scenes, built, style, W, H, total, audio)
    wav = os.path.join(work, "mix.wav")
    mix(a.audio, events, total, wav, music=a.music, voice_gain=style.get("sfx", {}).get("voice_gain", 1.0), sfx_gain=style.get("sfx", {}).get("gain", 0.5))
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "aac", "-b:a", "192k", os.path.join(proj, "assets", audio)])
    log(f"project ready: {proj}  ({len(scenes)} scenes, {total}s)")
    if a.check:
        r = subprocess.run(["npx", "--yes", "hyperframes", "check"], cwd=proj, capture_output=True, text=True)
        print("\n".join(l for l in (r.stdout + r.stderr).splitlines() if "error(s)" in l or "Check" in l or "✗" in l))
    if a.render:
        subprocess.run(["npx", "--yes", "hyperframes", "render", "-o", "out.mp4"], cwd=proj, check=True)
        log("rendered", os.path.join(proj, "out.mp4"))

def main(argv=None):
    p = argparse.ArgumentParser(prog="ae", description="Parallel multi-agent video editor on Hyperframes")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="voice-over -> finished video")
    r.add_argument("audio"); r.add_argument("--dir", default="ae-work")
    r.add_argument("--style", default=os.path.join(os.path.dirname(__file__), "..", "styles", "pop.json"))
    r.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    r.add_argument("--lang"); r.add_argument("--transcript"); r.add_argument("--script", help="text file with the exact script; audio is used only for timing"); r.add_argument("--retranscribe", action="store_true")
    r.add_argument("--planner", default="auto", choices=["auto", "rules", "claude"])
    r.add_argument("--workers", type=int, default=20); r.add_argument("--music")
    r.add_argument("--check", action="store_true"); r.add_argument("--render", action="store_true")
    r.set_defaults(fn=cmd_run)
    a = p.parse_args(argv); a.fn(a)

if __name__ == "__main__":
    main()
