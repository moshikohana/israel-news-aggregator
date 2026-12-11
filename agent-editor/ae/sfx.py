"""Procedural sound effects + final mix (voice + sfx + optional music with ducking)."""
import wave, numpy as np
from .util import run

SR = 44100
rng = np.random.default_rng(11)

def _env(n, a=0.005, r=None):
    t = np.arange(n) / SR; r = r or (n / SR - a)
    return np.minimum(t / a, 1) * np.exp(-(t - a).clip(0) / max(r, 1e-3) * 4)

def pop():
    n = int(0.13 * SR); t = np.arange(n) / SR
    f = 520 + 900 * np.exp(-t * 38)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.08)).astype(np.float32)

def ding():
    n = int(0.7 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t) + 0.25 * np.sin(2 * np.pi * 2637 * t)
    return (x * _env(n, 0.002, 0.5) * 0.5).astype(np.float32)

def whoosh():
    n = int(0.35 * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); k = 40
    lp = np.convolve(nz, np.ones(k) / k, mode="same")
    sweep = np.sin(np.pi * t / (n / SR)) ** 2
    return (lp * sweep * 6 * 0.5).astype(np.float32)

def boom():
    n = int(1.1 * SR); t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t * 11)
    b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.4)
    th = np.convolve(rng.standard_normal(n), np.ones(24) / 24, mode="same") * np.exp(-t * 40) * 1.6
    x = b + th * 0.6
    return (x / np.max(np.abs(x))).astype(np.float32)

BANK = {"pop": pop, "ding": ding, "whoosh": whoosh, "boom": boom}

def mix(voice_path, events, total, out_wav, music=None, voice_gain=1.0, sfx_gain=0.5):
    tmp = out_wav + ".voice.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice_path, "-ar", str(SR), "-ac", "1", tmp])
    w = wave.open(tmp); v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    N = int((total + 0.3) * SR); bus = np.zeros(N, np.float32)
    v = v[:N] / (np.max(np.abs(v)) + 1e-6) * 0.85 * voice_gain
    v = np.pad(v, (0, N - len(v)))
    sfx = np.zeros(N, np.float32); cache = {}
    for t, name, g in events:
        if name not in BANK: continue
        x = cache.setdefault(name, BANK[name]()); i = int(t * SR)
        if i < N: sfx[i:i + len(x)] += (x * g * sfx_gain)[: N - i]
    # duck sfx lightly under voice
    env = np.convolve(np.abs(v), np.ones(int(0.12 * SR)) / int(0.12 * SR), mode="same")
    sfx *= 1 - 0.35 * np.clip(env / 0.15, 0, 1)
    bus[:len(v)] += v; bus += sfx
    if music:
        mt = out_wav + ".music.wav"; run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", music, "-t", str(total + 0.3), "-ar", str(SR), "-ac", "1", mt])
        m = wave.open(mt); mx = np.frombuffer(m.readframes(m.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        mx = np.pad(mx, (0, max(0, N - len(mx))))[:N] * 0.16 * (1 - 0.6 * np.clip(env / 0.12, 0, 1))
        bus += mx
    bus = np.clip(bus / max(1.0, np.max(np.abs(bus)) / 0.97), -1, 1)
    o = wave.open(out_wav, "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((bus * 32767).astype(np.int16).tobytes()); o.close()
