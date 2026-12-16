// node render.cjs stills 1 4.5 10  -> frames_out/still_*.jpg   |  node render.cjs full -> out/titles.mp4 (без звука)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
(async () => {
  const [mode = 'stills', ...args] = process.argv.slice(2);
  const FPS = 30;
  fs.mkdirSync('frames_out', { recursive: true }); fs.mkdirSync('out', { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('Ошибка:', e.message));
  await p.goto('file://' + path.resolve('video.html') + (process.env.FULLTXT ? '?full' : ''));
  await p.evaluate(() => window.READY);
  const DUR = await p.evaluate(() => window.DUR);
  const shot = async (t, f) => { await p.evaluate(t => render(t), t); await p.screenshot({ path: f, type: 'jpeg', quality: 93 }); };
  if (mode === 'stills') { for (const t of args.map(Number)) await shot(t, `frames_out/still_${t}.jpg`); }
  else {
    const n = Math.round((args[0] ? +args[0] : DUR) * FPS);
    fs.readdirSync('frames_out').filter(f => f.startsWith('f')).forEach(f => fs.rmSync('frames_out/' + f));
    for (let i = 0; i < n; i++) { await shot(i / FPS, `frames_out/f${String(i).padStart(5, '0')}.jpg`); if (i % 60 === 0) process.stdout.write(`\r${Math.round(i / n * 100)}%`); }
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', 'frames_out/f%05d.jpg', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'out/titles.mp4']);
    console.log('\nготово: out/titles.mp4');
  }
  await b.close();
})();
