# driving orchestral-style bed, synthesised here (no third-party music)
import numpy as np,json,subprocess
SR=48000;I=json.load(open('info.json'));D=I['dur'];n=int((D+1)*SR);r=np.random.default_rng(5);m=np.zeros(n)
hz=lambda k:440*2**((k-69)/12)
def add(x,t,g):
    p=int(max(0,t)*SR);x=x[:max(0,n-p)];m[p:p+len(x)]+=g*x
def lp(x,f):
    k=2*len(x);q=np.fft.rfftfreq(k,1/SR);return np.fft.irfft(np.fft.rfft(x,k)/np.sqrt(1+(q/f)**4),k)[:len(x)]
def saw(k,l,f):
    t=np.arange(int(l*SR))/SR;return lp(sum(((hz(k)*d*t+p)%1)*2-1 for d,p in((1,0),(1.004,.3),(.997,.6)))/3,f)
tl=np.arange(int(1.1*SR))/SR
taiko=np.sin(2*np.pi*(52*tl+9*(1-np.exp(-tl*22))))*np.exp(-tl*5)+.3*lp(r.standard_normal(len(tl)),900)*np.exp(-tl*30)
B=60/92;turn=I['seg'];o=np.cumsum([b-a for a,b in turn]);peak=float(o[5])  # drums grow until 'no such thing as chance'
ch=[[38,50,57,62,65],[34,46,53,58,62],[41,53,57,60,65],[36,48,55,60,64]]
nb=int(np.ceil(D/B))
for b in range(nb):
    t=b*B;c=ch[(b//4)%4];x=min(1,t/peak);quiet=peak<=t<peak+B*3
    if b%4==0:
        for k in c[1:]:
            s=saw(k,4*B+.6,500+1500*x);a=np.arange(len(s))/SR;s*=np.minimum(1,a/.35)*np.minimum(1,(4*B+.6-a)/.6);add(s,t,.10+.12*x)
    if not quiet:
        for q in range(4):
            s=saw(c[1] if q%2==0 else c[2],.2,500+1300*x);s*=np.exp(-np.arange(len(s))/SR*13);add(s,t+q*B/4,.22+.25*x)
        if t>5 and b%4 in(0,2):add(taiko,t,.35+.5*x)
        if t>12 and b%4==3:add(taiko,t+B/2,.3+.3*x);add(taiko,t+.75*B,.4)
l=2.2;t=np.arange(int(l*SR))/SR;add(lp(r.standard_normal(len(t)),4000)*(t/l)**3,peak-l,.35);add(taiko,peak,1.2)
E=np.exp(-np.arange(int(1.5*SR))/SR*4)*r.standard_normal(int(1.5*SR));L=n+len(E);w=np.fft.irfft(np.fft.rfft(m,L)*np.fft.rfft(E,L),L)[:n]
m=m/abs(m).max()+.35*w/abs(w).max();m/=abs(m).max()
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-b:a','256k','music.mp3'],input=m.astype(np.float32).tobytes())
