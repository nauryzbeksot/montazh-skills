# Подготовка ИИ-видео тура для сайта (как в Atlant Unique).
# Вход: готовый ИИ-ролик (Seedance 2.5, 720p, 24 fps, ~30 c). Выход: site\s0..s5.mp4 по 5 c, 60 fps.
# Зачем: 60 fps = плавно на медленной прокрутке; -g 4 -bf 0 = быстрый seek по колесу мыши;
# куски по 5 c, потому что Cloudflare Pages принимает файлы не больше 25 МБ.
param([string]$src = "tour_AI_final.mp4", [string]$site = ".\site")

$mid = "tour_60fps_hd.mp4"
# 1) 24 -> 60 fps (motion interpolation) + апскейл до 1080p + лёгкая резкость. Долго (10-15 мин).
ffmpeg -v error -y -i $src -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:search_param=32:vsbmc=1:scd=fdiff,scale=1920:1080:flags=lanczos,unsharp=5:5:0.7:5:5:0" -c:v libx264 -crf 8 -preset medium -pix_fmt yuv420p -an $mid

# 2) режем на 6 частей по 5 c; частые ключевые кадры для точной перемотки
for ($i = 0; $i -lt 6; $i++) {
  ffmpeg -v error -y -i $mid -ss ($i * 5) -t 5 -c:v libx264 -crf 16 -preset slow -tune film -g 4 -bf 0 -pix_fmt yuv420p -movflags +faststart -an "$site\s$i.mp4"
}
Get-ChildItem "$site\s?.mp4" | ForEach-Object { "{0} {1:N1} MB" -f $_.Name, ($_.Length / 1MB) }   # каждая < 25 МБ!

# 3) проверь кадры после интерполяции на искажения (лист кадров)
ffmpeg -v error -y -i $mid -vf "fps=1/2,scale=480:-1,tile=5x3" -frames:v 1 interp_check.jpg

# 4) превью-миниатюры для списка комнат: th\<id>.jpg (кадр на секунде начала сцены)
# ffmpeg -ss 9.9 -i $mid -frames:v 1 -vf scale=320:-1 "$site\th\kitchen.jpg"
