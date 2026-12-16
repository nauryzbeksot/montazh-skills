# Подготовка исходника: python3 scripts/prep.py ИСХОДНИК.mp4 [КОНЕЦ_С]
# -> media/frames/%05d.jpg (1080x1920, 30 к/с), media/a.wav (для распознавания), media/voice.wav (звук 1:1),
#    печатает: число кадров и склейки (смены ракурса) — их вписать в NFR и CUTS в video.html
import sys, os, glob, subprocess, cv2, numpy as np
src = sys.argv[1]; end = ['-t', sys.argv[2]] if len(sys.argv) > 2 else []
os.makedirs('media/frames', exist_ok=True); [os.remove(f) for f in glob.glob('media/frames/*.jpg')]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *end, '-vf', 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1', '-q:v', '2', '-start_number', '0', 'media/frames/%05d.jpg'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *end, '-ac', '1', '-ar', '16000', 'media/a.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *end, '-vn', '-ar', '48000', '-ac', '2', 'media/voice.wav'], check=True)
fs = sorted(glob.glob('media/frames/*.jpg')); prev = None; cuts = [0]
for i, f in enumerate(fs):
    g = cv2.resize(cv2.imread(f, 0), (54, 96)).astype(float)
    if prev is not None and np.abs(g - prev).mean() > 12 and i / 30 - cuts[-1] > 0.5: cuts.append(round(i / 30, 2))
    prev = g
print('NFR =', len(fs)); print('CUTS =', cuts)
