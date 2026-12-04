import numpy as np, sys, wave
SR = 44100

def note(f): return 440 * 2 ** ((f - 69) / 12)

def kick(n):
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)

def snare(n, rng):
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18)

def hat(n, rng):
    t = np.arange(n) / SR
    x = rng.standard_normal(n); x = np.diff(np.concatenate([[0], x]))
    return x * np.exp(-t * 60) * 0.35

def epiano(freqs, n):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        out += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3)) * np.exp(-t * 1.2)
    return out / len(freqs)

def pluck(f, n):
    t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * f * t)) * 0.3 * np.exp(-t * 9) + np.sin(2 * np.pi * f * t) * np.exp(-t * 6)

def build(bpm, secs, chords, style, seed):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm; bar = beat * 4
    N = int(secs * SR); mix = np.zeros(N + SR * 3)
    def add(sig, at, g):
        i = int(at * SR); mix[i:i + len(sig)] += sig * g
    nbars = int(secs / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        ch = chords[b % len(chords)]
        add(epiano([note(m) for m in ch], int(bar * SR)), t0, 0.28)
        add(np.sin(2 * np.pi * note(ch[0] - 12) * np.arange(int(bar * SR)) / SR) * np.exp(-np.arange(int(bar * SR)) / SR * 0.8), t0, 0.32)
        intro = b == 0
        for s in range(8):
            ts = t0 + s * beat / 2
            if not intro: add(hat(int(0.08 * SR), rng), ts + (0.02 if s % 2 else 0), 0.5)
        if not intro:
            kicks = [0, 2.5] if style == "lofi" else [0, 1, 2, 3]
            for k in kicks: add(kick(int(0.4 * SR)), t0 + k * beat, 0.9)
            for sn in [1, 3]: add(snare(int(0.25 * SR), rng), t0 + sn * beat, 0.35 if style == "lofi" else 0.45)
        if style == "edm" and not intro:
            arp = [ch[0], ch[1], ch[2], ch[1] + 12]
            for s in range(8):
                add(pluck(note(arp[s % 4] + 12), int(0.2 * SR)), t0 + s * beat / 2, 0.12)
    mix = mix[:N]
    # warm lowpass + light vinyl noise for lofi
    if style == "lofi":
        a = 0.25; y = np.zeros_like(mix); acc = 0
        y = np.convolve(mix, np.ones(6) / 6, mode="same")
        mix = y + rng.standard_normal(N) * 0.004
    mix = np.tanh(mix * 1.2)
    mix /= np.max(np.abs(mix)) * 1.12
    return mix

def save(x, path):
    st = np.stack([x, x], 1)
    d = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

if __name__ == "__main__":
    # Am7 - Fmaj7 - Cmaj7 - G6
    lofi = build(88, 60, [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 64]], "lofi", 1)
    save(lofi, "m1.wav")
    edm = build(108, 60, [[50, 53, 57, 60], [46, 50, 53, 57], [53, 57, 60, 64], [48, 52, 55, 59]], "edm", 2)
    save(edm, "m2.wav")
