"""The agent pool. One worker = one scene. Workers never touch shared files, so they can run fully in parallel
(this is the same trick as 'multiplayer' editors: independent scene components + one shared style)."""
import concurrent.futures as cf, time
from .templates import REGISTRY
from .util import log

def build_scene(args):
    sc, ctx = args
    ctx = {**ctx, "sfx": []}
    t = time.time()
    try:
        html, js = REGISTRY[sc["spec"]["template"]](sc, ctx)
        err = None
    except Exception as e:  # never let one scene kill the cut: fall back to the plain kinetic template
        html, js = REGISTRY["kinetic"](sc, {**ctx, "sfx": ctx["sfx"]}); err = repr(e)
    return {"id": sc["id"], "html": html, "js": js, "sfx": ctx["sfx"], "ms": int((time.time() - t) * 1000), "err": err}

def run_pool(scenes, ctx, workers=20):
    jobs = [(sc, ctx) for sc in scenes]
    out = {}
    with cf.ProcessPoolExecutor(max_workers=min(workers, len(jobs) or 1)) as ex:
        for r in ex.map(build_scene, jobs):
            out[r["id"]] = r
            log(f"agent {r['id']:02d} {scenes[r['id']]['spec']['template']:<8} {r['ms']:>4} ms" + (f"  FALLBACK {r['err']}" if r["err"] else ""))
    return out
