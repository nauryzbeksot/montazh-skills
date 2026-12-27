# Видео-тур 1st by BI Luxe (питч для BI Group): 9:16, плавные проезды по фото, мягкие переходы, короткие подписи.
#   python -I tour.py [out.mp4] [still t]
import sys, glob, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos')
W, H, FPS = 1080, 1920, 30
FD = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts') + os.sep   # папка с Gotham Bold/Book (поменяй под себя)
FB = ImageFont.truetype(FD + 'Gotham Bold.ttf', 76); FS = ImageFont.truetype(FD + 'Gotham Book.ttf', 40); FH = ImageFont.truetype(FD + 'Gotham Bold.ttf', 104)
def P(prefix): return next(f for f in glob.glob(os.path.join(D, prefix + '*')) if os.path.getsize(f) > 20000)
# (файл, длительность, движение, подпись, подзаголовок)  движение: 'r' пан вправо, 'l' влево, 'in' наезд, 'out' отъезд
SHOTS = [('DJI_0167', 2.2, 'in', '1st by BI Luxe', 'Алматы · Әл-Фараби'),
         ('Ptichka', 1.4, 'r', '', ''), ('Lyuks_1_PTICA', 1.4, 'l', '', ''),
         ('C_09', 1.5, 'r', '', ''), ('C_023', 1.4, 'l', '', ''),
         ('2nd_C_07', 1.5, 'r', 'Жеке саябақ', ''), ('sp2_2', 1.3, 'l', '', ''),
         ('sp1_1', 1.4, 'r', 'Ашық аспан кинотеатры', ''), ('sp2_1', 1.4, 'l', 'Теннис корты', ''),
         ('MOP_LUXE_05', 1.3, 'in', 'Лобби', ''), ('MOP_LUXE_01', 1.2, 'r', '', ''), ('MOP_LUXE_06', 1.2, 'in', '', ''),
         ('MOP_LUXE_02', 1.1, 'l', '', ''), ('MOP_LUXE_04', 1.1, 'in', '', ''),
         ('02_RECEPTION', 1.2, 'r', 'Ресепшн', ''), ('09_COFFEE', 1.2, 'l', 'Кофейня', ''), ('11_CO_WORKING', 1.2, 'r', 'Коворкинг', ''),
         ('06_DAYCARE', 1.2, 'l', 'Балабақша', ''), ('3a_min', 1.2, 'r', 'Фитнес', ''), ('33_YOGA', 1.2, 'in', 'Йога', ''),
         ('miras_swimmingpool', 1.4, 'l', '25 метрлік бассейн', ''), ('2_7_1_1', 1.2, 'in', 'Кинозал', ''),
         ('Parking_Lux_1', 1.1, 'r', 'Паркинг', ''), ('S_11111', 2.6, 'out', '', '')]
XF = .3                                     # длина мягкого перехода
imgs = {}
def load(name):
    if name not in imgs:
        im = Image.open(P(name)).convert('RGB'); s = H * 1.12 / im.height     # с запасом под движение
        imgs[name] = np.asarray(im.resize((int(im.width * s), int(H * 1.12)), Image.LANCZOS)).astype(np.float32)
    return imgs[name]
ease = lambda x: x * x * (3 - 2 * x)
def shot_frame(i, u):
    name, d, mv, *_ = SHOTS[i]; a = load(name); h, w = a.shape[:2]
    u = min(1, max(0, u))
    if mv in ('r', 'l'):
        span = min(w - W, 900); x0 = (w - W) / 2 - span / 2 + span * (u if mv == 'r' else 1 - u)
        z = 1.0; cx, cy = x0 + W / 2, h / 2
    else:
        z = 1 + .08 * (u if mv == 'in' else 1 - u); cx, cy = w / 2, h / 2
    cw, ch = W / z, H / z
    x0, y0 = int(np.clip(cx - cw / 2, 0, w - cw)), int(np.clip(cy - ch / 2, 0, h - ch))
    crop = a[y0:y0 + int(ch), x0:x0 + int(cw)]
    if crop.shape[1] != W or crop.shape[0] != H:
        crop = np.asarray(Image.fromarray(crop.astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    return crop
starts = [0.0]
for s in SHOTS[:-1]: starts.append(starts[-1] + s[1])
DUR = starts[-1] + SHOTS[-1][1]
def text_layer(title, sub, big=False):
    im = Image.new('L', (W, 420)); dr = ImageDraw.Draw(im); f = FH if big else FB
    dr.text((W // 2, 60), title, font=f, fill=255, anchor='ma')
    if sub: dr.text((W // 2, 60 + f.size + 20), sub, font=FS, fill=255, anchor='ma')
    sh = im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .5))
    al = np.asarray(im).astype(np.float32)[..., None] / 255; sa = np.asarray(sh).astype(np.float32)[..., None] / 255
    return al, sa
TXT = {i: text_layer(s[3], s[4], i == 0) for i, s in enumerate(SHOTS) if s[3]}
END = text_layer('Claude-пен 1 сағатта', 'фотодан видео-тур')
def frame(t):
    i = max(k for k in range(len(SHOTS)) if starts[k] <= t)
    u = (t - starts[i]) / (SHOTS[i][1] + XF)
    a = shot_frame(i, u)
    if i + 1 < len(SHOTS) and t > starts[i + 1] - XF:                       # мягкий переход в следующий кадр
        k = ease((t - (starts[i + 1] - XF)) / XF); b = shot_frame(i + 1, (t - starts[i + 1] + XF) / (SHOTS[i + 1][1] + XF))
        a = a * (1 - k) + b * k
    if i > 0:
        pu = (t - starts[i]) / XF
    g = np.linspace(0, 1, H)[:, None, None]; a *= 1 - .45 * np.clip((g - .62) / .38, 0, 1) ** 1.5     # мягкое затемнение снизу под текст
    for j, (al, sa) in TXT.items():
        lt = t - starts[j]
        if -.05 < lt < SHOTS[j][1] - .1:
            k = ease(min(1, max(0, lt / .35))) * ease(min(1, max(0, (SHOTS[j][1] - .1 - lt) / .25)))
            y = 1330 if j else 1240; dy = int((1 - k) * 30); y += dy
            reg = a[y:y + 420]; reg[:] = reg * (1 - sa * k) ; reg[:] = reg * (1 - al * k) + 255 * al * k
    lt = t - starts[-1] - .6
    if lt > 0:
        al, sa = END; k = ease(min(1, lt / .4)); reg = a[1330:1750]; reg[:] = reg * (1 - sa * k); reg[:] = reg * (1 - al * k) + 255 * al * k
    return np.clip(a, 0, 255).astype(np.uint8)
if len(sys.argv) > 2 and sys.argv[2] == 'still':
    for t in sys.argv[3:]: Image.fromarray(frame(float(t))).save(f'still_{t}.jpg', quality=88)
    sys.exit()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'tour.mp4'
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); print('done', round(DUR, 1), 's')
