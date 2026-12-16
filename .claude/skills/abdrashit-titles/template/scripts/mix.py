# Сборка: out/titles.mp4 (картинка) + голос 1:1 + музыка + звуки -> ИТОГ.mp4
#   python3 scripts/mix.py output/ИМЯ.mp4
import sys, subprocess
dst = sys.argv[1]
flt = ('[1:a]asplit=2[v][vk];[2:a]volume=0.22[m];[3:a]volume=1.0[s];'
       '[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];'   # музыка приглушается под голос
       '[v][md][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/titles.mp4', '-i', 'media/voice.wav', '-i', 'media/music.wav', '-i', 'media/sfx.wav',
                '-filter_complex', flt,
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', dst], check=True)
print('готово:', dst)
