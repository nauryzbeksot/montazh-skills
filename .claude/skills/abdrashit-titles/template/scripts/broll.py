# Перебивки со стока Coverr (бесплатно, без ключа, можно в коммерции).
#   python3 scripts/broll.py search "praying hands" "mosque"      -> список роликов
#   python3 scripts/broll.py get СЛАГ ИМЯ НАЧАЛО_С ДЛИНА_С [ЦЕНТР_0..1]
#        -> скачивает 1080p в media/broll_src/, режет в 9:16 кадры media/b/ИМЯ/%05d.jpg (30 к/с), печатает число кадров
#   python3 scripts/broll.py sheet СЛАГ...                          -> media/broll_sheet.jpg (3 кадра каждого — посмотреть, что внутри)
import sys, os, re, subprocess, urllib.request
UA = {'User-Agent': 'Mozilla/5.0'}
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
cmd = sys.argv[1]
if cmd == 'search':
    for q in sys.argv[2:]:
        h = fetch('https://coverr.co/s?q=' + urllib.parse.quote_plus(q)).decode('utf-8', 'ignore')
        seen = []
        for s in re.findall(r'https://cdn\.coverr\.co/videos/([^/"]+)/360p\.mp4', h):
            if s not in seen and not re.search(r'premium|user-ai|coverr-temp', s): seen.append(s)
        print('==', q); [print('  ', s) for s in seen[:10]]
elif cmd == 'get':
    slug, name, ss, dur = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
    cx = sys.argv[6] if len(sys.argv) > 6 else '0.5'
    os.makedirs('media/broll_src', exist_ok=True); src = f'media/broll_src/{slug}.mp4'
    if not os.path.exists(src):
        for q in ('1080p', '720p'):
            try: open(src, 'wb').write(fetch(f'https://cdn.coverr.co/videos/{slug}/{q}.mp4')); break
            except Exception: pass
    d = f'media/b/{name}'; os.makedirs(d, exist_ok=True); [os.remove(f'{d}/{f}') for f in os.listdir(d)]
    vf = f'crop=ih*9/16:ih:(iw-ih*9/16)*{cx}:0,scale=1080:1920:flags=lanczos,fps=30'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', src, '-t', dur, '-vf', vf, '-q:v', '3', '-start_number', '0', f'{d}/%05d.jpg'], check=True)
    print(name, 'кадров:', len(os.listdir(d)))
elif cmd == 'sheet':
    import cv2, numpy as np
    rows = []
    os.makedirs('media/broll_src', exist_ok=True)
    for slug in sys.argv[2:]:
        src = f'media/broll_src/{slug}.mp4'
        if not os.path.exists(src): open(src, 'wb').write(fetch(f'https://cdn.coverr.co/videos/{slug}/1080p.mp4'))
        c = cv2.VideoCapture(src); n = c.get(7); row = []
        for k in (0.2, 0.5, 0.8):
            c.set(1, int(n * k)); ok, fr = c.read()
            fr = cv2.resize(fr, (320, 180)) if ok else np.zeros((180, 320, 3), np.uint8)
            cv2.putText(fr, slug[6:34], (5, 20), 0, 0.5, (0, 255, 255), 1); row.append(fr)
        rows.append(np.hstack(row))
    cv2.imwrite('media/broll_sheet.jpg', np.vstack(rows)); print('media/broll_sheet.jpg')
