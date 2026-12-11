import json, os, re, subprocess, shutil, sys

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:200]}\n{r.stderr[-800:]}")
    return r.stdout

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def save(p, obj):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)

def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(out.strip())

RTL = re.compile(r"[֐-׿؀-ۿ]")
def is_rtl(text):
    return len(RTL.findall(text)) > len(text) * 0.25

def which(x):
    return shutil.which(x) is not None

def log(*a):
    print("[ae]", *a, file=sys.stderr, flush=True)
