# Распознавание по словам (казахский): media/a.wav -> media/words.json + печать фраз
import json, wave, numpy as np
from faster_whisper import WhisperModel
w = wave.open('media/a.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
segs, _ = m.transcribe(a, word_timestamps=True, language='kk', beam_size=5, vad_filter=True, condition_on_previous_text=False)
W = []
for s in segs:
    print(f'[{s.start:.2f}-{s.end:.2f}] {s.text}', flush=True)
    W += [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for x in s.words]
json.dump(W, open('media/words.json', 'w'), ensure_ascii=False)
print(' '.join(f'{w}@{s}' for w, s, e in W))
