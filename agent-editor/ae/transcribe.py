"""Voice-over -> timed segments. Backends: faster-whisper (word times) or sherpa-onnx whisper (chunked)."""
import os, re, subprocess, tempfile, wave
import numpy as np
from .util import run, log, duration

def _to_wav16(audio, out):
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", audio, "-ar", "16000", "-ac", "1", out])

def _read(path):
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return x, w.getframerate()

def split_on_pauses(x, sr, min_gap=0.22, max_len=7.0, min_len=0.5):
    """Energy-based chunking: cut at pauses so each chunk is one phrase."""
    h = int(0.02 * sr); n = len(x) // h
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i * h:(i + 1) * h] ** 2)) + 1e-6) for i in range(n)])
    thr = max(np.percentile(db, 20) + 4, -50)
    voiced = db > thr
    chunks = []; i = 0
    while i < n:
        if voiced[i]:
            j = i; gap = 0
            while j < n and gap * 0.02 < min_gap:
                gap = 0 if voiced[j] else gap + 1
                j += 1
            end = j - gap
            chunks.append([i * 0.02, end * 0.02]); i = j
        else:
            i += 1
    out = []
    for a, b in chunks:
        while b - a > max_len:
            out.append([a, a + max_len]); a += max_len
        out.append([a, b])
    merged = []
    for c in out:
        if merged and (c[1] - c[0] < min_len or merged[-1][1] - merged[-1][0] < min_len) and c[0] - merged[-1][1] < 0.5:
            merged[-1][1] = c[1]
        else:
            merged.append(c)
    return merged

def _words_even(text, a, b):
    ws = text.split()
    if not ws: return []
    wts = [len(re.sub(r"\W", "", w)) + 2 + (3 if w[-1] in ".?!," else 0) for w in ws]
    tot = sum(wts); acc = 0; out = []
    for w, c in zip(ws, wts):
        out.append({"w": w, "t0": round(a + (b - a) * acc / tot, 3), "t1": round(a + (b - a) * (acc + c) / tot, 3)}); acc += c
    return out

def transcribe(audio, lang=None, backend="auto", model_dir=None):
    wav = tempfile.mktemp(suffix=".wav"); _to_wav16(audio, wav)
    total = duration(audio)
    if backend in ("auto", "faster-whisper"):
        try:
            from faster_whisper import WhisperModel
            m = WhisperModel(os.environ.get("AE_WHISPER_MODEL", "small"), compute_type="int8")
            segs, info = m.transcribe(wav, language=lang, word_timestamps=True, vad_filter=True)
            out = []
            for s in segs:
                ws = [{"w": w.word.strip(), "t0": round(w.start, 3), "t1": round(w.end, 3)} for w in (s.words or [])]
                out.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": ws})
            log(f"faster-whisper: {len(out)} segments, lang={info.language}")
            return {"language": info.language, "duration": total, "segments": out}
        except ImportError:
            if backend == "faster-whisper": raise
    # sherpa-onnx whisper (chunked)
    import sherpa_onnx, glob
    d = model_dir or os.environ.get("AE_SHERPA_WHISPER")
    if not d: raise SystemExit("No transcription backend: `pip install faster-whisper` or set AE_SHERPA_WHISPER to a sherpa-onnx whisper model dir")
    r = sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=glob.glob(d + "/*-encoder.int8.onnx")[0], decoder=glob.glob(d + "/*-decoder.int8.onnx")[0],
        tokens=glob.glob(d + "/*-tokens.txt")[0], language=lang or "en", task="transcribe", num_threads=4)
    x, sr = _read(wav); out = []
    for a, b in split_on_pauses(x, sr):
        st = r.create_stream(); st.accept_waveform(sr, x[int(max(0, a - 0.1) * sr):int((b + 0.1) * sr)]); r.decode_stream(st)
        t = st.result.text.strip()
        if t and not re.fullmatch(r"[\[\(\*].*[\]\)\*]", t):
            out.append({"start": round(a, 3), "end": round(b, 3), "text": t, "words": _words_even(t, a, b)})
    log(f"sherpa whisper: {len(out)} segments")
    return {"language": lang or "en", "duration": total, "segments": out}
