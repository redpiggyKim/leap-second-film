import numpy as np, sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
from edl import *
SR=48000; N=int((TOTAL+.0)*SR); rng=np.random.RandomState(7)
def bus(): return np.zeros((N+SR*8,2),np.float32)
fx=bus(); fxw=bus(); mu=bus(); fz=bus(); amb=bus()     # dry fx, outdoor-reverb fx, music, frozen(long reverb), ambience
def put(b,t,x,g=1,pan=0):
    i=int(round(t*SR)); 
    if i<0 or i>=len(b): return
    x=np.asarray(x,np.float32)*g; n=min(len(x),len(b)-i); a=(pan+1)*np.pi/4
    if x.ndim==1: b[i:i+n,0]+=x[:n]*np.cos(a)*1.2; b[i:i+n,1]+=x[:n]*np.sin(a)*1.2
    else: b[i:i+n]+=x[:n]
def T(d): return np.arange(int(d*SR))/SR
def ns(d): return rng.normal(size=int(d*SR))
def flt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def ad(d,a,r): t=T(d); return np.minimum(t/a,1)*np.exp(-np.maximum(0,t-a)/r)
def fade(x,a=.01,b=.02):
    x=x.copy(); n=int(a*SR); m=int(b*SR); u=np.linspace(0,1,n); w=np.linspace(1,0,m)
    if x.ndim==2: u=u[:,None]; w=w[:,None]
    x[:n]*=u; x[-m:]*=w; return x
# ---------- effects
def tick(hi=True,close=1.):
    t=T(.16); f=2350 if hi else 1900; x=np.sin(2*np.pi*f*t)*np.exp(-t/.007)*.5+np.sin(2*np.pi*(f*.41)*t)*np.exp(-t/.018)*.7+flt(ns(.16),1500,7000)*np.exp(-t/.0025)*.5+np.sin(2*np.pi*170*t)*np.exp(-t/.02)*.5*close; return x*.5
def crunch(v=1,heavy=1):
    d=.24; t=T(d); g=flt(ns(d),700,5200)*(np.exp(-((t-.045)/.028)**2)+.7*np.exp(-((t-.125)/.035)**2)); gr=(rng.uniform(size=len(t))<.02)*rng.normal(size=len(t)); g+=flt(gr,900,6000)*3*np.exp(-((t-.09)/.06)**2); return (g*.55+np.sin(2*np.pi*(62*heavy)*t)*np.exp(-((t-.05)/.03)**2)*.5)*v*.5
def wood(v=1): 
    t=T(.25); f=rng.uniform(165,205); return (np.sin(2*np.pi*f*t)*np.exp(-t/.035)+.5*np.sin(2*np.pi*f*2.7*t)*np.exp(-t/.015)+flt(ns(.25),400,3000)*np.exp(-t/.012)*.5)*v*.5
def pea(d=.75):
    t=T(d); f=2750+60*np.sin(2*np.pi*31*t)*1.6; ph=2*np.pi*np.cumsum(f)/SR; am=.62+.38*np.sin(2*np.pi*31*t); x=(np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph))*am+flt(ns(d),2200,3600)*.35*am; e=np.minimum(t/.02,1)*np.minimum((d-t)/.07,1); return x*e*.32
def slide(d,v=1): 
    t=T(d); return flt(ns(d),120,900)*np.sin(np.pi*np.minimum(1,t/d))**.6*(.7+.3*np.sin(2*np.pi*17*t))*v*.5
def clunk(v=1): 
    t=T(.5); return (np.sin(2*np.pi*88*t)*np.exp(-t/.06)+.6*np.sin(2*np.pi*231*t)*np.exp(-t/.03)+flt(ns(.5),500,4000)*np.exp(-t/.015)*.6+.15*np.sin(2*np.pi*1210*t)*np.exp(-t/.09))*v*.6
def whoosh(d,lo=300,hi=2500,v=1,rev=False):
    t=T(d); x=flt(ns(d),lo,hi); e=(t/d)**2.2 if rev else np.sin(np.pi*t/d)**1.5; return x*e*v*.6
def hiss(d,v=1): t=T(d); return flt(ns(d),2500,9000)*np.minimum(t/.05,1)*np.exp(-t/(d*.35))*v*.35
def horn(d,v=1):
    t=T(d); x=0
    for f,a in((311,1),(370,.8),(466,.75),(554,.35)): 
        ff=f*(1-.03*np.exp(-t/.12)); ph=2*np.pi*np.cumsum(ff*np.ones_like(t))/SR; x=x+a*(np.sin(ph)+.3*np.sin(2*ph)+.12*np.sin(3*ph))
    e=np.minimum(t/.18,1)*np.minimum((d-t)/.35,1); return flt((x*.22+flt(ns(d),900,4000)*.10)*e,None,2600)*v
def exhale(d=.8,v=1): t=T(d); return flt(ns(d),500,2200)*np.sin(np.pi*(t/d)**.6)**2*v*.22
def rustle(d,v=1):
    t=T(d); m=np.interp(t,np.linspace(0,d,int(d*14)+2),rng.uniform(0,1,int(d*14)+2)**2); return flt(ns(d),1200,6500)*m*np.sin(np.pi*t/d)**.5*v*.35
def smash():
    d=1.6; t=T(d); x=flt(ns(d),1800,12000)*np.exp(-t/.03)*1.1+np.sin(2*np.pi*95*t)*np.exp(-t/.09)*1.3+flt(ns(d),200,1500)*np.exp(-t/.05)
    for k in range(34):
        f=rng.uniform(2600,9200); t0=rng.exponential(.12); i=int(t0*SR); n=len(t)-i
        if n>0: x[i:]+=np.sin(2*np.pi*f*t[:n])*np.exp(-t[:n]/rng.uniform(.02,.12))*rng.uniform(.05,.22)
    for f in(1430,2210,3170): x+=np.sin(2*np.pi*f*t)*np.exp(-t/.25)*.12
    return x*.55
# ---------- instruments
NM={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def hz(n):
    if isinstance(n,(int,float)): return 440*2**((n-69)/12)
    k=NM[n[0]]; i=1
    if n[1] in'#b': k+= 1 if n[1]=='#' else -1; i=2
    return 440*2**((k+12*(int(n[i:])+1)-69)/12)
def piano(n,d=2.5,v=.6):
    f=hz(n); L=min(7,d+2.2); t=T(L); x=np.zeros_like(t); B=.00035*(f/260)**1.2; tau=3.2*(220/f)**.55
    for k in range(1,14):
        fk=f*k*np.sqrt(1+B*k*k)
        if fk>9000: break
        a=(1/k**(1.25+.9*(1-v)))*(1 if k%7 else .3); x+=a*np.sin(2*np.pi*fk*t+k)*(.65*np.exp(-t*k**.75/(tau*.35))+.35*np.exp(-t*k**.5/tau))+ .0
        x+=a*.4*np.sin(2*np.pi*fk*1.0009*t)*np.exp(-t*k**.6/tau)
    x+=flt(rng.normal(size=len(t)),200,1800)*np.exp(-t/.012)*.12*v; rel=np.where(t>d,np.exp(-(t-d)/.35),1); return fade(x*rel*np.minimum(t/.004,1))*v*.17
def box(n,v=.5):
    f=hz(n); t=T(3.5); x=np.sin(2*np.pi*f*t)*np.exp(-t/.95)+.35*np.sin(2*np.pi*f*2.0*t+1)*np.exp(-t/.5)+.22*np.sin(2*np.pi*f*5.42*t)*np.exp(-t/.10)+.12*np.sin(2*np.pi*f*8.9*t)*np.exp(-t/.04); return fade(x*np.minimum(t/.0015,1))*v*.20
def strings(n,d,v=.5,a=.7,r=.9,br=1.):
    f=hz(n); L=d+r; t=T(L); out=np.zeros((len(t),2))
    vib=.0035*np.sin(2*np.pi*5.1*t+rng.uniform(0,6))*np.minimum(t/1.2,1)
    for c in(0,1):
        for j in range(4):
            det=1+rng.normal()*.0022; ph=2*np.pi*np.cumsum(f*det*(1+vib))/SR+rng.uniform(0,6.28); K=int(min(18,5200/f))
            for k in range(1,K+1): out[:,c]+=np.sin(k*ph)/k**(1.35)*np.exp(-(k*f/(2300*br))**2)
    e=np.minimum(t/a,1)**1.3*np.where(t>d,np.exp(-(t-d)/(r*.35)),1); return fade(out*e[:,None])*v*.052
def pizz(n,v=.5):
    f=hz(n); t=T(.9); x=sum(np.sin(2*np.pi*f*k*t)/k**1.1*np.exp(-t*(5+3.2*k)) for k in range(1,9)); return fade(x*np.minimum(t/.002,1))*v*.22
def glass(n,d,v=.4):
    f=hz(n); L=d+2; t=T(L); x=np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*.23*t))+.3*np.sin(2*np.pi*f*2.003*t)+.12*np.sin(2*np.pi*f*3.01*t); e=np.minimum(t/1.4,1)*np.where(t>d,np.exp(-(t-d)/.7),1); return fade(x*e*(.85+.15*np.sin(2*np.pi*.7*t)))*v*.12
def seq(f,b,t,notes,beat=1.,v=.5,pan=0,leg=1.,**k):
    for n,q in notes:
        if n: 
            if f in(piano,strings,glass): put(b,t,f(n,q*beat*leg,v,**k),1,pan)
            else: put(b,t,f(n,v,**k),1,pan)
        t+=q*beat
    return t
def chord(b,t,ns_,d,v=.4,**k):
    for i,n in enumerate(ns_): put(b,t,strings(n,d,v,**k),1,0)
MAJ=[('C5',1),('F5',1),('A5',1.5),('G5',.5),('F5',1),('C5',1),('D5',2),('Bb4',1),('D5',1),('F5',1.5),('E5',.5),('D5',1),('C5',1)]   # last F5 withheld
MIN=[('A4',1),('D5',1),('F5',1.5),('E5',.5),('D5',1),('A4',1),('Bb4',2),('G4',1),('Bb4',1),('D5',1.5),('C#5',.5)]
CH=[('F3','A3','C4'),('E3','A3','C4'),('D3','A3','D4'),('Bb2','F3','D4'),('G2','Bb3','D4'),('C3','G3','Bb3'),('Bb2','F3','D4'),('C3','E3','Bb3')]
CHm=[('D3','A3'),('C3','A3'),('Bb2','F3'),('G2','D3'),('G2','Bb3'),('A2','E3','C#4')]
def a(s,o=0): return AT[s]+o
# ========== ambience
def wind(t0,t1,g=1,hi=.3,fi=1.2,fo=.8):
    d=t1-t0; t=T(d); out=[]
    for c in(0,1):
        m=np.interp(t,np.arange(0,d+3,1.7),.45+.55*rng.uniform(size=len(np.arange(0,d+3,1.7)))); x=flt(rng.normal(size=len(t)),180,620)*m+flt(rng.normal(size=len(t)),2500,7000)*.10*hi*m; out.append(x)
    x=np.stack(out,1)*g*.16; n=int(fi*SR); x[:n]*=np.linspace(0,1,n)[:,None]; n=int(fo*SR) or 1; x[-n:]*=np.linspace(1,0,n)[:,None]; put(amb,t0,x)
def idle(t0,t1,g=1,fi=.5,fo=.3,cut=False):
    d=t1-t0; t=T(d); x=np.sin(2*np.pi*46*t)*.6+np.sin(2*np.pi*92.7*t)*.3; ch=(np.maximum(0,np.sin(2*np.pi*1.5*t))**6); x=x*(.6+.4*ch)+flt(rng.normal(size=len(t)),300,1600)*ch*.35+flt(rng.normal(size=len(t)),60,200)*.5; e=np.minimum(t/fi,1)*(1 if cut else np.minimum((d-t)/fo,1)); put(amb,t0,x*e*g*.13)
def depart(t0,d,g=1,x0=.3):
    t=T(d); r=1.0+np.minimum(t,8)*.75; ph=np.cumsum(r)/SR; ch=(np.maximum(0,np.sin(2*np.pi*ph))**4); x=flt(rng.normal(size=len(t)),150,1500)*ch*.9+np.sin(2*np.pi*(44+4*r)*t)*.35+flt(rng.normal(size=len(t)),50,180)*.6
    k=0
    for i in np.where(np.diff(np.floor(ph*.5))>0)[0]:
        for o in(0,.11): 
            j=int(i+o*SR); c=clunk(.35)
            if j+len(c)<len(x): x[j:j+len(c)]+=c
    e=np.minimum(t/.4,1)*np.interp(t,[0,d*.45,d],[1,1,0]); put(amb,t0,x*e*g*.26)
CUT=a('T13',1.1); BACK=a('R1',.04)
wind(0,a('BLK1',.6),1.0,fi=2,fo=1.2); wind(a('T1',-1.0),CUT,.9,fi=2,fo=.004); wind(BACK,a('BLK2',.4),.95,fi=.02,fo=1.0); wind(a('BLK2',.3),TOTAL,.35,.2,fi=1.5,fo=3)
idle(a('P1'),a('P8',.2),.8); idle(a('T1',-.5),CUT,.75,fi=2,cut=True); idle(BACK,a('R7',.4),.8,fi=.02)
depart(a('P8',.1),7.5,.9); depart(a('R7',.2),12.5,1.0)
# ========== ticks (every whole second, on the frame the hand moves)
def ticks(s0,s1,off=0,g=.3,close=1,b=None):
    k=0;t=s0+off
    while t<s1-1e-3: put(fx if b is None else b,t,tick(k%2==0,close),g,-.1); t+=1;k+=1
ticks(.5,a('P1'),0,.35); ticks(a('P1'),a('P2'),0,.55); ticks(a('P2'),a('P3'),0,.16,.4); ticks(a('P3'),a('P4'),0,.35); ticks(a('P4'),a('P5'),.5,.12,.4); ticks(a('P5'),a('P6'),0,.4); put(fx,a('P6',0),tick(True),.8); put(fx,a('P6',.5),tick(False),1.0)
ticks(a('T1'),a('T2'),0,.18,.4); ticks(a('T3',2.0),a('T4'),0,.25); ticks(a('T4'),a('T5'),0,.75); ticks(a('T5'),a('T7'),0,.22); ticks(a('T8'),a('T9'),0,.4); ticks(a('T9'),a('T10'),0,.85); ticks(a('T10'),a('T13'),0,.4); put(fx,a('T13'),tick(True),1.0); put(fx,a('T13',1.0),tick(False),1.15)
ticks(a('R4'),a('R5'),0,.15,.4); ticks(a('R6'),a('R7'),0,.4); ticks(a('R8'),a('A1'),0,.16,.4); ticks(a('A3'),a('A5')-1,0,.09,.4)
# ========== prologue fx
def run_steps(t0,t1,rate,f,g,b=None,pan=0,start=0):
    t=t0+start
    while t<t1: put(fxw if b is None else b,t,f(),g*rng.uniform(.8,1.1),pan+rng.uniform(-.1,.1)); t+=rate*rng.uniform(.96,1.04)
run_steps(a('P3',1.6),a('P4'),.27,crunch,.22,pan=.7); run_steps(a('P4'),a('P5'),.263,crunch,.8,pan=.2); run_steps(a('P5'),a('P6'),.27,crunch,.25,pan=.6)
put(fxw,a('P7',.25),pea(.95),.9); put(fx,a('P7b',.05),slide(1.0),.8); put(fxw,a('P7b',.98),clunk(),1.0,.05); put(fx,a('P7b',1.05),hiss(.8),.7)
put(fxw,a('P8',.15),horn(1.5),.55,-.4); run_steps(a('P8',.2),a('P8',3.0),.263,crunch,.55,pan=.35); put(fxw,a('P8',3.2),crunch(1),.4,.1); put(fxw,a('P8',4.12),wood(.8),.55,.1)
for k in range(5): put(fxw,a('P8',4.2+.09*k),crunch(.5),.35,.1)
def roll(t0,d,g): 
    t=T(d); s=(1-t/d)**1.2; m=.55+.45*np.sin(2*np.pi*np.cumsum(5.5*s+.4)/SR); put(fx,t0,flt(rng.normal(size=len(t)),500,3200)*s*m*g*.24+flt(rng.normal(size=len(t)),90,240)*s*m*g*.3,1,.2)
roll(a('P9',.0),3.0,1); put(fx,a('P9',2.75),crunch(.4),.25)
# ========== tonight fx
for k in range(1): put(fx,a('T2',.9),rustle(1.0),.5,-.4); put(fx,a('T2',2.4),rustle(.9),.35,-.2)
put(fx,a('T3',.6),exhale(.7),.7); put(fx,a('T3',1.9),rustle(.5),.4); put(fx,a('T3',2.45),clunk(.3),.25)
put(fx,a('T6',1.7),rustle(.6),.4); run_steps(a('T6',2.2),a('T7'),.17,wood,.16,pan=.8); run_steps(a('T7'),a('T8'),.162,wood,.62,pan=.35); run_steps(a('T8'),a('T9'),.165,wood,.3,pan=.7); run_steps(a('T9'),a('T10'),.165,wood,.16,pan=.8); run_steps(a('T10'),a('T11'),.167,wood,.75)
put(fx,a('T11',.15),slide(1.9,.9),.9,.1); run_steps(a('T11'),a('T12'),.167,wood,.35,pan=.7); put(fxw,a('T12',.02),wood(1),1.0,.3); put(fx,a('T12',.05),whoosh(1.5,250,1800,.8),.8); put(fx,a('T12',.3),rustle(.9),.8)
put(fx,CUT-.9,whoosh(.9,200,5000,1.,True),.8)
t=T(3.2); put(fz,CUT,np.sin(2*np.pi*(34+60*np.exp(-t/.09))*t)*np.exp(-t/.7),.85)
for f in('F6','C7','G7'): put(fz,CUT+.02,box(f,.25))
# ========== frozen
d=BACK-CUT; t=T(d); dr=np.sin(2*np.pi*43.65*t)*.5+np.sin(2*np.pi*87.6*t+.8*np.sin(2*np.pi*.07*t))*.3+np.sin(2*np.pi*130.9*t)*.12*(1+np.sin(2*np.pi*.11*t)); dr*=np.minimum(t/4,1)*np.minimum((d-t)/.01,1); put(amb,CUT,dr*.07)
def groan(t0,d,g=1): t=T(d); f=70+26*np.sin(np.pi*t/d)+3*np.sin(2*np.pi*6*t); ph=2*np.pi*np.cumsum(f)/SR; x=np.sign(np.sin(ph))*.3+np.sin(ph*2.01)*.3; put(fz,t0,flt(x*np.sin(np.pi*t/d)**1.5+flt(rng.normal(size=len(t)),1500,3000)*.05*(np.sin(2*np.pi*11*t)>.7),None,900),.42*g)
groan(a('L4'),3.4); groan(a('L11'),2.5,1.3)
put(fx,a('L2',1.2),exhale(.9),1.2); put(fx,a('L2',3.2),exhale(1.0),.9); put(fx,a('L2',1.8),rustle(.5),.3)
for i,n in enumerate(('C6','F6','A6','C7','F7')): put(fz,a('L3',1.2+.24*i),box(n,.30+.03*i),1,-.2+.15*i)
def steps_d(s,d0,v,t1,cy,g,pan0=0,pan1=0):   # footfalls each half cycle
    d=np.ceil(d0/(cy/2))*(cy/2); 
    while True:
        tt=(d-d0)/v
        if tt>=t1: break
        put(fz,a(s,tt),crunch(.9),g*.5,pan0+(pan1-pan0)*tt/t1); put(fx,a(s,tt),crunch(.9),g*.8,pan0+(pan1-pan0)*tt/t1); d+=cy/2
steps_d('L5',.3,.72,DUR['L5'],.70,.8); steps_d('L6',5.2,.62,DUR['L6'],.70,.6); steps_d('L7',PL_-1.35,.72,1.3,.70,.7,-.5,-.2) if (PL_:=8.476) else 0
put(fx,a('L7',2.4),exhale(1.2),.8,-.2); put(fz,a('L8'),horn(1.1),.12); put(fx,a('L9',1.35),wood(.3),.3); put(fz,a('L9',1.35),box('C6',.4)); put(fx,a('L9',2.7),exhale(1.1),.9,-.2)
for i,n in enumerate(('C5','D5','F5','G5','A5','C6','D6')): put(fx,a('L9b',.36*i+(.12 if i else 0)),wood(.45),.45); put(fz,a('L9b',.36*i+(.12 if i else 0)),pizz(n,.8)); put(fz,a('L9b',.36*i+(.12 if i else 0)),box(n,.28))
put(fx,a('L9b',2.4),rustle(1.0),1.1); put(fx,a('L9b',3.0),rustle(.35),1.3); put(fx,a('L10',.6),rustle(.5),.5); put(fx,a('L10',2.5),exhale(.35),1.4,-.2)
run_steps(a('L13'),a('L14'),1/1.75/2,crunch,.95,b=fx); run_steps(a('L13'),a('L14'),1/1.75/2,crunch,.35,b=fz)
for k in range(5): put(fx,a('L13',.2+.75*k),exhale(.4),1.5)
for k in range(3): put(fx,a('L14',.15+1.15*k),exhale(.7),1.0,-.2)
def heart(t0,g): t=T(.35); [put(fx,t0+o,np.sin(2*np.pi*(48+30*np.exp(-t/.02))*t)*np.exp(-t/.07),g*q) for o,q in((0,1),(.24,.7))]
for k in range(4): heart(a('L12',.2+.8*k),.5+.08*k)
for k in range(5): heart(a('L14',.1+.8*k),.75-.03*k)
for k in range(10): put(fx,a('L14',.6+.33*k),tick(k%2==0),.16+.035*k) if .6+.33*k<4 else 0
put(fx,a('L15',.12),whoosh(.45,300,3000),1.0); put(fx,a('L15',.5),clunk(.5),.5)
put(fx,a('L15',.6),whoosh(BACK-a('L15',.6),150,6000,1.,True),.75)
put(fx,a('L16',.5),tick(True),1.1)
# ========== return
put(fx,BACK,smash(),.72); put(fxw,BACK,smash(),.35); put(fx,BACK,whoosh(1.2,150,1200),1.0); put(fx,a('R1',.75),slide(.45,1.2),1.0); put(fxw,a('R1',1.2),clunk(.8),.8); put(fx,a('R1',.7),hiss(1.0),.8); put(fx,a('R1',1.38),crunch(.5),.4)
put(fxw,a('R2',.55),crunch(1.2),1.2); put(fxw,a('R2',.60),crunch(1),.8); [put(fxw,a('R2',.8+.2*k),crunch(.8),.6-.12*k) for k in range(4)]; put(fx,a('R3',.35),rustle(.5),.7); put(fx,a('R3',.5),exhale(.4),.9)
run_steps(a('R4',.05),a('R4',2.25),1/2.4/2,crunch,.6,pan=.3); put(fxw,a('R4',2.8),wood(1.1),.9,.1); put(fxw,a('R4',2.9),wood(.8),.6,.1); put(fx,a('R5',2.9),rustle(.5),.6,-.3)
put(fxw,a('R5',3.9),slide(.7),.6); put(fxw,a('R6',.42),clunk(.8),.6); put(fxw,a('R6',.5),pea(1.0),.8); put(fxw,a('R7',.2),horn(1.7),.6,-.3); put(fxw,a('R8',2.2),horn(2.2),.2,-.7)
# ========== after
roll(a('A2'),3.0,1); put(fx,a('A2',2.75),crunch(.4),.25); put(fx,a('A3',.7),rustle(1.0),.7); put(fx,a('A3',2.0),crunch(.5),.4); [put(fx,a('A3',3.55+.22*k),rustle(.2),.7) for k in range(5)]
put(fx,a('A4',3.75),crunch(.8,2),.7); put(fx,a('A4',3.8),rustle(.2),.6); [put(fx,a('A4',4.4+.48*k),crunch(.3,3),.22) for k in range(5)]; put(fx,a('A4',1.0),exhale(1.0),.7); put(fx,a('A4',6.9),exhale(1.2),.8)
put(fx,a('A5',1.7),rustle(.8),.4); [put(fx,a('A5',3.2+.10*k),tick(k%2==0),.3) for k in range(4)]; put(fx,a('A5',3.62),clunk(.4),.35); put(fx,a('A5',3.62),tick(True),.9)
def bird(t0,g,pan,f0):
    for k in range(rng.randint(2,5)): 
        d=.09; t=T(d); f=f0*(1+.25*np.sin(np.pi*t/d*rng.uniform(.8,1.6))); put(fxw,t0+k*rng.uniform(.12,.17),np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**2,g*.10,pan)
for k in range(9): bird(a('A5',.4)+k*1.9+rng.uniform(0,.8),rng.uniform(.4,1),rng.uniform(-.8,.8),rng.choice([3100,3900,4600]))
ticks(a('A6'),a('END'),0,.10,.4)
# ========== MUSIC
# prologue: minor theme, broken off by the whistle
t0=a('P2'); 
for i,c in enumerate(CHm):
    if i*2<a('P6')-t0: seq(piano,mu,t0+i*2,[(c[0],1),(c[1],.5),(c[-1],.5)],1,.33); chord(mu,t0+i*2,c,2.0,.22,a=1.2)
seq(piano,mu,t0,MIN,1,.5)
tt=t0+12
for i in range(2):
    if tt+i*2<a('P6'): chord(mu,tt+i*2,(('D3','F3','A3'),('A2','E3','G3','C#4'))[i],min(2,a('P6')-tt-i*2),.34); seq(piano,mu,tt+i*2,[(('F5','E5')[i],1),(('D5','C#5')[i],.8)],1,.5)
s=a('P8',.4); chord(mu,s,('D3','A3','D4','F4'),2.4,.55,a=1.0); chord(mu,s+2.2,('Bb2','F3','D4','G4'),2.2,.6,a=.6); chord(mu,s+4.2,('A2','E3','C#4','E4'),2.6,.42,a=.6,r=1.6); seq(strings,mu,s,[('A4',1),('D5',1),('F5',1.4),('E5',.8),('D5',1.6)],1,.5,a=.35)
seq(piano,mu,a('P9',.8),[('A4',1.2),('D5',2.2),('A4',1.1),('Bb4',2.0)],1,.30)
# title
s=a('BLK1',.5); seq(box,mu,s,[('C5',.75),('F5',.75),('A5',1.12),('G5',.38),('F5',.75),('C5',.75),('D5',1.6)],1,.42); chord(mu,s+.6,('F3','C4'),2.5,.16,a=1.5); chord(mu,s+3.0,('Bb2','F3','D4'),2.6,.16,a=1.2,r=1.5)
# tonight
t0=a('T1',.5); 
for i,c in enumerate((('D3','A3','F4'),('C3','G3','E4'),('Bb2','F3','D4'),('A2','E3','C4'),('Bb2','F3','D4'),('G2','D3','Bb3'),('A2','E3','G3'),('D3','A3','F4'),('Bb2','F3','D4'),('C3','G3','E4'),('A2','E3','C4'))):
    if t0+i*2>=a('T7'): break
    seq(pizz,mu,t0+i*2,[(c[0],.5),(c[1],.5),(c[2],.5),(c[1],.5)],1,.42); chord(mu,t0+i*2,c[:2],2,.13,a=1.0)
seq(piano,mu,t0+4,[('A4',1),('D5',1),('F5',1.5),('E5',.5),('D5',2),(None,2),('Bb4',1),('D5',1),('C5',1.5),('A4',.5),('A4',2)],1,.36)
# chase
t0=a('T7'); n=int((CUT-t0)/.25); B=['D3','D3','F3','D3','Bb2','Bb2','D3','Bb2','G2','G2','Bb2','G2','A2','A2','C#3','A2']; prog=('D4','D4','Eb4','E4','F4','F#4','G4','G#4','A4','Bb4','B4','C5','C#5','D5','D#5','E5')
for i in range(n): u=i/n; put(mu,t0+i*.25,pizz(B[(i//2)%16] if i%2==0 else 'A3',.32+.4*u)); 
for i in range(int((CUT-t0)/1)+1):
    dd=min(1.0,CUT-t0-i); 
    if dd>.05: u=i/14; put(mu,t0+i,strings(prog[min(i,15)],dd,.22+.45*u,a=.15,r=.012 if t0+i+dd>=CUT-.02 else .3)); put(mu,t0+i,strings('D3' if i<8 else 'A2',dd,.25+.35*u,a=.1,r=.012 if t0+i+dd>=CUT-.02 else .3))
mu[int(CUT*SR):int(CUT*SR)+SR*6]*=np.exp(-np.arange(SR*6)/SR/.02)[:,None]
# frozen: music box, one long breath
t0=a('L1',2.0); seq(box,fz,t0,[('C5',1.25),('F5',1.25),('A5',1.8),('G5',.7),('F5',1.25),('C5',1.25),('D5',3.0)],1,.5)
for i,c in enumerate((('F3','C4'),('D3','A3'),('Bb2','F3','D4'))): [put(fz,t0+i*2.6,glass(x,2.6,.42)) for x in c]
t0=a('L5'); [ [put(fz,t0+i*2.5,glass(x,2.5,.35)) for x in c]+[chord(mu,t0+i*2.5,c,2.5,.24,a=1.2)] for i,c in enumerate((('F3','A3','C4'),('E3','A3','C4'),('D3','A3','F4'),('Bb2','F3','D4'),('G2','Bb3','D4'),('C3','G3','Bb3')))]
seq(box,fz,t0+.0,[(x,q*1.25) for x,q in MAJ[:11]],1,.42); seq(strings,mu,t0+5,[('F4',2.5),('D4',2.5),('Bb3',2.5),('E4',2.0)],1,.30,a=.6)
s=a('L8'); chord(mu,s,('D3','A3','F4'),1.1,.32,a=.2)
s=a('L9'); seq(piano,mu,s+.2,[(x,q*.95) for x,q in MAJ[:7]],1,.42)
for i,c in enumerate(CH[:4]): chord(mu,s+i*1.9,c,1.9,.25,a=.9); seq(piano,mu,s+.2+i*1.9,[(c[0],.95),(c[1],.95)],1,.26)
s=a('L9b',3.0); chord(mu,s,('Bb2','F3','D4'),2.2,.30,a=.6); seq(piano,mu,s,[('F5',1),('D5',1),('C5',2)],1,.4); chord(mu,s+2.1,('F3','A3','C4'),1.9,.26,a=.6)
s=a('L10',2.5); L=a('L13')-s; [put(mu,s+i*.5,strings(('E3','F3')[i%2],.5,.30+.02*i,a=.08,r=.2)) for i in range(int(L/.5))]; put(mu,s,strings('Bb4',L,.22,a=2.5))
t0=a('L13'); L=a('L14')-t0
for i in range(int(L/.25)): put(mu,t0+i*.25,pizz(('F3','C4','A3','C4','D3','A3','F3','A3','Bb2','F3','D3','F3','C3','G3','E3','G3')[i%16],.6))
seq(strings,mu,t0,[(x,q*.5) for x,q in MAJ[:12]],1,.5,a=.08); [chord(mu,t0+i,c,1,.34,a=.1) for i,c in enumerate((CH[0],CH[2],CH[4],CH[5]))]
s=a('L14'); put(fz,s,glass('C4',3.6,.5)); put(fz,s,glass('G4',3.6,.35)); seq(box,fz,s+.6,[('D5',1.1),('C5',1.6)],1,.5)
s=a('L15'); L=BACK-s; [put(mu,s,strings(x,L,.55,a=L*.95,r=.012,br=1.4)) for x in('C3','G3','Bb3','E4','C5')]
mu[int(BACK*SR):int(BACK*SR)+SR//2]*=0
# return
s=a('R2',.5); seq(pizz,mu,s,[('F4',.5),('A4',.5),('C5',1),(None,.5),('C5',.25),('D5',.25),('C5',1)],1,.6); s=a('R4'); [seq(pizz,mu,s+i,[(c[0],.25),(c[1],.25),(c[2],.25),(c[1],.25)],1,.55) for i,c in enumerate((CH[0],CH[2],CH[4],CH[5]))]
s=a('R5'); L=4
for i,c in enumerate((CH[0],CH[1],CH[2],CH[3],CH[4],CH[5],CH[6],CH[7])):
    chord(mu,s+i*2,c,2,(.30,.32,.34,.50,.55,.55,.45,.36)[i],a=.6); seq(piano,mu,s+i*2,[(c[0],.5),(c[1],.5),(c[2],.5),(c[1],.5)],1,.32)
seq(strings,mu,s,MAJ,1,.52,a=.25); seq(piano,mu,s,MAJ,1,.5); seq(strings,mu,s+6,[('D4',2),('F4',2),('G4',2),('F4',1),('E4',1.8)],1,.3,a=.5)
# after: the prologue's notes, turning major
seq(piano,mu,a('A2',.8),[('A4',1.2),('D5',2.2),('A4',1.1),('C5',2.6)],1,.32); chord(mu,a('A3',1.2),('F3','C4'),3.6,.16,a=2.0)
s=a('A4',.0); seq(piano,mu,s,MAJ[:7],1,.42); [seq(piano,mu,s+i*2,[(c[0],1),(c[1],1)],1,.25) for i,c in enumerate(CH[:4])]; chord(mu,s+4,CH[2],2,.16,a=1.2); chord(mu,s+6,CH[3],2.6,.18,a=1.0,r=1.5)
s=a('A5',.0); prog=CH; T0=s
for i,c in enumerate(prog):
    chord(mu,s+i*2,c,2.0,(.18,.20,.24,.30,.36,.40,.42,.40)[i],a=.9); seq(piano,mu,s+i*2,[(c[0],.5),(c[1],.5),(c[2],.5),(c[1],.5)],1,.28)
seq(piano,mu,s,MAJ,1,.48); seq(box,mu,s+4,MAJ[4:],1,.22); seq(strings,mu,s+8,MAJ[7:],1,.36,a=.3)
e=s+16   # the last note should fall here; it comes exactly one second late
FINAL=e+1.0; print('final note',FINAL,'A6',a('A6'),'END',a('END'))
for x in('F2','C3','F3','A3','C4'): put(mu,FINAL,strings(x,4.6,.34,a=.4,r=2.5))
for x,v in(('F2',.45),('C4',.35),('A4',.4),('F5',.55)): put(mu,FINAL,piano(x,5,v))
put(mu,FINAL,box('F6',.3)); put(fx,a('END',5.4),tick(True),.45)
# credits: the theme twice, box then piano and strings; its last note is again one second late
s=a('C1',1.5)
seq(box,mu,s,MAJ+[('F5',2)],1,.42); seq(piano,mu,s+16,MAJ,1,.46); seq(strings,mu,s+16,MAJ,1,.30,a=.3)
for i in range(16):
    c=CH[i%8]; chord(mu,s+i*2,c,2.0,(.13 if i<8 else .26),a=1.0); seq(piano,mu,s+i*2,[(c[0],.5),(c[1],.5),(c[2],.5),(c[1],.5)],1,.20 if i<8 else .27)
e=s+33
for x in('F2','C3','F3','A3','C4'): put(mu,e,strings(x,2.6,.26,a=.3,r=1.2))
for x,v in(('F2',.4),('C4',.3),('A4',.35),('F5',.5)): put(mu,e,piano(x,3,v))
put(mu,e,box('F6',.26))
# ========== mix
def ir(d,tau,lo,hi,pre=.0):
    t=T(d); r=np.random.RandomState(3); x=np.stack([flt(r.normal(size=len(t)),lo,hi)*np.exp(-t/tau) for _ in(0,1)],1); x[:int(pre*SR)]=0; return x/np.sqrt((x**2).sum(0))
def rev(b,i): return np.stack([fftconvolve(b[:,c],i[:,c])[:len(b)] for c in(0,1)],1)
out=fx+fxw+amb+mu*.95+fz*.75+rev(fxw,ir(1.6,.28,200,5000,.03))*.35+rev(mu,ir(2.8,.65,150,6500,.02))*.33+rev(fz,ir(6,1.7,200,7500,.03))*.75+rev(fx,ir(.5,.08,300,6000))*.12
# frozen tail must be cut when time returns
out=out[:N]; out=flt(out,28); n=int(1.5*SR); out[-n:]*=np.linspace(1,0,n)[:,None]
pk=np.abs(out).max(); g=1.0
# soft limiter
x=out*1.55; env=np.abs(x).max(1); w=int(.005*SR); 
from scipy.ndimage import maximum_filter1d,uniform_filter1d
e2=uniform_filter1d(maximum_filter1d(env,w*2+1),w*2+1); x=x*np.minimum(1,.84/np.maximum(e2,1e-6))[:,None]
print('raw peak',pk,'out peak',np.abs(x).max(),'rms dB',20*np.log10(np.sqrt((x**2).mean())))
wavfile.write(BUILD+'/audio.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16))
if len(sys.argv)>1:
    r=lambda b,t,d: 20*np.log10(np.sqrt((b[int(t*SR):int((t+d)*SR)]**2).mean())+1e-6); pk=lambda b,t,d:20*np.log10(np.abs(b[int(t*SR):int((t+d)*SR)]).max()+1e-6)
    print('shot   fx(pk) amb mu fz  mix  limiter')
    for n_,d_,_p in EDL: t_=AT[n_]; print(f"{n_:6s} {r(fx+fxw,t_,d_):6.1f}({pk(fx+fxw,t_,d_):5.1f}) {r(amb,t_,d_):6.1f} {r(mu,t_,d_):6.1f} {r(fz,t_,d_):6.1f} {r(x,t_,d_):6.1f} {20*np.log10(max(1,e2[int(t_*SR):int((t_+d_)*SR)].max()/.84)):5.1f}")
