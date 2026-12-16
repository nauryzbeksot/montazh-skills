# Демо звуков в контексте ролика: каждый вариант — кусок out/titles.mp4 + голос + звук, крупный номер сверху.
# python3 scripts/sound_demo.py text|broll  -> sounds_demo/<тип>.mp4
import sys, subprocess, re, os
kind = sys.argv[1]
import pathlib
S = str(pathlib.Path(__file__).resolve().parents[3]) + '/'   # папка .claude/skills (скрипт запускать из копии внутри репозитория)
OPT = {
 'text': [S+'nurs-shym-trip/template/a/sfx_pro/pop.wav', S+'nurs-shym-trip/template/a/sfx_pro/tick.wav', S+'nurs-shym-trip/template/a/sfx_pro/click.wav',
          S+'nurs-shym-trip/template/a/sfx_pro/crunch1.wav', S+'clean-premium/template/a/sfx/ding.wav', S+'motion-graphic/template/a/sfx/swish.wav'],
 'broll': [S+'nurs-shym-trip/template/a/sfx_pro/whoosh.wav', S+'nurs-shym-trip/template/a/sfx_pro/wipe.wav', S+'nurs-shym-trip/template/a/sfx_pro/cin1.wav',
           S+'motion-graphic/template/a/sfx/whoosh.wav', S+'red-collage/template/a/sfx/suck.wav', S+'red-nurs-titles/template/a/usfx/flash.wav'],
}[kind]
# отрезок и моменты звука
if kind == 'text': a, b, hits = 19.0, 23.3, [19.84, 20.40, 22.56]
else: a, b, hits = 2.9, 7.0, [3.72, 6.25]
F = 'a/Montserrat-600.ttf'
title = 'МӘТІН ДЫБЫСЫ' if kind == 'text' else 'ПЕРЕБИВКА ДЫБЫСЫ'
segs = []
for i, snd in enumerate(OPT, 1):
    out = f'sounds_demo/{kind}_{i}.mp4'
    # пик звука ставим на момент: ищем пик в файле
    import wave, numpy as np
    tmp = 'sounds_demo/_s.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', snd, '-ac', '1', '-ar', '48000', tmp], check=True)
    w = wave.open(tmp); x = np.abs(np.frombuffer(w.readframes(w.getnframes()), np.int16)); pk = int(np.argmax(x)) / 48000
    inputs = ['-ss', str(a), '-t', str(b - a), '-i', 'out/titles.mp4', '-ss', str(a), '-t', str(b - a), '-i', 'media/voice.wav']
    flt = ['[1:a]volume=1[v]']; mix = ['[v]']
    for k, h in enumerate(hits):
        inputs += ['-i', snd]; d = max(0, int((h - a - pk) * 1000))
        flt.append(f'[{k+2}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22:TP=-6,adelay={d}:all=1[s{k}]'); mix.append(f'[s{k}]')
    flt.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first[a]')
    flt.append(f"[0:v]scale=720:1280,drawbox=x=0:y=60:w=720:h=170:color=black@0.6:t=fill,drawtext=fontfile={F}:text='{title}':fontsize=40:fontcolor=white:x=(w-tw)/2:y=80,drawtext=fontfile={F}:text='{i}':fontsize=100:fontcolor=0xfff1a8:x=(w-tw)/2:y=125[vv]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(flt), '-map', '[vv]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '24', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', out], check=True)
    segs.append(out)
open('sounds_demo/_l.txt', 'w').write(''.join(f"file '{os.path.basename(s)}'\n" for s in segs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'sounds_demo/_l.txt', '-c', 'copy', f'sounds_demo/{kind}.mp4'], check=True)
print('ok', f'sounds_demo/{kind}.mp4')
