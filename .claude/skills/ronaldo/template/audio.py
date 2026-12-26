import numpy as np,json,subprocess,os
# own music: put music.mp3 next to this file, otherwise a soft piano bed is synthesised
SR=48000;I=json.load(open('info.json'));D=I['dur'];n=int(D*SR);rng=np.random.default_rng(3)
def load(p,*a):
    r=subprocess.run(['ffmpeg','-v','error',*a,'-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).copy()
R='voice.wav' if os.path.exists('voice.wav') else 'raw.mp4'  # voice.wav: cleaned voice, same timing
v=np.zeros(n);o=0.;fa=int(.012*SR)
for a,b,*h in I['seg']:   # optional third value: pause after the piece
    x=load(R,'-ss',str(a),'-t',str(b-a));x[:fa]*=np.linspace(0,1,fa);x[-fa:]*=np.linspace(1,0,fa)
    p=int(o*SR);x=x[:n-p];v[p:p+len(x)]+=x;o+=b-a+sum(h)
v*=.89/abs(v).max()
S='sfx/'
fx=np.zeros(n)
def put(x,t,g):
    p=max(0,int(t*SR));x=x[:n-p];fx[p:p+len(x)]+=x*g
nm=lambda x:x/abs(x).max()
wh,pp,th=[nm(load(S+f)) for f in('whoosh.wav','pop.wav','thud.wav')]
pk=np.argmax(np.convolve(abs(wh),np.ones(2400),'same'))/SR
for t,b in I['scenes'][1:]:
    if b!='n':put(wh,t-pk,.08)
for t in I['swipes']:put(wh,t+.05-pk,.05)
for t,w in I['kw']:put(pp,t,.09)
put(th,I['kw'][-1][0],.28);[put(th,t,.22) for t,b in I['scenes'] if b=='w']
for t,d in I['dr']:   # pencil: band-passed noise with stroke wobble
    m=int(d*SR);x=rng.standard_normal(m);X=np.fft.rfft(x);f=np.fft.rfftfreq(m,1/SR);X*=np.exp(-((np.log(f+1)-np.log(3800))/.45)**2)
    x=nm(np.fft.irfft(X,m));tt=np.arange(m)/SR;put(x*(.55+.45*np.sin(2*np.pi*11*tt))*np.minimum(1,(d-tt)/.08)*np.minimum(1,tt/.02),t,.10)
# original music bed: soft piano arpeggio + pad, Am F C G -> C
bar=D/8.0;mu=np.zeros(n+SR*4);hz=lambda m:440*2**((m-69)/12)
def note(m,t,l,g,pad=False):
    k=int(l*SR);tt=np.arange(k)/SR;f=hz(m);x=0
    if pad:
        for h,a in((1,1),(2,.25),(3,.08)):
            for dt in(-.6,.6):x=x+a*np.sin(2*np.pi*(f*h+dt)*tt+h)
        x*=np.minimum(1,tt/.7)*np.minimum(1,(l-tt)/.7)
    else:
        for h,a in((1,1),(2,.4),(3,.16),(4,.07)):x=x+a*np.sin(2*np.pi*f*h*tt)*np.exp(-tt*(1.6+h*.9))
        x*=np.minimum(1,tt/.006)*np.minimum(1,(l-tt)/.1)
    p=int(t*SR);mu[p:p+k]+=(g*x)[:len(mu)-p]
Q=[[57,60,64],[53,57,60],[48,55,64],[55,59,62],[57,60,64],[53,57,60],[55,59,62],[48,55,64]]
for b,c in enumerate(Q):
    t0=b*bar
    for m in c:note(m,t0,bar+.5,.10,True)
    note(c[0]-12,t0,bar,.35)
    if b<7:
        for q,m in enumerate([c[0],c[1],c[2],c[1]+12,c[2],c[1],c[2],c[0]+12]):note(m+12,t0+q*bar/8,1.6,.20)
    else:
        for q,m in enumerate(c+[72]):note(m+12,t0+q*.09,2.8,.22)
ir=rng.standard_normal(int(1.8*SR))*np.exp(-np.arange(int(1.8*SR))/SR*3.2);L=len(mu)+len(ir)
wet=np.fft.irfft(np.fft.rfft(mu,L)*np.fft.rfft(ir,L),L)[:len(mu)]
mu=(nm(mu)+.45*nm(wet))[:n];mu=nm(mu)
if os.path.exists('music.mp3'):
    x=load('music.mp3')[:n];mu=np.zeros(n);mu[:len(x)]=nm(x)
e=np.sqrt(np.convolve(v**2,np.ones(12000)/12000,'same'));duck=1-.4*np.minimum(1,e/.08)
tt=np.arange(n)/SR;mu*=duck*np.minimum(1,tt/.4)*np.clip((D-tt)/.8,0,1)*.15
mix=v+fx+mu
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('voice/music/fx dB',db(v),db(mu),db(fx))
mix.astype(np.float32).tofile('mix.raw')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','mix.raw','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-ac','2','mix.wav'])
