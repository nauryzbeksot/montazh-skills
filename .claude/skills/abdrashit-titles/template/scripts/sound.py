# Музыка и звуки синтезом (ничего не скачивается). Времена берутся прямо из video.html:
#   - «фук» — мягкий тихий выдох воздуха на КАЖДОЕ ключевое слово (стили b, y, r, p, g, gy, i, ri);
#   - «шуух» — другой звук (ниже, с тёплым тоном) на начало И конец каждой перебивки (BR);
#   - музыка — очень тихий спокойный эмбиент (длинные аккорды + редкие ноты), приглушается под голос в mix.py.
# python3 scripts/sound.py      -> media/music.wav, media/sfx.wav
import re, wave, numpy as np
h = open('video.html', encoding='utf-8').read()
DUR = float(re.search(r'window\.DUR = ([\d.]+)', h).group(1))
KEY = sorted({float(t) for t, st in re.findall(r"', ([\d.]+), '(\w+)'\]", h) if st not in ('w', 't')})
BR = [(float(a), float(b)) for a, b in re.findall(r"\[([\d.]+), ([\d.]+), '\w+', \d+\]", h.split('BR.push(')[1].split(';')[0])] if 'BR.push(' in h else []
SR = 48000; n = int(DUR * SR); t = np.arange(n) / SR
rng = np.random.default_rng(3)
def lp(x, k):            # простой фильтр низких частот
    y = np.copy(x)
    for i in range(1, len(y)): y[i] = y[i - 1] + k * (y[i] - y[i - 1])
    return y
f = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- музыка: спокойный эмбиент ----------
music = np.zeros((n, 2))
prog = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 61]]   # Dm - Bb - Gm - A (тихо, задумчиво)
bar = 6.4
for i in range(int(DUR / bar) + 2):
    ch = prog[i % 4]; s0 = i * bar - 0.8
    seg = (t >= s0) & (t < s0 + bar + 1.6); tt = t[seg] - s0
    env = np.clip(tt / 1.6, 0, 1) * np.clip((bar + 1.6 - tt) / 1.6, 0, 1)
    for j, m in enumerate(ch):
        for d, pan in ((-0.002, 0.3), (0.002, 0.7)):
            tone = np.sin(2 * np.pi * f(m) * (1 + d) * tt + j) * (1 + 0.25 * np.sin(2 * np.pi * 0.2 * tt + j))
            music[seg, 0] += 0.05 * env * tone * (1 - pan); music[seg, 1] += 0.05 * env * tone * pan
    for k, m in enumerate((ch[3] + 12, ch[2] + 12)):     # две редкие мягкие ноты на аккорд
        a = int((s0 + 0.8 + k * bar / 2) * SR)
        if 0 <= a < n:
            ln = min(n - a, int(3.5 * SR)); tk = np.arange(ln) / SR
            nt = (np.sin(2 * np.pi * f(m) * tk) + 0.2 * np.sin(4 * np.pi * f(m) * tk)) * np.exp(-tk * 1.3) * np.clip(tk / 0.02, 0, 1)
            music[a:a + ln] += 0.05 * nt[:, None]
for dly, g in ((0.13, 0.4), (0.29, 0.3), (0.47, 0.22), (0.71, 0.15)):   # «зал»
    d = int(dly * SR); music[d:, 0] += g * music[:-d, 1]; music[d:, 1] += g * music[:-d, 0]
music *= (np.clip(t / 2.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1))[:, None]
music *= 0.5 / max(1e-6, np.abs(music).max())

# ---------- звуки ----------
sfx = np.zeros((n, 2))
def put(x, at, vol, pan=0.5):
    a = int(at * SR); x = x[:max(0, n - a)]
    if a < 0: x = x[-a:]; a = 0
    sfx[a:a + len(x), 0] += vol * x * (1 - pan) * 2 ** 0.5; sfx[a:a + len(x), 1] += vol * x * pan * 2 ** 0.5
def fuk():               # «фук»: короткий мягкий выдох воздуха, ~0.22 с
    ln = int(0.32 * SR); tk = np.arange(ln) / SR
    x = lp(rng.standard_normal(ln), 0.18) - lp(rng.standard_normal(ln), 0.02) * 0.5
    env = np.clip(tk / 0.03, 0, 1) * np.exp(-tk * 16)
    return x * env / (np.abs(x * env).max() + 1e-9)
def shuuh(rise):         # «шуух» перебивки: ниже, длиннее, с тёплым тоном (другой характер, чем «фук»)
    ln = int(0.7 * SR); tk = np.arange(ln) / SR
    x = lp(rng.standard_normal(ln), 0.05)
    env = np.exp(-((tk - 0.42) / 0.16) ** 2) if rise else np.exp(-((tk - 0.12) / 0.14) ** 2)
    tone = np.sin(2 * np.pi * (180 + (140 if rise else -60) * tk / 0.7) * tk) * 0.5
    y = (x / (np.abs(x).max() + 1e-9) + tone) * env
    return y / (np.abs(y).max() + 1e-9)
for k in KEY: put(fuk(), k - 0.03, 0.16, 0.5 + 0.12 * rng.uniform(-1, 1))
for a, b in BR:
    put(shuuh(True), a - 0.42, 0.22)       # пик звука ровно в момент входа перебивки
    put(shuuh(False), b - 0.12, 0.18)      # мягкий выдох на выходе
for name, data in (('media/music.wav', music), ('media/sfx.wav', sfx)):
    d = np.clip(data, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((d * 32767).astype(np.int16).tobytes()); w.close()
print('ключевых слов (фук):', len(KEY), '| перебивок (шуух вход+выход):', len(BR))
