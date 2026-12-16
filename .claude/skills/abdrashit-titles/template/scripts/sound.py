# Музыка (тихий эмоциональный эмбиент + пиано) и звуки синтезом. Ничего скачивать не надо.
# python3 scripts/sound.py ДЛИНА "вжухи через запятую" "удары через запятую" "блеск через запятую"
import sys, numpy as np, wave
SR = 48000
dur = float(sys.argv[1]); L = lambda s: [float(x) for x in s.split(',') if x.strip()] if len(sys.argv) > 1 else []
wh, hits, shine = L(sys.argv[2]), L(sys.argv[3]), L(sys.argv[4])
n = int(dur * SR); t = np.arange(n) / SR
rng = np.random.default_rng(7)
def f(note): return 440 * 2 ** ((note - 69) / 12)
music = np.zeros((n, 2))
# аккорды: Am - F - C - G, по 4.8 с
prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
bar = 4.8
for i in range(int(dur / bar) + 1):
    ch = prog[i % 4]; s0 = i * bar
    seg = (t >= s0 - 0.6) & (t < s0 + bar + 0.6); tt = t[seg] - s0
    env = np.clip((tt + 0.6) / 1.2, 0, 1) * np.clip((bar + 0.6 - tt) / 1.2, 0, 1)
    pad = sum(np.sin(2 * np.pi * f(m) * tt * (1 + d)) for m in ch for d in (-0.003, 0.003)) / 8
    pad += 0.5 * np.sin(2 * np.pi * f(ch[0] - 12) * tt)
    music[seg, 0] += 0.16 * env * pad; music[seg, 1] += 0.16 * env * pad
    # пиано: арпеджио по восьмым
    for k in range(8):
        st = s0 + k * bar / 8; m = ch[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12
        a = int(st * SR)
        if a >= n or a < 0: continue
        ln = min(n - a, int(2.5 * SR)); tk = np.arange(ln) / SR
        note = (np.sin(2 * np.pi * f(m) * tk) + 0.35 * np.sin(4 * np.pi * f(m) * tk) + 0.1 * np.sin(6 * np.pi * f(m) * tk)) * np.exp(-tk * 2.2) * np.clip(tk / 0.005, 0, 1)
        pan = 0.5 + 0.3 * np.sin(k)
        music[a:a + ln, 0] += 0.09 * note * (1 - pan) * 2; music[a:a + ln, 1] += 0.09 * note * pan * 2
# простая «реверберация»
for dly, g in ((0.11, 0.35), (0.23, 0.25), (0.37, 0.18)):
    d = int(dly * SR); music[d:, 0] += g * music[:-d, 1]; music[d:, 1] += g * music[:-d, 0]
fade = np.clip(t / 1.5, 0, 1) * np.clip((dur - t) / 2.0, 0, 1)
music *= fade[:, None]
sfx = np.zeros((n, 2))
def put(x, at, vol):
    a = int(at * SR); b = min(n, a + len(x))
    if a < n: sfx[a:b] += vol * (x[:b - a] if x.ndim == 2 else np.stack([x[:b - a]] * 2, 1))
for at in wh:   # вжух: шум с фильтром, нарастание и спад, начинается за 0.25 с до перебивки
    ln = int(0.6 * SR); tk = np.arange(ln) / SR; w = rng.standard_normal(ln)
    env = np.exp(-((tk - 0.25) / 0.12) ** 2)
    for k in range(1, ln): w[k] = 0.85 * w[k - 1] + 0.15 * w[k]
    put(w * env / np.abs(w).max(), at - 0.25, 0.45)
for at in hits:  # мягкий кинематографичный удар
    ln = int(1.4 * SR); tk = np.arange(ln) / SR
    x = np.sin(2 * np.pi * (55 + 60 * np.exp(-tk * 18)) * tk) * np.exp(-tk * 3.2)
    nz = rng.standard_normal(ln) * np.exp(-tk * 30) * 0.25
    put((x + nz) / 1.2, at, 0.55)
for at in shine:  # блеск: высокие колокольчики
    ln = int(1.5 * SR); tk = np.arange(ln) / SR
    x = sum(np.sin(2 * np.pi * fr * tk) * np.exp(-tk * dk) for fr, dk in ((2093, 3), (3136, 4), (4186, 5))) / 3
    put(x * np.clip(tk / 0.003, 0, 1), at, 0.18)
for name, data in (('media/music.wav', music), ('media/sfx.wav', sfx)):
    d = np.clip(data, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((d * 32767).astype(np.int16).tobytes()); w.close()
print('ok')
