"""python3 prep.py transcribe [start end]  -> words.txt (word@seconds) + sheet.jpg
python3 prep.py clips [bw]              -> c/<name>/*.jpg + clips.js (colour by default)"""
import sys,json,subprocess,os,shutil
from concurrent.futures import ThreadPoolExecutor
ff=['ffmpeg','-nostdin','-v','error','-y']
def transcribe(a=None,b=None):
    import numpy as np
    from faster_whisper import WhisperModel
    cut=['-ss',a,'-t',str(float(b)-float(a))] if a else []; o=float(a or 0)
    # pass an array, not a path: PyAV may crash on files here
    x=np.frombuffer(subprocess.run(ff[:-1]+cut+['-i','raw.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=os.cpu_count()).transcribe(x,word_timestamps=True)
    with open('words.txt','w') as f:
        for g in s:
            l=' '.join(f'{w.word.strip()}@{w.start+o:.2f}' for w in g.words); print(l,flush=True); f.write(l+'\n')
    n=54; step=len(x)/16000/n
    subprocess.run(ff+cut+['-i','raw.mp4','-vf',f"fps=1/{step},scale=320:-1,drawtext=text='%{{pts\\:flt\\:{o}}}':fontcolor=yellow:fontsize=26:x=5:y=5,tile=6x9",'-frames:v','1','sheet.jpg'])
def clips(bw=False):
    C={k:v for k,v in json.load(open('clips.json')).items() if k!='_'}
    shutil.rmtree('c',ignore_errors=True)
    def one(kv):
        n,v=kv; os.makedirs('c/'+n)
        k,sat=(v['contrast']+.1,0) if bw else (v['contrast'],1.12)
        subprocess.run(ff+['-ss',str(v['start']),'-t',str(v['dur']),'-i',v.get('src','raw.mp4'),'-an','-vf',
         (v['crop']+',' if v.get('crop') else '')+f"setpts=(PTS-STARTPTS)*{v['out']/v['dur']},{'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if v.get('smooth') else 'fps=30'},hqdn3d=1.2:1.2:3:3,eq=contrast={k}:gamma={v['gamma']}:saturation={sat},scale=-2:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,unsharp=5:5:0.6:5:5:0,format=yuvj444p",
         '-q:v','1','-qmin','1',f'c/{n}/%03d.jpg'],stderr=subprocess.DEVNULL)
        f=sorted(os.listdir('c/'+n)); assert f,n
        w,h=map(int,subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',f'c/{n}/{f[0]}'],capture_output=True,text=True).stdout.strip().split(',')[:2])
        return n,(len(f),w/h)
    with ThreadPoolExecutor(3) as p: N=dict(p.map(one,C.items()))
    open('clips.js','w').write(f"const ASPECT={json.dumps({k:v[1] for k,v in N.items()})},N={json.dumps({k:v[0] for k,v in N.items()})},CX={json.dumps({k:v['cx'] for k,v in C.items()})};\n"); print(N)
if __name__=='__main__':
    if sys.argv[1]=='transcribe': transcribe(*sys.argv[2:4])
    else: clips('bw' in sys.argv)
