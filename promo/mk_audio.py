"""music and sound for the making-of (wide), the promo (tall) and the teaser. mk_audio.py outdir"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'film'))
import sys,numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
HEAD=open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'film','audio.py')).read().split('# ========== ambience')[0]
def engine(total):
    g={}; exec(HEAD.replace('N=int((TOTAL+.0)*SR)',f'N=int({total}*SR)'),g); return g
def irr(g,d,tau,lo,hi,pre):
    SR=g['SR']; t=g['T'](d); r=np.random.RandomState(3); x=np.stack([g['flt'](r.normal(size=len(t)),lo,hi)*np.exp(-t/tau) for _ in(0,1)],1); x[:int(pre*SR)]=0; return x/np.sqrt((x**2).sum(0))
def mix(g,path,total,fo=1.2,lufs_gain=1.75):
    SR=g['SR']; fc=g['fftconvolve']; rev=lambda b,i:np.stack([fc(b[:,c],i[:,c])[:len(b)] for c in(0,1)],1)
    o=g['fx']+g['fxw']+g['amb']+g['mu']+g['fz']*.8+rev(g['fxw'],irr(g,1.6,.28,200,5000,.03))*.35+rev(g['mu'],irr(g,2.8,.65,150,6500,.02))*.33+rev(g['fz'],irr(g,6,1.7,200,7500,.03))*.75
    o=g['flt'](o[:int(total*SR)],28); n=int(fo*SR); o[-n:]*=np.linspace(1,0,n)[:,None]; x=o*lufs_gain; w=int(.005*SR); e=np.abs(x).max(1); e=uniform_filter1d(maximum_filter1d(e,2*w+1),2*w+1); x=x*np.minimum(1,.84/np.maximum(e,1e-6))[:,None]
    wavfile.write(path,SR,(np.clip(x,-1,1)*32767).astype(np.int16)); print(path,total,'rms',round(20*np.log10(np.sqrt((x**2).mean())),1),'limited',round(float((e>.84).mean()),3))
def bar(g,t0,beat,pizzv=0,pianov=0,strv=0,boxv=0,glassv=0,n0=0,n1=8):
    CH=g['CH']
    for i in range(n0,n1):
        c=CH[i%8]; t=t0+(i-n0)*2*beat
        if pizzv: g['seq'](g['pizz'],g['mu'],t,[(c[0],.5),(c[1],.5),(c[2],.5),(c[1],.5)],beat,pizzv)
        if pianov: g['seq'](g['piano'],g['mu'],t,[(c[0],1),(c[1],1)],beat,pianov)
        if strv: g['chord'](g['mu'],t,c,2*beat,strv,a=.5)
        if glassv: [g['put'](g['fz'],t,g['glass'](x,2*beat,glassv)) for x in c[:2]]
def demo(g,k,t):
    p=g['put']; fx,fxw,fz=g['fx'],g['fxw'],g['fz']
    if k=='tick': [p(fx,t+.1+.5*i,g['tick'](i%2==0),.95) for i in range(4)]
    if k=='step': [p(fx,t+.1+.36*i,g['crunch'](1),1.5,-.3+.15*i) for i in range(5)]
    if k=='pea': p(fxw,t+.15,g['pea'](1.1),.8)
    if k=='horn': p(fxw,t+.1,g['horn'](1.7),.75,-.1)
    if k=='smash': p(fx,t+.1,g['smash'](),.8)
def wide(out):
    T=104; g=engine(T); s=g['seq']; mu,fz=g['mu'],g['fz']; M=g['MAJ']; box,piano,strings,pizz=g['box'],g['piano'],g['strings'],g['pizz']
    s(box,fz,.4,M[:7],1,.5); bar(g,.4,1,glassv=.4,n0=0,n1=4)
    [g['put'](g['fx'],8+.09*i+.02*(i%3),g['tick'](True),.05+.02*(i%4)) for i in range(70)]
    bar(g,8,1,pizzv=.42,n0=0,n1=8); s(piano,mu,8,M,1,.42); bar(g,24,1,pizzv=.42,strv=.15,n0=6,n1=8)
    for a,b,k in((28,31,{'pizzv':.4}),(31,34,{'pizzv':.45,'pianov':.25}),(34,37,{'pizzv':.45,'pianov':.3,'strv':.14}),(37,44,{'pizzv':.45,'pianov':.3,'strv':.26})): pass
    bar(g,28,1,pizzv=.45,n0=0,n1=8); bar(g,32,1,pianov=.3,n0=2,n1=8); bar(g,36,1,strv=.24,n0=4,n1=8); s(piano,mu,28,M,1,.45); s(strings,mu,36,M[7:],1,.36,a=.2); s(box,mu,40,M[10:],1,.3)
    for t in(28,31,34,37,40): g['put'](g['fx'],t-.35,g['whoosh'](.6,300,3000),.45)
    bar(g,44,1,pianov=.32,n0=2,n1=7); s(piano,mu,46,[('A4',1),('C5',1),('D5',2),('Bb4',1),('D5',1),('C5',2)],1,.36); [g['put'](g['fx'],44+.5*i,g['wood'](.5),.10) for i in range(20)]
    s(box,fz,54.3,M[:7],1.25,.48); bar(g,54,1.25,glassv=.4,n0=0,n1=4); [g['put'](g['fx'],54.6+.49*i,g['crunch'](.9),.55,-.2+.03*i) for i in range(18)]
    bar(g,64,1,pianov=.3,strv=.34,n0=3,n1=7); s(strings,mu,64,[('D5',2),('F5',2),('G5',2),('F5',1),('E5',1)],1,.36,a=.4); g['put'](g['fx'],70.6,g['whoosh'](1.5,200,4000,1,True),.55)
    for k,t in(('tick',74.0),('step',76.4),('pea',78.8),('horn',81.2)): demo(g,k,t)
    s(box,fz,83.6,[('C5',.6),('F5',.6),('A5',.9),('G5',.3)],1,.55)
    bar(g,86,1,pizzv=.4,pianov=.3,strv=.34,n0=0,n1=8); s(strings,mu,86,M,1,.46,a=.25); s(piano,mu,86,M,1,.46)
    e=101.0; [g['put'](mu,e,strings(x,2.6,.32,a=.3,r=1.2)) for x in('F2','C3','F3','A3','C4')]; [g['put'](mu,e,piano(x,3,v)) for x,v in(('F2',.4),('C4',.3),('A4',.35),('F5',.55))]; g['put'](mu,e,box('F6',.3))
    mix(g,out+'/wide.wav',T)
def tall(out):
    T=40; g=engine(T); s=g['seq']; mu,fz=g['mu'],g['fz']; M=g['MAJ']; box,piano,strings,pizz=g['box'],g['piano'],g['strings'],g['pizz']; b=.5
    s(box,fz,.0,M,b,.5); bar(g,0,b,glassv=.35,pizzv=.3); [g['put'](g['fx'],4+.07*i,g['tick'](True),.05+.02*(i%4)) for i in range(50)]
    s(piano,mu,8,M,b,.45); bar(g,8,b,pizzv=.5,pianov=.25); s(strings,mu,16,M,b,.42,a=.12); s(piano,mu,16,M,b,.4); bar(g,16,b,pizzv=.5,pianov=.25,strv=.28)
    for t in(10,12,14,16,18): g['put'](g['fx'],t-.3,g['whoosh'](.5,300,3000),.5)
    mu[int(24*48000):int(24.6*48000)]*=np.linspace(1,0,int(24.6*48000)-int(24*48000))[:,None]; mu[int(24.6*48000):]=0
    demo(g,'tick',24.0); demo(g,'step',26.0); demo(g,'horn',28.0)
    s(strings,mu,30,M,b,.48,a=.12); s(piano,mu,30,M,b,.46); bar(g,30,b,pizzv=.5,pianov=.3,strv=.36)
    e=38.0; [g['put'](mu,e-.0,strings(x,1.4,.32,a=.1,r=.8)) for x in('F2','C3','F3','A3','C4')]; [g['put'](mu,e,piano(x,2,v)) for x,v in(('F2',.4),('C4',.3),('A4',.35),('F5',.55))]
    mix(g,out+'/tall.wav',T,.8)
def teaser(out):
    T=24; g=engine(T); s=g['seq']; p=g['put']; mu,fz,fx,fxw=g['mu'],g['fz'],g['fx'],g['fxw']; M=g['MAJ']; box,piano,strings,pizz=g['box'],g['piano'],g['strings'],g['pizz']; tt=g['T']
    p(fx,.02,g['tick'](True),1.0); p(fx,1.0,g['tick'](False),1.0); p(fx,.2,g['whoosh'](.9,200,5000,1,True),.7); t=tt(3.2); p(fz,1.1,np.sin(2*np.pi*(34+60*np.exp(-t/.09))*t)*np.exp(-t/.7),.85); [p(fz,1.12,box(f,.25)) for f in('F6','C7','G7')]
    s(box,fz,2.5,[('C5',.8),('F5',.8),('A5',1.2),('G5',.4)],1,.55); [p(fz,2.3,g['glass'](x,3.6,.45)) for x in('F3','C4')]
    s(piano,mu,6.3,[('A4',.8),('D5',.8),('F5',1.2),('E5',.4),('D5',1.4)],1,.55); g['chord'](mu,6.3,('D3','A3','F4'),1.7,.42,a=.4); g['chord'](mu,8.0,('Bb2','F3','D4'),1.7,.42,a=.4); p(fxw,6.4,g['horn'](1.6),.5,-.4); [p(fxw,6.4+.26*i,g['crunch'](1),.7) for i in range(8)]
    t=tt(1.9); sc=(1-t/1.9)**1.1; m=.55+.45*np.sin(2*np.pi*np.cumsum(5.5*sc+.4)/48000); p(fx,9.9,g['flt'](g['rng'].normal(size=len(t)),500,3200)*sc*m*.3+g['flt'](g['rng'].normal(size=len(t)),90,240)*sc*m*.35)
    s(strings,mu,12.0,M[:7],.8,.46,a=.2); s(box,fz,12.0,M[:7],.8,.4); bar(g,12.0,.8,pianov=.32,strv=.26,n0=0,n1=4); [p(fx,12.1+.49*i,g['crunch'](.9),.55) for i in range(6)]; p(fx,16.0,g['wood'](.3),.4)
    for i in range(10): p(mu,18.2+i*.22,pizz(('F3','C4','A3','C4','D3','A3','F3','A3','Bb2','F3')[i],.7))
    [p(fx,18.25+.285*i,g['crunch'](1),1.0) for i in range(8)]; [p(mu,18.2,strings(x,2.1,.5,a=1.9,r=.05,br=1.4)) for x in('C3','G3','Bb3','E4','C5')]
    p(fx,20.45,g['tick'](True),1.1); e=21.3; [p(mu,e,strings(x,2.0,.30,a=.3,r=.8)) for x in('F2','C3','F3','A3','C4')]; [p(mu,e,piano(x,2.4,v)) for x,v in(('F2',.4),('C4',.3),('A4',.35),('F5',.55))]; p(mu,e,box('F6',.3))
    mix(g,out+'/teaser.wav',T,.8)
if __name__=='__main__':
    o=sys.argv[1]; [f(o) for f in(wide,tall,teaser)]
