import math,json,re,sys,subprocess,numpy as np,skia
W,H,FPS=1080,1920,30
INK='#2b1b52';D=json.load(open('t.json'));L=D['L'];T=D['T'];FT=skia.Typeface.MakeFromFile('fredoka.ttf')
S=[l['t0'] for l in L];E=[l['t0']+l['dur'] for l in L]
cl=lambda v,a=0.,b=1.:max(a,min(b,v))
lerp=lambda a,b,k:a+(b-a)*k
eo=lambda k:1-(1-cl(k))**3
def eio(k):k=cl(k);return 4*k**3 if k<.5 else 1-(-2*k+2)**3/2
def eb(k,s=2.2):k=cl(k)-1;return k*k*((s+1)*k+s)+1
def col(h,a=1.):h=h.lstrip('#');return skia.Color(int(h[:2],16),int(h[2:4],16),int(h[4:6],16),int(255*cl(a)))
def P(c,a=1.,st=0,blur=0):
    p=skia.Paint(AntiAlias=True,Color=col(c,a))
    if st:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(st);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return p
def path(d):
    tk=re.findall(r'[MCLQZ]|-?[\d.]+',d);p=skia.Path();i=0;cmd=None
    while i<len(tk):
        if tk[i].isalpha():cmd=tk[i];i+=1
        if cmd=='Z':p.close();continue
        n={'M':2,'L':2,'Q':4,'C':6}[cmd];a=list(map(float,tk[i:i+n]));i+=n
        {'M':p.moveTo,'L':p.lineTo,'Q':p.quadTo,'C':p.cubicTo}[cmd](*a)
        if cmd=='M':cmd='L'
    return p
def fs(c,p,f,st=15):c.drawPath(p,P(f));c.drawPath(p,P(INK,st=st))
def ov(x,y,rx,ry):return skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)
def el(c,x,y,rx,ry,f,st=0):
    c.drawOval(ov(x,y,rx,ry),P(f))
    if st:c.drawOval(ov(x,y,rx,ry),P(INK,st=st))
# ---------- audio-driven mouths
import soundfile as sf
V,sr=sf.read('voice.wav');env=np.array([np.sqrt(np.mean(V[int(i/FPS*sr):int((i+1)/FPS*sr)+1]**2)+1e-9) for i in range(int(T*FPS)+2)]);env/=np.percentile(env,97)
def mouth(t,who):
    for l in L:
        if l['who']==who and l['t0']-.02<=t<=l['t0']+l['dur']+.05:return cl(env[int(t*FPS)]*1.1)
    return 0
blink=lambda t,o=0:1. if (t+o)%2.9<.12 else 0
# ---------- Snoot
sE1=path('M178 176 C120 92 74 110 84 176 C92 228 140 250 176 240Z');sI1=path('M150 190 C122 146 104 150 110 182 C116 208 136 216 152 214Z')
sE2=path('M312 128 C316 40 372 26 398 84 C416 130 388 176 350 190Z');sI2=path('M334 136 C342 84 366 76 378 104 C386 130 370 150 352 158Z')
sH=path('M96 300 C84 190 176 116 282 126 C372 134 428 196 440 272 C448 322 470 352 508 372 C538 388 540 430 508 442 C440 466 368 440 330 404 C300 430 262 446 220 442 C150 434 104 380 96 300Z')
sT=path('M220 130 C206 88 226 62 246 72 C246 50 282 44 282 74 C304 66 314 94 290 126')
sC1=path('M494 366 C534 380 548 424 512 446 L560 470 C584 448 578 406 548 390Z');sC2=path('M558 398 L610 462 L562 468 C578 448 576 416 558 398Z')
def snoot(c,x,y,s,t,look=(.4,.3),shock=0,body=True,rot=0,arms=0,sad=0,sq=0):
    """x,y = feet centre if body else crayon tip"""
    c.save();c.translate(x,y)
    if body:
        b=math.sin(t*5.2)*.012+sq;c.scale(s*(1-b),s*(1+b));c.rotate(rot);c.translate(-235,-668)
        c.drawOval(ov(235,668,170,22),P('#000000',.16))
        for fx in(180,290):el(c,fx,640,46,26,'#5f43d6',13)
        for sgn,ax in((-1,125),(1,345)):   # arms
            a=arms;p=skia.Path();p.moveTo(ax,520);p.quadTo(ax+sgn*60,lerp(560,500,a),ax+sgn*lerp(50,95,a),lerp(600,420,a));c.drawPath(p,P(INK,st=54));c.drawPath(p,P('#7a5cf0',st=28))
        el(c,235,530,125,118,'#7a5cf0',14);el(c,235,550,78,78,'#b9a7ff')
    else:c.scale(s,s);c.rotate(rot);c.translate(-608,-462)
    fl=math.sin(t*3.1)*3+(8*shock*math.sin(t*40))
    for p_,f,i in((sE1,'#7a5cf0',sI1),(sE2,'#7a5cf0',sI2)):
        c.save();c.rotate(fl,240,200);fs(c,p_,f);c.drawPath(i,P('#ffb3c7'));c.restore()
    fs(c,sT,'#ff6b57');fs(c,sH,'#7a5cf0');fs(c,sC1,'#ff6b57',13);fs(c,sC2,'#ff6b57',13)
    c.drawPath(path('M130 330 C140 390 180 418 226 424 C200 400 160 380 130 330Z'),P('#6446dd',.5))
    bl=blink(t,.6);k=1+.28*shock
    for ex,ey,rx,ry,pr in((226,252,50,56,28),(344,238,45,52,26)):
        if bl and shock<.5:c.drawPath(path(f'M{ex-rx} {ey} Q{ex} {ey+26} {ex+rx} {ey}'),P(INK,st=13));continue
        el(c,ex,ey,rx*k,ry*k,'#ffffff',12);r=pr*(1-.5*shock);px,py=ex+look[0]*(rx-r)*.9,ey+look[1]*(ry-r)*.9
        el(c,px,py,r,r,INK);el(c,px+r*.35,py-r*.4,r*.36,r*.36,'#ffffff')
        if sad:c.drawPath(path(f'M{ex-rx} {ey-ry-8-10*(1 if ex<280 else -1)*-1} L{ex+rx} {ey-ry-8+10*(1 if ex<280 else -1)*-1}'),P(INK,st=12))
    el(c,168,336,30,19,'#ff8fab')
    m=max(mouth(t,'S'),shock*.75)
    if m>.12:
        h=10+44*m;w=40+10*m-18*shock;r=ov(281,378,w,h*.72);c.drawOval(r,P('#6b1236'));c.save();c.clipPath(skia.Path().addOval(r) if False else ovp(r),True);el(c,281,378+h*.55,w*.7,h*.4,'#ff7d8f');c.restore();c.drawOval(r,P(INK,st=11))
    elif sad:c.drawPath(path('M238 392 Q258 372 281 386 Q304 398 324 378'),P(INK,st=13))
    else:c.drawPath(path('M232 366 C262 398 306 390 330 364'),P(INK,st=13))
    c.restore()
def ovp(r):
    p=skia.PathBuilder() if hasattr(skia,'PathBuilder') else skia.Path();p.addOval(r);return p.detach() if hasattr(p,'detach') else p
# ---------- wombat (ground at y=245)
wB=path('M-270 40 C-282 -130 -172 -215 0 -215 C172 -215 287 -125 270 45 C262 165 160 205 0 205 C-160 205 -262 165 -270 40Z')
wEa=path('M-196 -142 C-246 -226 -200 -282 -142 -264 C-108 -252 -94 -226 -92 -196');wEb=path('M196 -142 C246 -226 200 -282 142 -264 C108 -252 94 -226 92 -196')
wN=path('M-70 -22 C-70 -62 -36 -70 0 -70 C36 -70 70 -62 70 -22 C70 14 32 32 0 32 C-32 32 -70 14 -70 -22Z')
def leg(x):return path(f'M{x-42} 182 C{x-46} 214 {x-44} 246 {x-22} 248 C{x-8} 250 {x+8} 250 {x+22} 248 C{x+44} 246 {x+46} 214 {x+42} 182')
wL=[leg(x) for x in(-178,-66,66,178)]
wY=[path(f'M{x-20} -104 C{x-20} -128 {x+20} -128 {x+20} -104 C{x+20} -80 {x-20} -80 {x-20} -104Z') for x in(-112,112)]
ORDER=[wB,wEa,wEb,wN]+wY+wL
def partial(p,k):
    m=skia.PathMeasure(p,False);n=m.getLength()
    q=skia.PathBuilder() if hasattr(skia,'PathBuilder') else skia.Path()
    try:m.getSegment(0,n*cl(k),q,True)
    except TypeError:
        q=skia.Path();m.getSegment(0,n*cl(k),q,True)
    pos=m.getPosTan(n*cl(k))
    pos=pos[0] if isinstance(pos,tuple) else pos
    return (q.detach() if hasattr(q,'detach') else q),pos
def wombat(c,x,y,s,t,alive=1.,back=0,sq=0,lid=.0,look=(0,0),tint='#b98a62',rot=0,step=0,happy=0,o=1.3,mute=0):
    c.save();c.translate(x,y);b=math.sin(t*4.3+1)*.012+sq;c.scale(s*(1-b),s*(1+b));c.rotate(rot);c.translate(0,-248)
    c.drawOval(ov(0,248,250,26),P('#000000',.16))
    for i,p in enumerate(wL):
        c.save();c.translate(0,-abs(math.sin(step*math.pi+i*1.57))*26 if step else 0);fs(c,p,'#9c7049',14);c.restore()
    for p in(wEa,wEb):
        fs(c,p,tint,14)
    if not back:
        el(c,-152,-216,24,26,'#f0b6a6');el(c,152,-216,24,26,'#f0b6a6')
    c.drawPath(wB,P(tint))
    c.save();c.clipPath(wB,True);el(c,0,180,210,120,'#d9b48a')
    c.restore();c.drawPath(wB,P(INK,st=15))
    for dx in(-30,0,30):c.drawPath(path(f'M{dx} -208 L{dx*1.25} -180'),P(INK,st=10))
    if back:
        el(c,0,110,30,24,'#d9b48a',12)   # little tail
    else:
        for ex in(-112,112):
            if blink(t,o):c.drawPath(path(f'M{ex-24} -100 Q{ex} -88 {ex+24} -100'),P(INK,st=11));continue
            el(c,ex,-104,30,32,'#ffffff',10);el(c,ex+look[0]*10,-102+look[1]*10,18,19,INK);el(c,ex+look[0]*10+6,-110+look[1]*10,6,6,'#ffffff')
            if lid:
                c.save();c.clipRect(skia.Rect.MakeLTRB(ex-40,-145,ex+40,-104-32+64*lid),skia.ClipOp.kIntersect,True);el(c,ex,-104,30,32,tint,10);c.restore();c.drawLine(ex-29,-136+64*lid,ex+29,-136+64*lid,P(INK,st=10))
        fs(c,wN,'#5b3346',13);el(c,-22,-46,18,9,'#a9778c')
        el(c,-176,-36,28,18,'#f09a86');el(c,176,-36,28,18,'#f09a86')
        m=0 if mute else mouth(t,'W')
        if m>.12:
            r=ov(0,82,46+8*m,8+34*m);c.drawOval(r,P('#5a1230'));c.save();c.clipPath(ovp(r),True);el(c,0,82+30*m,34,20,'#ff7d8f');c.restore();c.drawOval(r,P(INK,st=11))
        elif lid:c.drawPath(path('M-34 78 L34 78'),P(INK,st=12))
        else:c.drawPath(path('M-46 66 Q0 104 46 66'),P(INK,st=12))
    c.restore()
def cube(c,x,y,s=46,rot=0,a=1.):
    """x,y bottom centre"""
    c.save();c.translate(x,y-s);c.rotate(rot);d=s*.5;w=s
    top=path(f'M{-w} {-w} L{-w+d} {-w-d} L{w+d} {-w-d} L{w} {-w}Z');side=path(f'M{w} {-w} L{w+d} {-w-d} L{w+d} {w-d} L{w} {w}Z')
    for p,f in((top,'#a8743f'),(side,'#6d4320')):fs(c,p,f,9)
    r=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w,-w,w,w),9,9);c.drawRRect(r,P('#8a5a2e'));c.drawRRect(r,P(INK,st=9))
    c.drawPath(path(f'M{-w*.55} {-w*.3} L{-w*.1} {-w*.4} M{w*.1} {w*.35} L{w*.5} {w*.25}'),P('#6d4320',st=6));c.restore()
# castle: base at ground
CAS=[(i*96-192,0) for i in range(5)]+[(-192,1),(-96,1),(96,1),(192,1),(-192,2),(0,1),(192,2),(-96,2),(96,2),(0,2),(-192,3),(192,3),(0,3)]
def castle(c,x,y,n,t,t0=None,gap=.09):
    for i,(dx,r) in enumerate(CAS):
        if t0 is not None:
            k=(t-t0-i*gap)/.16
            if k<=0:continue
            yy=-260*(1-eo(k))
        else:yy=0
        if i<n:cube(c,x+dx,y-r*94+yy,46)
    if t0 is None or t>t0+len(CAS)*gap+.1:
        k=1 if t0 is None else eb((t-t0-len(CAS)*gap-.1)/.3)
        c.save();c.translate(x+10,y-4*94-20);c.scale(k,k);c.drawLine(0,0,0,-110,P(INK,st=11));w=math.sin(t*6)*8
        fs(c,path(f'M0 -110 Q40 {-120+w} 88 -82 Q44 {-70+w} 0 -52Z'),'#ff6b57',10);c.restore()
def stink(c,x,y,t,a=1.):
    for i,dx in enumerate((-150,0,150)):
        ph=(t*.7+i*.37)%1;p=skia.PathBuilder() if hasattr(skia,'PathBuilder') else skia.Path();y0=y-ph*90
        p.moveTo(x+dx,y0);p.cubicTo(x+dx+36,y0-36,x+dx-36,y0-74,x+dx,y0-112);p=p.detach() if hasattr(p,'detach') else p
        c.drawPath(p,P('#7fae3a',a*math.sin(ph*math.pi),st=14))
def fly(c,t,x,y,o):
    fx=x+math.sin(t*3.1+o)*190+math.sin(t*9+o*2)*26;fy=y+math.cos(t*4.3+o*1.7)*90
    f=abs(math.sin(t*60+o));el(c,fx-9,fy-12,11,5+9*f,'#ffffff',4);el(c,fx+9,fy-12,11,5+9*f,'#ffffff',4);el(c,fx,fy,13,10,INK)
# ---------- worlds
G=1400
def paper(c):
    c.drawColor(col('#fff6df'))
    for yy in range(0,H+80,80):c.drawLine(0,yy,W,yy,P('#bfe0f2',.55,st=4))
    c.drawLine(110,0,110,H,P('#ff9d9d',.5,st=5))
def world(c,t,px=0,night=0):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(0,1400)],[col('#58c7f3'),col('#c9f1ff')])))
    for a in range(12):
        an=math.radians(a*30+t*6);r=128+10*math.sin(t*3+a);c.drawLine(910+math.cos(an)*r,640+math.sin(an)*r,910+math.cos(an)*(r+36),640+math.sin(an)*(r+36),P('#ffb800',st=15))
    el(c,910,640,98,98,'#ffd23f',13)
    for cx,cy,s,v in((170,640,1,11),(640,760,.72,17)):
        x=(cx+t*v+200)%1480-200
        for dx,dy,r in((-70,10,50),(0,-22,70),(74,8,54)):el(c,x+dx*s,cy+dy*s,r*s,r*s*.82,'#ffffff')
    c.drawPath(path(f'M-60 {G-110} C200 {G-330} 420 {G-250} 620 {G-130} C800 {G-290} 1000 {G-260} 1160 {G-120} L1160 1920 L-60 1920Z'),P('#9fdc6a'))
    c.drawPath(path(f'M-60 {G-50} C300 {G-96} 760 {G-96} 1160 {G-46} L1160 2000 L-60 2000Z'),P('#6cc24a'));c.drawPath(path(f'M-60 {G-50} C300 {G-96} 760 {G-96} 1160 {G-46}'),P(INK,st=13))
    for i in range(16):
        x=(i*173+40)%1120-20;y=G+80+(i*97)%420;c.drawPath(path(f'M{x-16} {y} L{x-8} {y-30} L{x} {y} L{x+9} {y-34} L{x+18} {y}'),P('#3f9a35',st=9))
    for i,(x,y) in enumerate(((90,1620),(960,1560),(520,1710),(760,1800))):
        f=('#ff6b57','#ffffff','#ffd23f','#ff8fab')[i]
        for a in range(5):el(c,x+18*math.cos(a*1.257+.3),y+18*math.sin(a*1.257+.3),12,12,f)
        el(c,x,y,9,9,'#ffb800' if f!='#ffd23f' else '#ff6b57')
# ---------- text
def font(s):return skia.Font(FT,s)
def txt(c,s,x,y,z,f='#ffffff',st=18,a=1.,sc=INK):
    F=font(z);w=F.measureText(s)
    if st:c.drawString(s,x-w/2,y,F,P(sc,a,st=st))
    c.drawString(s,x-w/2,y,F,P(f,a))
def caption(c,t):
    for i,l in enumerate(L):
        end=min(l['t0']+l['dur']+.55,S[i+1]-.04 if i+1<len(L) else 99)
        if not((0 if i==0 else l['t0']-.06)<=t<end):continue
        z=92;F=font(z);ws=l['cap'].split();tot=sum(len(w)+1 for w in ws);st=[];ac=0
        for w in ws:st.append(l['t0']+l['dur']*ac/tot);ac+=len(w)+1
        lines=[];cur=[]
        for j,w in enumerate(ws):
            if cur and F.measureText(' '.join(ws[q] for q in cur+[j]))>900:lines.append(cur);cur=[j]
            else:cur.append(j)
        lines.append(cur);y=400-(len(lines)-1)*54;hl='#ffd23f' if l['who']=='S' else '#ffb07a'
        for ln in lines:
            x=W/2-F.measureText(' '.join(ws[j] for j in ln))/2
            for j in ln:
                ww=F.measureText(ws[j]);k=1 if i==0 and j<4 else (t-st[j]+.07)/.16
                if k>0:
                    nx=st[j+1] if j+1<len(ws) else 99;c.save();c.translate(x+ww/2,y-30);s=lerp(.5,1,eb(k));c.scale(s,s)
                    txt(c,ws[j],0,30,z,hl if st[j]<=t<nx else '#ffffff',24,cl(k*2));c.restore()
                x+=ww+F.measureText(' ')
            y+=110
def cam(c,x,y,z):c.translate(W/2,H/2+60);c.scale(z,z);c.translate(-x,-y)
def burst(c,x,y,k,n=12,r0=120,r1=330,f='#ffd23f'):
    if 0<k<1:
        for i in range(n):
            a=i*2*math.pi/n+.2;r=lerp(r0,r1,eo(k));c.drawLine(x+math.cos(a)*r,y+math.sin(a)*r,x+math.cos(a)*(r+60*(1-k)),y+math.sin(a)*(r+60*(1-k)),P(f,1-k*.5,st=20))
# timeline marks
DS=S[1]-.25;WK=E[5]+.1
STK=E[7]+.15
DRAW=[]   # (path, start, end)
def mk():
    a=S[1]+ (E[1]-S[1])*.42
    DRAW.append((0,a,E[1]+.45))
    m=(S[2]+E[2])/2;DRAW.extend([(1,S[2]-.1,m+.05),(2,m+.15,E[2]+.2)])
    DRAW.append((3,S[3]-.1,E[3]-.05));DRAW.extend([(4,E[3]+.05,E[3]+.22),(5,E[3]+.3,E[3]+.47)])
    q=(E[4]-S[4]+.25)/4
    for i in range(4):DRAW.append((6+i,S[4]-.05+i*q,S[4]-.05+i*q+q*.8))
mk()
WX,WY,WS=600,1400,1.18
def w2s(p):return WX+p.x()*WS,WY+(p.y()-248)*WS
def sceneA(c,t):
    c.save();z=lerp(1.05,1.0,eo(t/1.6));cam(c,540,1040,z);world(c,t);castle(c,755,G+10,99,t)
    snoot(c,262,G+60,.92,t,look=(.8,0),arms=1,rot=math.sin(t*6)*3)
    for i in range(5):
        k=(t*.9+i*.21)%1;x,y=(560,860,950,600,760)[i],(930,880,1120,1180,800)[i];s=math.sin(k*math.pi)*26
        c.drawPath(path(f'M{x} {y-s} L{x+s*.25} {y-s*.25} L{x+s} {y} L{x+s*.25} {y+s*.25} L{x} {y+s} L{x-s*.25} {y+s*.25} L{x-s} {y} L{x-s*.25} {y-s*.25}Z'),P('#ffffff'))
    c.restore()
def sceneB(c,t):
    c.save();paper(c);tip=None;last=None
    for idx,a,b in DRAW:
        if t<a:break
        k=eio((t-a)/(b-a))*.3+.7*cl((t-a)/(b-a));q,pos=partial(ORDER[idx],k)
        c.save();c.translate(WX,WY);c.scale(WS,WS);c.translate(0,-248)
        if idx in(4,5,3) and k>=1:c.drawPath(ORDER[idx],P(INK if idx!=3 else '#ff6b57'))
        c.drawPath(q,P('#ff6b57',st=17));c.restore();last=(w2s(pos),b)
    nxt=next((d for d in DRAW if d[1]>t),None)
    start=skia.PathMeasure(ORDER[0],False).getPosTan(0)
    fp=lambda i:w2s((lambda r:r[0] if isinstance(r,tuple) else r)(skia.PathMeasure(ORDER[i],False).getPosTan(0)))
    if last is None:k=eio((t-DS)/(DRAW[0][1]-DS));p0=(-120,900);p1=fp(0);tip=(lerp(p0[0],p1[0],k),lerp(p0[1],p1[1],k))
    elif t<last[1] or nxt is None:
        tip=last[0]
        if nxt is None and t>last[1]:
            k=eio((t-last[1])/.45);tip=(lerp(tip[0],330,k),lerp(tip[1],930,k))
    else:
        k=eio((t-last[1])/max(.01,nxt[1]-last[1]));p1=fp(nxt[0]);tip=(lerp(last[0][0],p1[0],k),lerp(last[0][1],p1[1],k)-60*math.sin(k*math.pi))
    drawing=any(a<=t<=b for _,a,b in DRAW)
    snoot(c,tip[0],tip[1],.56,t,look=(.9,.8),body=False,rot=math.sin(t*(26 if drawing else 4))*(3 if drawing else 2))
    c.restore()
def plops():
    n=6;a=E[6]+.45;return [a+i*.19 for i in range(n)]
PL=plops()
PX=[(330,G+70),(430,G+120),(250,G+150),(520,G+70),(370,G+190),(190,G+80)]
def sceneC(c,t):
    wake=WK;k=eio((t-wake)/.5)
    c.save()
    if t<wake+.5:
        sceneB(c,t)
        c.clipPath(ovp(ov(WX,WY-250,1500*k+1,1500*k+1)),True)
    z=1+.05*eio((t-wake)/2);cam(c,540,1020,z);world(c,t)
    TB=E[6]+.12;turned=t>TB+.12 and t<STK
    sq=.16*math.sin((t-wake)*16)*math.exp(-(t-wake)*4)
    flip=abs(1-2*cl((t-TB)/.24)) if t<TB+.24 else 1
    wx=lerp(WX,700,eio((t-TB)/.3))
    if t<STK:
        for p in PL:
            if p<t<p+.25:sq+=-.07*math.sin((t-p)/.25*math.pi)
    c.save();c.translate(wx,0);c.scale(max(.06,flip),1);wombat(c,0,WY+20,WS*lerp(1,.92,eio((t-TB)/.3)),t,back=turned,sq=sq,look=(-.5,0));c.restore()
    burst(c,WX,WY-250,(t-wake)/.5)
    for (x,y),p in zip(PX,PL):
        k=(t-p)/.42
        if k>0:
            kk=cl(k);xx=lerp(wx-60,x,kk);yy=lerp(WY-130,y,kk)-210*math.sin(kk*math.pi)*(1 if k<1 else 0);b=0
            cube(c,xx,yy,lerp(18,46,kk),rot=(1-kk)*-200)
    # snoot peeks in
    sk=eb((t-E[6]-.95)/.5,1.3);snoot(c,lerp(-260,190,sk) if t>E[6]+.9 else -400,G+300,.8,t,look=(.9,.5),arms=.3)
    c.restore()
def sceneD(c,t):   # free blocks -> building
    c.save();z=lerp(1.0,1.07,eio((t-S[7])/3));cam(c,540,1040,z);world(c,t)
    b=t-STK
    if b<0:
        for x,y in PX:cube(c,x+330,y-20,46)
    castle(c,735,G+20,99,t,STK,.062)
    sh=eio((t-STK)/.3);snoot(c,lerp(220,235,sh),G+110,.95,t,look=(.9,-.3 if b>0 else .8),arms=1 if b<0 else abs(math.sin(t*14)),rot=math.sin(t*9)*4)
    burst(c,735,G-200,(t-STK-1.25)/.45,r0=240,r1=420)
    c.restore()
def sceneE(c,t):   # mate that's my poop
    c.save();f=t>E[8]+.18
    if not f:
        z=lerp(1.0,1.1,eio((t-S[8]+.3)/1.8));cam(c,560,1060,z);world(c,t);castle(c,830,G-10,99,t)
        k=eb((t-S[8]+.32)/.3,1.2);wombat(c,lerp(-420,390,k),G+110,1.2,t,lid=.45,look=(.7,0))
    else:
        k=t-E[8]-.18;z=lerp(1.75,1.95,cl(k/.8));cam(c,300,1010,z);world(c,t);castle(c,690,G+20,99,t);snoot(c,235,G+110,.95,t,look=(0,0),shock=eb(k/.15),arms=0)
    c.restore()
def sceneF(c,t):   # square?!
    c.save();c.drawColor(col('#ffd23f'))
    for i in range(18):
        a=math.radians(i*20+t*14);p=skia.PathBuilder() if hasattr(skia,'PathBuilder') else skia.Path();p.moveTo(540,1020);p.lineTo(540+1600*math.cos(a),1020+1600*math.sin(a));p.lineTo(540+1600*math.cos(a+.17),1020+1600*math.sin(a+.17));p.close();c.drawPath(p.detach() if hasattr(p,'detach') else p,P('#ffe17d'))
    k=eb((t-S[9]+.15)/.3);cube(c,760,1080-14*math.sin(t*5),170*k,rot=math.sin(t*3)*7)
    snoot(c,270,G+230,1.02,t,look=(1,-.5),shock=.8,arms=1);c.restore()
def sceneG(c,t):   # 100 a day
    c.save();a=S[10]-.2;cam(c,540,1040,1+.04*(t-a));world(c,t);n=int(100*eo((t-S[10])/1.5))
    pts=sorted([(40+(i*379)%1010,G+110+(i*83)%400,S[10]+i*.03) for i in range(50)],key=lambda p:p[1])
    for ph in(0,1):
        for x,y,s0 in pts:
            k=(t-s0)/.32
            if k>0 and (k>=1)==bool(ph):cube(c,x,y-900*(1-cl(k)**2),40,rot=(1-cl(k))*120)
        if ph==0:wombat(c,540,G-10,1.05,t,look=(0,-.5))
    k=eb((t-S[10])/.3);c.save();c.translate(540,745);c.scale(k,k);txt(c,str(n),0,60,210,'#ffffff',40);c.restore();c.restore()
def sceneH(c,t):   # why / roll
    c.save();a=S[11]-.1;cam(c,540,1040,1+.03*(t-a));world(c,t)
    for cx in(300,790):fs(c,path(f'M{cx-190} {G+120} C{cx-210} {G-60} {cx-130} {G-150} {cx} {G-150} C{cx+130} {G-150} {cx+200} {G-50} {cx+190} {G+120}Z'),'#a9afc2',14);c.drawPath(path(f'M{cx-90} {G-30} L{cx-40} {G-50} M{cx+40} {G+30} L{cx+100} {G+14}'),P('#7d849c',st=12))
    r=S[12]+.55;k=cl((t-r)/1.1);q=k*k
    bx=300-520*q;by=G-208+(900*max(0,q-.3)**1.3 if q>.3 else 0)
    c.save();c.translate(bx,by);c.rotate(-720*q);el(c,0,0,58,58,'#8a5a2e',11);c.drawPath(path('M-26 -14 L4 -24 M4 26 L30 14'),P('#6d4320',st=8));c.restore()
    cube(c,790,G-146,56,rot=3*math.sin(t*20)*math.exp(-3*max(0,t-r)) if t>r else 0)
    ok=eb((t-r-.9)/.3)
    if t>r+.9:
        c.save();c.translate(790,G-430);c.scale(ok,ok);el(c,0,0,78,78,'#2fbf71',13);c.drawPath(path('M-34 2 L-8 30 L38 -26'),P('#ffffff',st=20));c.restore()
        c.save();c.translate(300,G-430);c.scale(ok,ok);el(c,0,0,78,78,'#ff5d5d',13);c.drawPath(path('M-28 -28 L28 28 M28 -28 L-28 28'),P('#ffffff',st=20));c.restore()
    c.restore()
def sceneI(c,t):   # rocks & logs
    c.save();a=S[13]-.15;cam(c,lerp(500,600,eio((t-a)/2.6)),1040,1.06);world(c,t)
    fs(c,path(f'M40 {G+60} C30 {G-90} 100 {G-150} 200 {G-150} C300 {G-150} 370 {G-80} 360 {G+60}Z'),'#a9afc2',14);cube(c,160,G-146,40);cube(c,262,G-138,40)
    r=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(440,G+150,860,G+290),60,60);c.drawRRect(r,P('#a5683a'));c.drawRRect(r,P(INK,st=14));el(c,830,G+220,44,68,'#e0ae7a',13);el(c,830,G+220,18,30,'#c98d57')
    for x in(540,660):cube(c,x,G+158,40)
    wombat(c,690,G-40,.9,t,look=(.3,0))
    k=eb((t-E[13]+.95)/.35)
    if t>E[13]-.95:
        c.save();c.translate(330,890);c.scale(k,k);fs(c,path('M-230 -100 C-230 -130 -210 -150 -180 -150 L180 -150 C210 -150 230 -130 230 -100 L230 40 C230 70 210 90 180 90 L150 90 L190 160 L60 90 L-180 90 C-210 90 -230 70 -230 40Z'),'#ffffff',13);txt(c,'I LIVE HERE!',0,0,70,INK,0);c.restore()
    k=eio((t-a-.3)/1.6);wombat(c,lerp(1420,1010,k),G+240,.62,t,tint='#c9a27e',look=(-1,.2),step=t*3 if k<1 else 0,o=.2,mute=1)
    c.restore()
def sceneJ(c,t):   # true fact
    c.save();a=S[14]-.2;c.drawColor(col('#7a5cf0'))
    for i in range(40):
        x=(i*211)%1120;y=(i*337+t*60)%2000-40;cube(c,x,y,17,rot=i*40+t*30)
    c.drawColor(col('#7a5cf0',.55));k=eb((t-a)/.35,1.4)
    c.save();c.translate(540,1120);c.scale(k,k);c.rotate(-2+math.sin(t*2));r=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-430,-420,430,420),60,60)
    c.drawRRect(r,P('#fff6df'));c.drawRRect(r,P(INK,st=18));fs(c,path('M-300 -500 L300 -500 L300 -370 L-300 -370Z'),'#ff6b57',16);txt(c,'TRUE FACT!',0,-400,104,'#ffffff',20)
    wombat(c,-90,310,1.02,t,look=(.6,.1));cube(c,290,316,74,rot=math.sin(t*6)*5);c.restore();c.restore()
def sceneK(c,t):   # end
    c.save();a=S[15]-.25;cam(c,540,1040,1.0);world(c,t);castle(c,755,G+10,99,t);stink(c,755,G-430,t);
    for o in(0,2.1,4.4):fly(c,t,755,G-260,o)
    snoot(c,250,G+60,.92,t,look=(0,.1) if t>E[15]+.4 else (.6,0),arms=.9 if t<E[15]+.3 else 0,sad=t>E[15]+.3)
    if t>E[15]+.55:
        k=eb((t-E[15]-.55)/.4);c.save();c.translate(540,420);c.scale(k,k);txt(c,'Doodle Snouts',0,0,128,'#ffd23f',30);txt(c,'Draw it. Learn it. Giggle.',0,86,58,'#ffffff',18);c.restore()
    c.restore()
SC=[(0,sceneA),(DS,sceneB),(WK,sceneC),(S[7]-.15,sceneD),(S[8]-.35,sceneE),(S[9]-.12,sceneF),(S[10]-.12,sceneG),(S[11]-.1,sceneH),(S[13]-.15,sceneI),(S[14]-.2,sceneJ),(S[15]-.25,sceneK)]
def frame(c,t):
    i=max(j for j,(a,_) in enumerate(SC) if t>=a or j==0);SC[i][1](c,t)
    a=SC[i][0]
    if i not in(0,2) and t-a<.13:c.drawColor(col('#ffffff',.55*(1-(t-a)/.13)))   # soft cut
    caption(c,t)
if __name__=='__main__':
    arr=np.zeros((H,W,4),np.uint8);sf_=skia.Surface(arr)
    if sys.argv[1]=='stills':
        from PIL import Image
        ts=[float(x) for x in sys.argv[2:]] or []
        sh=Image.new('RGB',(270*6,480*((len(ts)+5)//6)))
        for i,t in enumerate(ts):
            with sf_ as c:c.resetMatrix();frame(c,t)
            sh.paste(Image.fromarray(arr[...,:3]).resize((270,480)),(270*(i%6),480*(i//6)))
        sh.save('sheet.png')
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p tmp_{o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b):
            with sf_ as c:c.resetMatrix();frame(c,f/FPS)
            p.stdin.write(arr.tobytes())
        p.stdin.close();assert p.wait()==0
        import os;os.replace('tmp_'+o,o)
