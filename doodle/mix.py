import json,numpy as np,soundfile as sf,sys
sys.argv=['x','none'];exec(open('ep.py').read().split("if __name__")[0])
R=44100;N=int(T*R);v,_=sf.read('voice.wav');v=v[:N];mus=np.zeros(N+R*3);fx=np.zeros(N+R*3);rng=np.random.default_rng(1)
tt=lambda d:np.arange(int(d*R))/R
def put(b,t,a,g=1):
    i=int(max(0,t)*R);b[i:i+len(a)]+=g*a[:max(0,len(b)-i)]
def pluck(f,d=.5):x=tt(d);return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)+.2*np.sin(6*np.pi*f*x))*np.exp(-x*7)*np.minimum(1,x*300)
def sweep(f0,f1,d,dec=8):x=tt(d);f=f0*(f1/f0)**(x/d);return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-x*dec)*np.minimum(1,x*400)
def noise(d,lo,hi):n=rng.normal(size=int(d*R));F=np.fft.rfft(n);q=np.fft.rfftfreq(len(n),1/R);F[(q<lo)|(q>hi)]=0;n=np.fft.irfft(F,len(n));return n/abs(n).max()
bt=60/132;ch=[(60,64,67,72),(67,71,74,79),(69,72,76,81),(65,69,72,77)];m=lambda n:440*2**((n-69)/12)
quiet=[(E[8]+.1,S[9]-.15)]
b=0
while b*bt/2<T:
    t=b*bt/2;c=ch[(b//8)%4]
    if not any(a<=t<e for a,e in quiet):
        put(mus,t,pluck(m(c[(0,2,1,3,2,1,3,2)[b%8]])),.16)
        if b%4==0:put(mus,t,pluck(m(c[0]-24),.6),.34);put(mus,t,sweep(120,45,.14,22),.5)
        if b%4==2:put(mus,t,noise(.07,1500,7000)*np.exp(-tt(.07)*50),.13);[put(mus,t,pluck(m(n),.25),.06) for n in c]
        if b%2:put(mus,t,noise(.03,7000,16000)*np.exp(-tt(.03)*110),.06)
    b+=1
pop=sweep(380,1100,.11,24);plop=sweep(700,180,.14,18);boing=np.sin(2*np.pi*np.cumsum(260+120*np.sin(2*np.pi*11*tt(.5))*np.exp(-tt(.5)*4)+160*tt(.5))/R)*np.exp(-tt(.5)*6)
ding=sum(np.sin(2*np.pi*f*tt(.9))*np.exp(-tt(.9)*5)*g for f,g in((1047,1),(1568,.6),(2093,.35)));wh=noise(.3,400,3500)*np.sin(np.pi*tt(.3)/.3)**2
for i,a,e in DRAW:
    x=tt(e-a);put(fx,a,noise(e-a,1800,6000)*(.55+.45*np.sin(2*np.pi*13*x))*np.minimum(1,np.minimum(x,(e-a)-x)*40+.01),.075)
put(fx,WK,boing,.3);put(fx,WK,wh,.25);put(fx,WK+.25,ding,.12)
for i,p in enumerate(PL):put(fx,p,plop*1,.42);put(fx,p+.42,sweep(240,110,.1,30),.3)
for i in range(len(CAS)):put(fx,STK+i*.062+.1,sweep(330*2**(i/14),620*2**(i/14),.08,30),.24)
put(fx,STK+1.25,ding,.2)
# record-scratch style stop + shock
x=tt(.28);put(fx,E[8]+.14,noise(.28,600,5000)*np.sin(2*np.pi*(9*x+20*x*x))*np.exp(-x*5),.3);put(fx,E[8]+.3,sweep(500,1500,.3,5),.16)
put(fx,S[9]-.12,boing,.25)
for i in range(50):put(fx,S[10]+i*.03+.3,sweep(260+(i*37)%160,140,.07,36),.13)
put(fx,S[10]+1.5,ding,.2)
r=S[12]+.55;x=tt(1.0);put(fx,r,noise(1.0,80,500)*np.minimum(1,x*5)*np.exp(-x*1.2),.22);put(fx,r+.62,sweep(900,250,.5,3),.12);put(fx,r+.95,ding,.17)
put(fx,E[13]-.95,pop,.35);put(fx,S[14]-.2,ding,.22)
for i,n in enumerate((60,64,67,72)):put(fx,S[14]-.2+i*.07,pluck(m(n+12)),.15)
put(fx,E[15]+.35,sweep(420,210,.5,3),.14);put(fx,E[15]+.6,ding,.16)
for a,f in SC[3:]:put(fx,a-.08,wh,.16)
mus,fx=mus[:N],fx[:N];e=np.convolve(abs(v),np.ones(4410)/4410,'same');duck=1-.55*np.clip(e/.05,0,1);duck=np.convolve(duck,np.ones(6000)/6000,'same')
f=np.ones(N);f[-int(.9*R):]=np.linspace(1,0,int(.9*R));o=(v*1.05+mus*.62*duck+fx*.8)*f;o*=.93/abs(o).max();sf.write('mix.wav',o,R)
