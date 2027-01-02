"""python3 mix.py captions.json vo [bpm]  -> a.wav + lines.json
captions.json: list of on-screen lines, same order as vo/00.wav, 01.wav ... (from narrate.py).
Optional sfx.json: list of [seconds, "whoosh"|"pop"|"click"|"ding"|"clunk"] for your own moments."""
import sys,os,json,numpy as np,soundfile as sf
from scipy.signal import resample_poly
SR=44100;caps=json.load(open(sys.argv[1]));vo=sys.argv[2];bpm=float(sys.argv[3]) if len(sys.argv)>3 else 116
t=0;out=[];V=[]
for i,c in enumerate(caps):
    s,sr=sf.read(f"{vo}/{i:02d}.wav")
    if s.ndim>1:s=s.mean(1)
    if sr!=SR:s=resample_poly(s,SR,sr)
    last=i==len(caps)-1;d=len(s)/SR;b=.1+d+(.2 if i==0 else .22)+(1.4 if last else 0)
    V.append((t+.1,s));out.append(dict(text=c,start=t,voice=t+.1,dur=d,end=t+b));t+=b
N=int(t*SR)+1;T=np.arange(N)/SR;v=np.zeros(N);m=np.zeros(N);fx=np.zeros(N);rng=np.random.default_rng(1)
def put(a,at,s):
    i=max(0,int(at*SR));n=min(len(s),N-i)
    if n>0:a[i:i+n]+=s[:n]
for o,s in V:put(v,o,s)
beat=60/bpm;ch=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]];x=np.arange(int(.5*SR))/SR
for n in range(int(t/(beat/2))+1):
    f=440*2**((ch[(n//8)%4][[0,2,1,3][n%4]]+12-69)/12);put(m,n*beat/2,.16*(np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))*np.exp(-x*7))
    put(m,n*beat/2,.35*np.sin(2*np.pi*(48*x+6*(1-np.exp(-x*30))))*np.exp(-x*12) if n%2==0 else .04*rng.normal(size=len(x))*np.exp(-x*60))
def sfx(k):
    if k=="whoosh":
        n=int(.6*SR);return .5*np.convolve(rng.normal(size=n),np.ones(24)/24,'same')*np.hanning(n)
    if k=="pop":return .3*np.sin(2*np.pi*(300*x+900*x*x))*np.exp(-x*35)
    if k=="click":return .25*rng.normal(size=len(x))*np.exp(-x*220)
    if k=="ding":return .22*(np.sin(2*np.pi*1318*x)+.5*np.sin(2*np.pi*2637*x))*np.exp(-x*7)
    if k=="clunk":return .6*np.sin(2*np.pi*95*x)*np.exp(-x*22)+.15*rng.normal(size=len(x))*np.exp(-x*120)
    raise SystemExit("unknown sfx "+k)
for at,k in ([[max(0,o['start']-.2),"whoosh"] for o in out[1:]]+(json.load(open("sfx.json")) if os.path.exists("sfx.json") else [])):put(fx,at,sfx(k))
w=int(.25*SR);c=np.cumsum(np.r_[np.zeros(w),(np.abs(v)>.02).astype(float)]);env=np.clip((c[w:]-c[:-w])[:N]/w*2,0,1)
v/=np.abs(v).max();y=v+(.5*m*(1-.6*env)+.6*fx*(1-.4*env))*np.clip((t-T)/1.0,0,1);y*=.95/np.abs(y).max()
sf.write("a.wav",y,SR);json.dump(out,open("lines.json","w"),indent=1)
print(f"total {t:.1f} s");[print(i,f"{o['start']:.2f}-{o['end']:.2f}",o['text']) for i,o in enumerate(out)]
