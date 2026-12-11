"""Script mode: you already have the text. Use audio only for timing (no ASR errors, perfect spelling)."""
import re, tempfile
from .transcribe import _to_wav16, _read, split_on_pauses, _words_even
from .util import duration

def split_sentences(text):
    parts = re.split(r"(?<=[.!?…])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]

def align_script(script_text, audio):
    wav = tempfile.mktemp(suffix=".wav"); _to_wav16(audio, wav)
    x, sr = _read(wav); chunks = split_on_pauses(x, sr, min_gap=0.18, max_len=60)
    voiced = [(a, b) for a, b in chunks]
    total_voiced = sum(b - a for a, b in voiced) or 1.0
    sents = split_sentences(script_text)
    weights = [max(3, len(re.sub(r"\W", "", s))) for s in sents]; W = sum(weights)
    def to_time(frac):  # map a fraction of the voiced timeline to real time
        d = frac * total_voiced
        for a, b in voiced:
            if d <= (b - a) + 1e-9: return a + d
            d -= (b - a)
        return voiced[-1][1]
    segs = []; acc = 0
    for s, w in zip(sents, weights):
        a, b = to_time(acc / W), to_time((acc + w) / W); acc += w
        segs.append({"start": round(a, 3), "end": round(max(b, a + 0.4), 3), "text": s, "words": _words_even(s, a, b)})
    return {"language": "script", "duration": duration(audio), "segments": segs}
