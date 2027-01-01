from world import *; from puppets import *
FPS=12
A={};G={}
def init():
    pmats(); 
    for k in('old','girl','mother','young'): A[k]=Puppet(k)
    G['P']=Persim(9); G['B']=Bundle(); G['F']=Puffs(28); G['W']=Watch(); M=W['M']
    e=G['shards']=[ell('sh',(.012,.003,.016),mat('shard','#cfe0ee',.08,coat=1,emit=.12,ecol='#cfe4ff'),None,seg=5,rings=3) for _ in range(12)]
    G['bite']=ell('bite',(.042,.022,.036),mat('flesh','#ffb45e',.35,bump=.3,bscale=50,coat=.5,detail=2),None); G['bite'].hide_render=True
    c=G['crate']=empty('crate'); 
    for z in(.0,.55): box('cr',(.62,.5,.5),M['wood'],c,(0,0,z+.27),bev=.02); [box('cs',(.66,.03,.07),M['cream'],c,(0,-.26,z+q),bev=.01) for q in(.08,.46)]
    bpy.context.view_layer.update(); bakegroup(c); c.location=(-4.0,-.62,0)
PM=(-1.2,.45); YAW=-.75
TF=50.0; FB=(-4.5,11.5,-3.6,2.2,0,3.4)
PATH=[(-1.2,.45),(1.6,-.75),(7.02,-1.02)]
SEG=[math.dist(PATH[i],PATH[i+1]) for i in range(2)]; PL=sum(SEG)
def onpath(d):
    d=max(0,min(PL,d))
    for i,L in enumerate(SEG):
        if d<=L or i==1:
            a,b=PATH[i],PATH[i+1]; u=d/L; yaw=math.atan2(b[1]-a[1],b[0]-a[0]); 
            if i==0: y2=math.atan2(PATH[2][1]-PATH[1][1],PATH[2][0]-PATH[1][0]); yaw=lerp(yaw,y2,smooth(L-.8,L,d))
            return a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,yaw
        d-=L
J=np.random.RandomState(5).uniform(1,1.09,NF)
def carver(dist):
    def f(P):
        P=P.copy(); rem=dist
        for i,L in enumerate(SEG):
            l=min(L,rem); rem-=l
            if l<=0: break
            a=np.array(PATH[i]); b=np.array(PATH[i+1]); t=(b-a)/L; n=np.array([-t[1],t[0]]); r=P[:,:2]-a; s=r@t; u=r@n; over=np.maximum(0,s-l)+np.maximum(0,-s)
            q=np.sqrt((u/.46)**2+((P[:,2]-.78)/1.02)**2+(over/.35)**2); k=(q<1)&(P[:,2]>-1); sc=J[k]/np.maximum(q[k],.08)
            du=u[k]*(sc-1); P[k,:2]+=du[:,None]*n; P[k,2]=np.maximum(.02,.78+(P[k,2]-.78)*sc)
        return P
    return f
def tick(t,s0): 
    k=math.floor(t+1e-6); fr=t-k; return s0+k+(.22 if fr<.5/FPS and k>0 else (-.08 if fr<1.5/FPS and k>0 else 0))
def off():
    for p in A.values(): p.on and p.show(False)
    for i in range(9): G['P'].put(i,T(0,0,-9),False)
    G['B'].put(None); G['F'].off(); vis(G['W'].e,False); vis(G['crate'],False); key((0,-5,3),(0,0,0),0)
    for s in G['shards']: s.hide_render=True
    vis(W['notice'],True); setmarks([], 'none'); G['bite'].hide_render=True
def setmarks(m,k): W['snowtop'].set(m,k)
def fp(pts,key):
    setmarks([(x,y,.075,.05,.05) for x,y in pts],key)
def prints(path_fn,d0,d1,st=.32,w=.07):
    out=[];d=d0;i=0
    while d<=d1: 
        x,y,yaw=path_fn(d); s=w*(1 if i%2 else -1); out.append((x-math.sin(yaw)*s,y+math.cos(yaw)*s)); d+=st;i+=1
    return out
def steam(t,x=0,rate=.35,frozen=False):
    F=G['F']
    for k in range(8):
        a=(t*rate+k/8)%1; r=(.10+.26*a)*(1-smooth(.75,1,a)); F.add((-4.1+x+.25*a+.1*math.sin(k*2),3.0+.12*math.cos(k*3),2.95+1.5*a),r,k*1.3+int(t*6)*.12*(not frozen))
    for k in range(5):
        a=(t*rate*1.3+k/5)%1; r=(.06+.13*a)*(1-smooth(.6,1,a)); F.add((-1.9+x+(k%2)*.3-.2*a,1.62-.25*a,.02+.35*a),r,k*2.1+int(t*6)*.12*(not frozen))
def breath(p,t,per=3.0,on=1.1,d=(0,-1,0),r=.05):
    a=(t%per)/on
    if a<1: d=Vector(d).normalized(); q=p.headworld((p.D['hr']+.07,0,p.D['hr']*.5))+d*(.08+.22*a)+Vector((0,0,.07*a)); G['F'].add(q,r*math.sin(math.pi*min(1,a*1.02))**.6*(.6+.5*a),int(t*6)*.3)
def blink(t,times,l0=0):
    for b in times:
        if 0<=t-b<.25: return 1.0 if t-b<.17 else .6
    return l0
def face(p,to):  # head yaw toward world point
    r=p
def hold(h,off=(.055,0,-.045)): return h@T(*off)
def carry(p,i=1): h=p.HM[i]@Vector((.06,0,-.02)); return T(h.x,h.y,h.z-.0)
def stairpos(s):
    """continuous descending position; s steps from the top(13)->0->platform"""
    x=8.9+.33*(s+.5); return x,max(0,.24*(s+1)) if s>-1 else 0
def runcycle(ph,S=.5,lift=.17): 
    f=[]
    for i in(0,1):
        p=(ph+.5*i)%1
        if p<.36: u=p/.36; f.append((S*(.5-u),0,.5*max(0,(u-.6)*2.5)))
        else: u=(p-.36)/.64; f.append((S*(-.5+u*u*(3-2*u)),lift*math.sin(math.pi*u)**.8,.9*(1-u)-.35*u))
    return f,.045*abs(math.sin(2*math.pi*ph))
def runarms(p,ph,amp=.17):
    D=p.D; a=math.sin(2*math.pi*ph); y=D['sh']+.03; z=D['shz']-.21*D['arm']/.5
    return (.12+amp*a,y,z+.10*max(0,a)),(.12-amp*a,-y,z+.10*max(0,-a))
GX,GY,GZ=7.95,-1.0,.42     # frozen girl root
FLY=[(-.50,-.45,.46),(-.30,-.62,.74),(.48,-.62,1.52),(.12,-.60,.60),(-.80,-.12,.68),(-.40,.48,1.60),(.62,-.30,1.08)]
def girl_leap(u,closed=False,open_=True):
    """u 0..1 leap progress; u=.55 is frozen pose"""
    x=lerp(9.0,7.05,u); z=lerp(.36,0,u)+.95*u*(1-u)*(1-.15*u)+.04; g=A['girl']
    g.pose(x,GY,z,math.pi,lean=.28,crouch=-.0,head=(0,-.12,0),Rr=(.30,-.16,.36),L=(-.05,.27,.12),Lk='grip',Rk='open',feet=((.26,.10,-.35),(-.27,.16,.75)),skirt=(-.35,0),brow=.6,btilt=.35,mouth=1.25,tail=((-1,.12,.32),2.2+u*3,.07))
    return x,z
def bundle_leap(u,op=True):
    g=A['girl']; h=g.HM[0]@Vector((.06,0,0)); G['B'].put(T(h.x,h.y,h.z)@Rx(.15)@Ry(.4),op); return h
def fly(u,n=7,uf=.55,skip=()):
    x0=lerp(9.0,7.05,uf); z0=.42
    for k in range(n):
        o=FLY[k]; s=u/uf; on=k not in skip and u>.12
        p=Vector((x0+.1,GY-.38,.62)); q=Vector((x0+o[0]+.15,GY+o[1],z0+o[2]-.12)); G['P'].put(k,T(*(p.lerp(q,min(s,1)**.7)))@Euler((k*1.1+s*2,k*.7+s*3,k)).to_matrix().to_4x4(),on)
def face_clear(c):
    def f(P):
        P=c(P) if c else P.copy(); P[((P-np.array([7.76,-1.0,1.39]))**2).sum(1)<.115,2]=-20; return P
    return f
FD=(-3.2,9.6,-2.5,1.35,0,2.7)
def frozen_world(t,dist,gap=.18,box=FB):
    mood('frozen'); train(0); door(gap); flakes(TF,face_clear(carver(dist) if dist>0 else None),box=box); steam(20,0,.35,True)
def night(t,gap=.48,tt=0): mood('night'); train(0); door(gap)
# ------------------------------------------------------------------ shots
S=[]
def shot(name,dur,past=False):
    def d(f): S.append((name,dur,past,f)); return f
    return d
# ---- prologue
@shot('P1',4,1)
def _(t):
    mood('past'); train(0); door(.48); clock(11,59,tick(t,46)); u=smooth(0,4,t); cam((-2.7,-5.4+.5*u,2.25),(-3.2,-.3,2.5),46,2.8,(-3.2,-.45,2.5)); flakes(t); steam(t)
@shot('P2',5,1)
def _(t):
    mood('past'); train(0); door(.48); clock(11,59,tick(t,50)); u=t/5; cam((2.3-.4*u,-5.9+.6*u,1.75),(-1.15,0,1.4),32,4,(-1,.4,1.2)); key((1.2,-3.2,2.8),(-1.2,.4,1),30); A['young'].pose(*PM,yaw=YAW,lid=blink(t,(1.6,)),head=(.1,0,0)); steam(t+4); breath(A['young'],t); flakes(t+4)
@shot('P3',3,1)
def _(t):
    mood('past'); train(0); door(.48); clock(11,59,tick(t,53)); p=A['young']; q=smooth(1.5,2.0,t); d=1-smooth(1.4,1.9,t)
    p.pose(*PM,yaw=YAW-.35,L=(.24,.03,lerp(.12,.24,d)),Lk='grip',Lrot=(0,.2,-1.2),head=(lerp(0,.95,q),lerp(.42,-.05,q),0),brow=.9*q,btilt=.2*q,lid=lerp(.35,0,q)); h=p.HM[0]
    G['W'].show(); G['W'].e.matrix_world=T(h@Vector((.07,0,.045)))@Rz(YAW+.6)@Rx(-1.0); sethands(G['W'].H,11,59,tick(t,53))
    cam((.0,-2.25,1.42),(-1.13,.45,1.24),52,2.4,p.headworld()); key((1.2,-2.4,2.3),(-1.2,.45,1.3),28); breath(p,t+2); flakes(t+9)
@shot('P4',3,1)
def _(t):
    mood('past'); train(0); door(.42); clock(11,59,56); p=A['mother']; x=8.6-1.75*t; ph=t*1.9; f,b=runcycle(ph,.34,.08); p.pose(x,-1,0,math.pi,lean=.24,bob=b*.6,feet=f,Rr=(.17,-.13,.13),L=(.17,.13,.12),Rk='grip',Lk='grip',head=(0,-.1,.05*math.sin(6.28*ph)),brow=.5,btilt=.5,skirt=(-.2-.06*math.sin(12.5*ph),0))
    h=(p.HM[0]@Vector((.05,0,0))+p.HM[1]@Vector((.05,0,0)))/2; G['B'].put(T(h.x-.06,h.y,h.z+.03)@Rx(.06*math.sin(12.5*ph))); cam((x-2.5,-3.5,1.15),(x-.15,-1,.82),42,3,p.headworld()); key((x-2.5,-3,2.2),(x,-1,.9),30); breath(p,t,1,.6,(-1,0,0)); flakes(t+13); fp(prints(lambda d:(8.6-d,-1,math.pi),0,1.75*t,.45,.06),('P4',int(t*4)))
@shot('P5',2.5,1)
def _(t):
    mood('past'); train(0); door(.4); clock(11,59,57); p=A['young']; q=smooth(.5,.8,t); w=smooth(1.3,1.9,t)
    p.pose(*PM,yaw=YAW-.35,head=(lerp(.95,-.55,q)*(1-w*.8),-.12*q*(1-w),0),brow=.7,btilt=.5,mouthw=w,Rk='grip',whistle=w>.55,lid=blink(t,(.55,),.0 if t<2 else .45))
    cam((-.35,-1.55,1.45),(-1.14,.45,1.33),58,2.2,p.headworld()); key((1.0,-2.0,2.1),(-1.2,.45,1.35),24); flakes(t+16)
@shot('P6',1.5,1)
def _(t):
    mood('past'); train(0); door(.4); clock(11,59,tick(t+.5,59) if t>=.5 else 59); cam((-3.15,-2.2,2.86),(-3.2,-.45,2.92),70,2.2); flakes(t+18)
@shot('P7',1.5,1)
def _(t):
    mood('past'); train(0); door(.4); clock(0,0,0); p=A['young']; b=t>.25
    p.pose(*PM,yaw=YAW-.35,mouthw=1,Rk='grip',whistle=True,lid=1 if b else .4,brow=-.3,head=(.15,-.12 if b else 0,0)); cam((-.05,-1.75,1.4),(-1.05,.45,1.3),50,2.2,p.headworld()); key((1.0,-2.0,2.1),(-1.2,.45,1.35),24); flakes(t+20)
    if b:
        a=min(1,(t-.25)/.8); q=p.headworld((.30,0,.10)); [G['F'].add(q+Vector((.10*k*a+.02,-.22*a-.05*k,.05*k*a)),.045*(1+k*.5)*a**.5*(1-.5*smooth(.7,1,a)),k+int(t*12)*.2) for k in range(3)]
@shot('P7b',1.5,1)
def _(t):
    mood('past'); train(0); door(.48*(1-smooth(.1,1.0,t))); cam((.35,-1.6,1.25),(0,1.8,1.15),34,4); key((1.5,-1.5,2.4),(0,1.8,1),14); steam(t+9); flakes(t+22)
@shot('P8',5.5,1)
def _(t):
    mood('past'); tx=-.55*t*t; train(tx); door(0); p=A['mother']; run=3.0; 
    if t<run: x=5.2-1.35*t; sp=1
    else: u=min(1,(t-run)/.7); x=5.2-1.35*run-.35*(1-(1-u)**2); sp=1-u
    ph=t*1.9 if t<run else run*1.9+.3*(1-sp); f,b=runcycle(ph,.34*max(.15,sp),.08*sp); r=smooth(1.6,2.4,t); dn=smooth(4.2,5.0,t)
    p.pose(x,.25,0,math.pi,lean=.26*sp+.10*(1-dn),bob=b*.6*sp,feet=f,L=(lerp(.17,.40,r)*(1-.55*dn),.14,lerp(.12,.36-.3*dn,r)),Rr=(.10,-.16,.05),Rk='grip' if t<3.7 else 'open',Lk='open',head=(0,-.12+.35*dn,0),brow=.6,btilt=.7,skirt=(-.18*sp,0))
    h=p.HM[1]@Vector((.06,0,0)); 
    if t<3.7: G['B'].put(T(h.x,h.y,h.z)@Ry(.2*math.sin(12*ph)*sp))
    else: 
        u=min(1,(t-3.7)/.42); z=lerp(h.z,.33,u*u); G['B'].put(T(h.x-.06,h.y-.03,z)@Ry(.25*u),True)
        for k in range(5): a=min(1,max(0,(t-3.9)/.9)); an=k*1.25+2.2; rr=(.16+.12*(k%3)+.22*(k==0))*(1-(1-a)**2); G['P'].put(k,T(h.x-.1+rr*math.cos(an)*1.5,h.y-.05+rr*math.sin(an),max(.06,lerp(.42,.06,min(1,a*2.2))))@Euler((a*4*math.sin(an),-a*5*math.cos(an),k)).to_matrix().to_4x4(),t>3.85)
    cam((3.2,-5.6,1.25),(1.0-.25*t,.6,1.0),36,3.5,(1.6,.3,.9)); key((2.5,-4.5,2.8),(1.5,.3,.8),32); steam(t,tx); flakes(t+24)
def rolling(t,young):
    x0,y0,x1,y1=1.7,-.35,PM[0]+.27,PM[1]-.17; u=1-(1-min(1,t/3.1))**2.2; x,y=lerp(x0,x1,u),lerp(y0,y1,u); L=math.dist((x0,y0),(x1,y1)); a=-(L*u)/.08; yaw=math.atan2(y1-y0,x1-x0)
    G['P'].put(0,T(x,y,.062)@Rz(yaw)@Ry(-a)@Rx(.5)); n=int(u*L/.035); setmarks([(lerp(x0,x1,k*.035/L),lerp(y0,y1,k*.035/L),.075,.075,.038) for k in range(n+1)]+[(PM[0]+.03,PM[1]+.05,.13,.10,.03),(PM[0]-.02,PM[1]-.07,.13,.10,.03)],('roll',n))
    p=A['young' if young else 'old']; return p
@shot('P9',5,1)
def _(t):
    mood('past'); train(-60,False); p=rolling(t,1); p.pose(*PM,z=-.02,yaw=YAW); cam((-.30,-1.5,.21),(-.88,.32,.155),62,2.2,(-.95,.28,.1)); key((.9,-1.6,1.4),(-1,.3,.1),9); flakes(t+30)
@shot('P10',3.5,1)
def _(t):
    mood('past'); train(-60,False); door(0); clock(0,0,8); A['young'].pose(*PM,yaw=YAW,head=(0,.35,0)); m=A['mother']; m.pose(1.15,.25,0,math.pi,lean=.12,head=(0,.4,0),crouch=0); G['P'].put(0,T(PM[0]+.27,PM[1]-.17,.06)); G['B'].put(T(1.2,.05,.33),True); [G['P'].put(k,T(1.05+.2*k-.35,-.1-.13*(k%2),.06)) for k in(1,2,3)]
    cam((3.2,-6.8,6.2+.35*t),(-.2,.6,.2),33,5.6); flakes(t+36)
# ---- tonight
@shot('T1',6)
def _(t):
    night(t); clock(11,58,tick(t,30)); u=smooth(0,6,t); p=A['old']; p.pose(-2.4,-.9,yaw=2.6-.0*t,head=(-.35,-.42,0),L=(-.16,.10,.02),Rr=(-.16,-.08,.02),lid=blink(t,(2,)))
    cam((5.4-.9*u,-10.6+1.5*u,2.15),(-1.9+.1*u,0,1.45),33,5,(-2,-.5,1)); steam(t); breath(p,t,3,1.1,(-1,.2,0)); flakes(t)
@shot('T2',5)
def _(t):
    night(t); p=A['old']; u=smooth(0,5,t); q=smooth(.8,1.5,t); s=smooth(1.9,3.2,t); tg=Vector((-8.55,-1.75,1.0)).lerp(Vector((-8.44+.0*s,-1.36,lerp(1.36,1.185,s))),q)
    p.pose(-9.02,-1.78,yaw=.85,L=None,Rr=tg,Rk='point',Rrot=(-.3,-.25-.15*s,.35),head=(-.2,.05+.12*s,0)); cam((-7.9,-3.3+.22*u,1.44),(-8.12,-1.2,1.35),41,3.5,(-8.28,-1.25,1.35)); key((-6.7,-3.0,2.5),(-8.3,-1.2,1.3),16); flakes(t+7,dens=.5)
@shot('T3',4.5)
def _(t):
    night(t); vis(W['notice'],True); p=A['old']; q=smooth(1.8,2.6,t); b=smooth(.5,.9,t)
    p.pose(-8.35,-2.15,yaw=1.45,head=(.10*math.sin(t*2)*(1-q),lerp(-.02,.42,q),0),brow=1.1*b*(1-q*.6),btilt=.15,lid=lerp(blink(t,(.45,)),.35,q),L=(lerp(.05,.25,q),lerp(.27,.04,q),lerp(-.05,.17,q)),Lk='grip',Lrot=(0,.2,-1.2) if q>.3 else None,must=.5*b)
    h=p.HM[0]
    if q>.3: G['W'].show(); G['W'].e.matrix_world=T(h@Vector((.07,0,.045)))@Rz(1.45+1.57)@Rx(-1.0); sethands(G['W'].H,11,59,tick(t,17))
    cam((-6.95,-1.25,1.45),(-8.2,-2.1,lerp(1.27,1.13,q)),39,2.4,p.headworld((.1,0,.16))); key((-6.6,-.9,2.4),(-8.3,-2.1,1.3),20); breath(p,t+1.2,3,1,(.3,1,0)); flakes(t+12)
@shot('T4',3)
def _(t):
    night(t); p=A['old']; p.pose(-2.2,-.6,yaw=-.9,L=(.27,.02,.22),Lk='open',Lrot=(math.pi*.92,-.25,-.9),head=(0,.5,0)); h=p.HM[0]@Vector((.055,0,-.045)); w=G['W']; w.show(); w.e.matrix_world=T(h.x,h.y,h.z+.02)@Rz(-.15)@Rx(-.55)@Matrix.Scale(1.25,4); sethands(w.H,11,59,tick(t,33))
    cam((h.x-.10,h.y-.62,h.z+.42-.02*t),(h.x,h.y,h.z+.03),46,2.8,(h.x,h.y-.02,h.z+.04)); key((h.x+.9,h.y-1.0,h.z+1.2),h,7,size=.7); flakes(t+16,dens=.4,cull=.5)
@shot('T5',4.5)
def _(t):
    night(t); clock(11,59,tick(t,38)); p=A['old']; q=smooth(.4,1.1,t); p.pose(*PM,yaw=YAW,head=(lerp(-.2,.62,q),0,0),lid=blink(t,(3,))); fq=smooth(1.4,2.3,t); f=p.headworld().lerp(Vector((9.4,-1,1.4)),fq)
    cam((-2.75,1.2,1.62),(3.0,-.55,1.28),38,2.0,f); breath(p,t+1.8,3,1.1,(1,-.2,0)); flakes(t+20)
@shot('T6',3)
def _(t):
    night(t); clock(11,59,tick(t,46)); p=A['old']; q=smooth(.5,1.2,t); w=smooth(1.6,2.4,t); p.pose(*PM,yaw=YAW-.35,head=(lerp(.9,.1,q),lerp(0,.25,q)*(1-w),0),lid=lerp(blink(t,(.3,)),.5,q),brow=.3,btilt=.45,mouthw=w,Rk='grip',whistle=w>.55,must=-.4*q)
    cam((-.25-.1*t/3,-1.9,1.42),(-1.13,.45,1.27),50,2.2,p.headworld()); key((1.2,-2.2,2.2),(-1.2,.45,1.3),26); breath(p,t,3,1); flakes(t+25)
def girlrun(s0,rate,t,yaw=math.pi,loose=0):
    g=A['girl']; s=s0-rate*t; x,z=stairpos(s); ph=s*.5; f,b=runcycle(ph,.36,.15); L,Rr=runarms(g,ph,.12)
    f=[(a,max(c,0)+ (.0),d) for a,c,d in f]; z0=.24*(math.floor(s)+1); fz=s-math.floor(s); zz=max(0,z0+.24*smooth(0,1,fz))+.02
    g.pose(x,GY,zz,yaw,lean=.16,bob=b,feet=f,Rr=Rr,L=(.02,.25,.10+.03*math.sin(12.6*ph)),Lk='grip',Rk='open',head=(0,.05,0),brow=.5,btilt=.4,mouth=.9+.3*math.sin(12*ph),skirt=(-.15,0),tail=((-1,.1,.25),ph*7,.09)); h=g.HM[0]@Vector((.06,0,0)); G['B'].put(T(h.x,h.y,h.z)@Rx(.25*math.sin(6.28*ph))@Ry(.3*math.sin(12.6*ph)),loose>0); return x,zz
@shot('T7',3)
def _(t):
    night(t,.48); clock(11,59,50); x,z=girlrun(15.0,3.1,t); cam((6.9,-3.5,.75),(lerp(12.6,10.6,smooth(0,3,t)),-1,lerp(3.4,2.3,smooth(0,3,t))),46,3.2,(x,GY,z+.8)); key((8.5,-4.2,3.6),(11,-1,2.3),40); breath(A['girl'],t,.9,.5,(-1,0,.1)); flakes(t+30)
@shot('T8',2)
def _(t):
    night(t); clock(11,59,tick(t,53)); p=A['old']; q=smooth(.15,.4,t); c=smooth(1.2,1.5,t); p.pose(*PM,yaw=YAW-.35,head=(lerp(lerp(.1,.95,q),-.6,c),-.1*c,0),brow=1.4*q,btilt=.5*q,lid=0 if t>.15 else .45,mouthw=1-.25*q,Rk='grip',whistle=q<.3,must=.9*q)
    cam((-.35,-1.35,1.43),(-1.14,.45,1.33),56,2.2,p.headworld()); key((1.2,-2.0,2.1),(-1.2,.45,1.35),24); flakes(t+34)
@shot('T9',2)
def _(t):
    night(t); clock(11,59,tick(t,55)); cam((-3.6,-3.0,2.45),(-3.2,-.45,2.6),62,2.5); flakes(t+36)
@shot('T10',2.5)
def _(t):
    night(t,.4); x,z=girlrun(8.2,3.0,t); cam((5.4,-1.7,.95),(x,GY,z+.62),62,2.4,(x-.1,GY,z+1.0)); key((5.8,-2.6,2.6),(x,-1,z+.8),30); flakes(t+38)
@shot('T11',2)
def _(t):
    night(t,lerp(.48,.20,smooth(.2,2.0,t))); p=A['old']; p.pose(*PM,yaw=YAW+.9,head=(.25*math.sin(0)+lerp(-.35,.0,smooth(.3,.7,t)),0,0),brow=1,btilt=.7,mouthw=.8,Rk='grip',must=.4)
    cam((-2.5,-1.6,1.42),(-.35,1.4,1.2),42,2.6,(0,1.8,1.2)); key((-1.8,-2.2,2.3),(-1.0,.6,1.2),14); steam(t+5); flakes(t+42)
@shot('T12',1.5)
def _(t):
    night(t,.2); u=.55*min(1,t/1.35)**1.1; x,z=girl_leap(u); bundle_leap(u,u>.10); fly(u); cam((7.6,-5.0,1.0),(8.15-.45*u,-1,1.05),42,2.8,(7.9,-1.1,1.1)); key((6.3,-3.8,2.8),(8,-1,1),34); flakes(TF-1.5+t)
@shot('T13',2.5)
def _(t):
    s=tick(t,58) if t<1.3 else 59+.02*math.sin(t*50)*(t<1.7); night(t); 
    if t>=1.1: mood('frozen')
    clock(11,59,s); cam((-3.18,-2.35,2.82),(-3.2,-.45,2.85),62,2.4); flakes(TF-1.1+min(t,1.1),cull=.6)
# ---- leap second
@shot('L1',7)
def _(t):
    frozen_world(t,0); x,z=girl_leap(.55); bundle_leap(.55); fly(.55); u=smooth(-.5,7.2,t); a=lerp(math.radians(-112),math.radians(-187),u); r=lerp(3.6,2.75,u); c=Vector((7.85,-1.12,1.12)); cam((c.x+r*math.cos(a),c.y+r*math.sin(a),lerp(1.55,.72,u)),c,34,3.2,(7.85,-1.1,1.1)); key((5.4,-2.6,3.0),(7.9,-1,1.1),42,'#d8e6ff')
@shot('L2',5.5)
def _(t):
    frozen_world(t,0); clock(11,59,59.03); p=A['old']; w=1-smooth(1.6,2.3,t); q=smooth(2.5,3.0,t); q2=smooth(3.9,4.4,t); p.pose(*PM,yaw=YAW-.35,head=(lerp(lerp(.25,-.75,q),.85,q2),lerp(0,-.15,q),0),lid=blink(t,(.7,1.15,3.6)),brow=.5+.9*smooth(1.2,1.4,t),btilt=.3,mouthw=.92*w,Rk='grip' if w>.3 else 'open',must=.4)
    G['F'].i=20; G['F'].add(p.headworld((.42,.10,.10)),.055,1.); cam((-.15,-2.05,1.42),(-1.05,.45,1.25),46,2.4,p.headworld()); key((1.2,-2.2,2.3),(-1.2,.45,1.3),24,'#e6eeff')
@shot('L3',3.5)
def _(t):
    frozen_world(t,0); p=A['old']; q=smooth(.3,1.0,t); s=smooth(1.2,2.3,t); hand_=Vector((lerp(-1.02,-.80,q)+.17*s,.02,1.17)); p.pose(*PM,yaw=YAW+.2,Rr=hand_,Rk='point',Rrot=(0,0,.45),head=(.2,.1,0),brow=1)
    tip=p.HM[1]@Vector((.165,-.028,-.012)); r=np.random.RandomState(3); P=W['flakes'].data; n=16; v=np.empty(NF*3,np.float32); P.attributes['position'].data.foreach_get('vector',v); v=v.reshape(-1,3).astype(float); v[(np.abs(v-[-.6,-.1,1.17])<[.5,.4,.3]).all(1)]=(0,0,-20); v[((v-np.array(tip))**2).sum(1)<.02]=(0,0,-20)
    base=np.array([-.80+.17*.0+.175*math.cos(.45+YAW+.2),.02+.175*math.sin(YAW+.65),1.158])
    big=np.argsort(-W['f_rad'])[:n]; pts=base+r.normal(size=(n,3))*np.array([.30,.12,.13]); pts[1:][np.abs(pts[1:]-base).max(1)<.05]+=.09; v[big]=pts; e=np.array(p.HM[1]@Vector((.182,-.028,-.012))); v[big[0]]=e if s>0 else base; P.attributes['position'].data.foreach_set('vector',v.astype(np.float32).ravel()); P.update_tag()
    cam((-.42,-1.05,1.24),(-.60,.0,1.165),58,2.0,(-.62,0,1.165)); key((.4,-1.2,1.9),(-.6,0,1.16),7,'#fff0dc',.6)
@shot('L4',3.5)
def _(t):
    frozen_world(t,0); clock(11,59,59.05+.30*smooth(0,3.5,t)+.012*math.sin(t*37)); cam((-3.2,-1.75+.08*t,2.93),(-3.2,-.45,2.955),75,2.2)
def walkold(d,cy=.70,**k):
    x,y,yaw=onpath(d); ph=d/cy; p=A['old']; f=walkfeet(ph); a=math.sin(6.28*ph)*.09; q=dict(lean=.04,bob=.012*math.cos(12.57*ph),feet=f,L=(.02-a,.27,-.04),Rr=(.02+a,-.27,-.04)); q.update(k); p.pose(x,y,0,yaw,**q); fp(prints(onpath,0,d,.35),('w',int(d/.12))); return x,y,yaw
@shot('L5',5.5)
def _(t):
    d=.3+.72*t; frozen_world(t,d+.22,box=FD); clock(11,59,59.4); q=.5+.5*math.sin(t*1.3); x,y,yaw=walkold(d,head=(lerp(-.5,.55,q),-.12,0),brow=.9,lid=blink(t,(2.2,5)),Rr=(.2,-.30,.12),Rk='open'); cam((x+2.9,-3.9,2.45),(x-.15,y+.05,.85),36,3.2,(x,y,1)); key((x+1.5,-3.8,2.8),(x,y,1),26,'#d8e6ff')
@shot('L6',4.5)
def _(t):
    d=5.2+.62*t; x,y,yaw=onpath(d); cam((.95+.16*t,-.60,1.08),(7.5,-1.06,.98),34,4.5,(x,y,1)); frozen_world(t,d+.22,box=FD); walkold(d); G['x']=1; girl_leap(.55); bundle_leap(.55); fly(.55); key((3.0,-1.2,3.2),(5,-1,.8),20,'#d8e6ff')
def two(t,d,skip=(),**k):
    frozen_world(t,d+.22); r=walkold(d,**k); girl_leap(.55); fly(.55,skip=skip); return r
@shot('L7',5)
def _(t):
    d=min(PL-.42,PL-1.35+.72*t); m=smooth(1.2,1.8,t); u=smooth(0,5,t); two(t,d,head=(0,-.30*m,.08*m),brow=.8*m,btilt=.55*m,lid=blink(t,(2.4,))); bundle_leap(.55); cam((6.2,-4.6+.5*u,1.05),(7.15,-1.05,1.02),40,2.6,(7.2,-1.05,1.2)); key((5.6,-3.6,2.7),(7.3,-1,1.1),34,'#e6eeff')
@shot('L8',1.2,1)
def _(t):
    mood('past'); train(-3-3*t); door(0); p=A['mother']; p.pose(1.15,.25,0,math.pi,lean=.2,L=(.42,.12,.40),Lk='open',Rr=(.1,-.16,.05),Rk='grip',head=(0,-.12,0),brow=.6,btilt=.7); h=p.HM[0]@Vector((0,0,0)); cam((h.x-.55,-1.7,1.05),(h.x+.12,.25,.98),50,2,h); key((.2,-1.8,2.2),(1,.2,1),16); flakes(t+27)
@shot('L9',5.5)
def _(t):
    d=PL-.42; q=smooth(.4,1.2,t); tk=t>1.35; b=smooth(1.4,2.2,t); dn=smooth(3.6,4.4,t); x0=lerp(9,7.05,.55); tgt=Vector((x0+FLY[4][0]+.15,GY+FLY[4][1],.42+FLY[4][2]-.12))
    x,y,yaw=onpath(d); rest=Vector((x+.05,y-.26,.60)); near=Vector((x+.31,y-.08,1.02)); g=rest.lerp(tgt+Vector((-.07,-.02,-.055)),q).lerp(near,b)
    two(t,d,skip=(4,) if tk else (),Rr=g,Rk='open' if not tk else 'grip',Rrot=(math.pi,-.25,0) if q>.05 else None,head=(lerp(.25*q,-.0,b)-.18*b,lerp(-.18,.34,b)*(1-.8*dn),.0),brow=.7,btilt=.4*(1-b),lid=blink(t,(3.2,),.12*b),arc=3.0<t<3.9,must=1.0*smooth(2.3,2.8,t))
    if tk: h=A['old'].HM[1]@Vector((.065,0,-.075)); G['P'].put(4,T(h.x,h.y,h.z)@Rz(.4))
    bundle_leap(.55); cam((6.55,-3.3,1.28),(6.98,-1.05,1.16),50,2.4,(6.8,-1.1,1.2)); key((5.6,-3.2,2.5),(6.9,-1,1.2),24,'#e6eeff')
@shot('L9b',4.5)
def _(t):
    frozen_world(t,PL); c=Vector((7.45,-1.55,.62)); n=min(7,1+int(t/.36)); cl=t>=3.0; p=A['old']; g=T(c.x,c.y,c.z+.33); w=smooth(2.5,3.0,t); a=.02*math.sin(t*20)*(2.3<t<3.4)
    p.pose(6.98,-1.42,0,-.15,lean=.28,crouch=.08,L=Vector((c.x-.02+a,c.y+lerp(.24,.07,w),c.z+lerp(.18,.36,w))),Rr=Vector((c.x-.02-a,c.y-lerp(.24,.07,w),c.z+lerp(.18,.36,w))),Rk='grip' if w>.5 else 'open',Lk='grip' if w>.5 else 'open',Lrot=(0,.3,-.7),Rrot=(0,.3,.7),head=(0,.35,0)); G['B'].put(g,not cl)
    if not cl:
        for k in range(n): a2=k*2.4; r=.075 if k<4 else .05; dr=max(0,1-(t-k*.36)/.17) if k>0 else 0; G['P'].put(k,T(c.x+r*math.cos(a2),c.y+r*math.sin(a2),c.z+.10+.075*(k//4)+.22*dr+.02*(k%2))@Euler((k,k*.6,k*2)).to_matrix().to_4x4())
    cam((c.x+.55,c.y-1.35,c.z+.85),(c.x-.02,c.y,c.z+.22),46,2.8,(c.x,c.y,c.z+.22)); key((c.x+.8,c.y-1.4,2.3),c,13,'#fff0dc',.8)
@shot('L10',4)
def _(t):
    d=PL-.42; al=smooth(2.5,2.8,t); pt=smooth(.3,.9,t)*(1-smooth(1.6,2.2,t)); two(t,d,skip=range(9),Rr=(lerp(.05,.36,pt),-.18,lerp(0,.12,pt)),head=(lerp(0,1.5,al)*.9,-.22*(1-al),0),brow=.8+.6*al,btilt=.3,arc=.9<t<1.9,must=.8*(1-al),twist=.5*al); h=bundle_leap(.55,False); G['B'].put(T(h.x,h.y,h.z)@Rx(.1)); 
    for k in range(7): G['P'].put(k,T(0,0,-9),False)
    cam((6.2,-4.0,1.1),(7.12,-1.05,1.02),38,2.6,(7.1,-1.05,1.2)); key((5.6,-3.6,2.7),(7.3,-1,1.1),34,'#e6eeff')
@shot('L11',2.5)
def _(t):
    frozen_world(t,PL,.12); clock(11,59,59.72+.12*smooth(0,2.5,t)+.02*math.sin(t*41)); cam((-3.2,-1.35+.06*t,2.99),(-3.2,-.45,3.0),80,2.2)
@shot('L12',3)
def _(t):
    u=smooth(0,2.6,t); cam((6.4-.9*u,-1.02,1.32),(0.0,1.5,1.12),lerp(32,64,u),4,(0,1.8,1.1)); frozen_world(t,PL,lerp(.15,.12,t/3),box=FD); clock(11,59,59.85); fp(prints(onpath,0,PL,.35),'full')
@shot('L13',4)
def _(t):
    d=PL-.5-1.45*t; x,y,yaw=onpath(d); ph=t*1.75; f,b=runcycle(ph,.5,.15); p=A['old']; frozen_world(t,PL,.12,box=FD); clock(11,59,59.9); L,Rr=runarms(p,ph,.15); p.pose(x,y,0,yaw+math.pi,lean=.36,bob=b*1.5,feet=f,L=L,Rr=Rr,Lk='grip',Rk='grip',head=(0,-.05,.06*math.sin(6.28*ph)),brow=.8,btilt=.8,skirt=(-.25-.08*math.sin(12.6*ph),0),must=.6*math.sin(12.6*ph)); fp(prints(onpath,0,PL,.35),'full')
    cam((x-2.6,y-2.6,.75),(x-.15,y,.80),33,2.8,p.headworld()); key((x-2.2,y-2.6,2.5),(x,y,1),30,'#e6eeff'); G['F'].i=20; [G['F'].add(p.headworld((.30-.0*k,0,.08))+Vector((.55*k*.6,.02,.05*k)),.05*(1-.2*k),k+int(t*3)) for k in range(3)]
def at_door(t,watch_y,hand=True,gap=.11,lean=.2,**k):
    p=A['old']; w=G['W']; w.show(); c=Vector((0,watch_y,1.12)); w.e.matrix_world=T(*c)@Matrix.Scale(1.35,4); p.pose(-.47,lerp(.76,1.24,smooth(1.15,1.8,watch_y)),0,1.0,lean=lean,Rr=c+Vector((-.09,-.10,-.02)),Rk='grip',Rrot=(math.pi/2,0,.25),**k); return p,c
@shot('L14',4)
def _(t):
    frozen_world(t,PL,.105); clock(11,59,59.95); q=smooth(2.6,3.2,t); look=1-q; y=lerp(.95,1.05,q); p,c=at_door(t,y,brow=.6,btilt=.6,head=(-.35,.30*look,0),lid=lerp(blink(t,(1.2,)),1,0) if t<2 else .25*look,must=-.3); sethands(G['W'].H,11,59,59.95)
    cam((1.35-.12*t,-.55,1.42),(-.18,1.25,1.22),42,2.4,lerp(1,1,1) and c.lerp(p.headworld(),smooth(.7,1.2,t)*(1-smooth(2.4,2.8,t)))); key((1.4,-1.0,2.2),(-.2,1,1.2),12,'#fff0dc')
@shot('L15',1.5)
def _(t):
    q=smooth(.15,.5,t); frozen_world(t,PL,lerp(.105,.076,smooth(.5,1.4,t))); p,c=at_door(t,lerp(1.1,1.80,q),lean=.2+.22*q,brow=-.2,btilt=.2); sethands(G['W'].H,11,59,59.97); cam((.55,.15,1.32),(0,1.75,1.13),46,2.4,(0,1.75,1.12)); key((1.2,-.4,2.0),(0,1.7,1.1),7,'#fff0dc')
@shot('L16',1)
def _(t):
    frozen_world(t,PL,.1); clock(11,59,59.97 if t<.5 else 60); 
    if t>=.5: mood('night'); clock(0,0,0)
    cam((-3.2,-1.2,3.0),(-3.2,-.45,3.0),80,2.2)
# ---- return
@shot('R1',2)
def _(t):
    c=.0; g=.076-.016*smooth(0,.12,t)+.006*math.sin(t*60)*math.exp(-t*6) if t<.75 else lerp(.060,.48,smooth(.75,1.2,t)); night(t,g); w=G['W']; w.show(t>.08); fall=max(0,t-.82); z=max(.045,1.12-3.4*fall*fall); w.e.matrix_world=T(-.12*min(1,fall/.56),1.80-.75*min(1,fall/.56),z)@Rx(-.05-9*min(fall,.56))@Rz(.35*min(1,fall/.56))@Matrix.Scale(1.35,4)@Matrix.Diagonal((1-.22*smooth(0,.12,t),1,1.04,1)); sethands(w.H,0,0,0)
    r=np.random.RandomState(1)
    for i,s in enumerate(G['shards']):
        v=r.normal(size=3); tt=max(0,t-.05); s.hide_render=t<.05; s.location=(v[0]*.35*tt,1.74-abs(v[1])*.9*tt-.03,1.14+v[2]*.4*tt+.4*tt-2.2*tt*tt); s.rotation_euler=(tt*9*v[0],tt*8,i)
    v_=smooth(.85,1.4,t); cam((.42,.10,1.30),(0,lerp(1.75,1.70,v_),lerp(1.08,.90,v_)),38,3.2,(0,1.78,1.1)); key((1.2,-.4,2.0),(0,1.7,1.1),8); flakes(TF+t)
@shot('R2',2.5)
def _(t):
    night(t,.48); g=A['girl']; 
    if t<.55: u=.55+.45*(t/.55); x,z=girl_leap(u)
    else:
        a=t-.55; q=min(1,a/.9); x=7.05-1.1*(1-(1-q)**2); c=.12*math.exp(-((a-.12)/.16)**2); f,b=runcycle(q*1.1+.1,.3*(1-q)+.02,.10*(1-q)); g.pose(x,GY,0,math.pi+.5*smooth(.9,1.5,a),lean=.30*(1-q)+.05,crouch=c,bob=b*(1-q),feet=f,Rr=(.16,-.22,.12+.12*(1-q)),L=(.10,.22,.02),Lk='grip',brow=1.0,btilt=.2,mouth=1.2,tail=((-1+q,.1,.5-1.2*q),t*7,.07),head=(0,.0+.3*smooth(1.0,1.5,a),0))
    h=g.HM[0]@Vector((.06,0,0)); G['B'].put(T(h.x,h.y,max(.36,h.z))@Ry(.5*math.exp(-t*2)*math.sin(t*9))); 
    if .5<t<1.3: a=(t-.5)/.8; [G['F'].add((7.05-.2*k+.1,GY-.15+.1*(k%3),.05+.18*a),.07*(1-a)*(1+.3*(k%2)),k) for k in range(5)]
    cam((6.9,-4.9,.95),(7.5-.85*smooth(.2,1.5,t),-1,.82),39,2.8,(7.1,-1.1,1)); key((5.8,-3.8,2.8),(7,-1,1),34); fp(prints(onpath,0,PL,.35),'full'); flakes(TF+2+t)
@shot('R3',3)
def _(t):
    night(t,.48); g=A['girl']; q=smooth(1.4,1.8,t); r=smooth(.2,.7,t); g.pose(5.95,GY,0,math.pi+.75,Rr=(lerp(.12,.24,r),-.08,lerp(.02,.16,r)),Rk='grip',L=(lerp(.05,.24,r),.10,lerp(0,.12,r)),head=(lerp(-.1,-.75,q),lerp(.45,-.02,q),.12*(1-q)),brow=1.1,btilt=.25,lid=blink(t,(.9,1.15)),mouth=.7 if q<.5 else 1.1,tail=((-.25,.1,-.95),t*2,.02)); h=(g.HM[1]@Vector((.05,0,0))); G['B'].put(T(h.x,h.y,h.z))
    cam((4.35,-2.75,1.05),(5.85,-1.05,.82),46,2.3,g.headworld()); key((3.9,-2.6,2.2),(5.9,-1,1),20); fp(prints(onpath,0,PL,.35),'full'); flakes(TF+5+t)
@shot('R4',4)
def _(t):
    night(t,.48); g=A['girl']; clock(0,0,1); p=A['old']; k=smooth(2.7,3.1,t); p.pose(*PM,yaw=YAW-.2,mouthw=1,Rk='grip',whistle=True,head=(.55*k,0,0),lid=blink(t,(1.4,)),brow=.9*k,must=.5*k)
    if t<2.3: u=t/2.3; x=lerp(5.2,.35,u); y=lerp(-1,1.0,smooth(.35,1,u)); ya=math.pi-.55*smooth(.2,.9,u); ph=t*2.4; f,b=runcycle(ph,.44,.15); L,Rr=runarms(g,ph,.12); g.pose(x,y,0,ya,lean=.22,bob=b,feet=f,Rr=Rr,L=(.04,.24,.10),Lk='grip',brow=.5,btilt=.3,mouth=1,tail=((-1,.1,.25),ph*7,.09),skirt=(-.15,0))
    else: u=min(1,(t-2.3)/.5); g.pose(lerp(.35,.05,u),lerp(1.0,2.45,u),.06*u+.42*u*(1-u)*1.6,math.pi/2+.25*(1-u),lean=.15*(1-u),feet=((.12*(1-u),0,0),(-.15*(1-u),.06*(1-u),.4*(1-u))),L=(.08,.22,.05),Lk='grip',tail=((-1+u,.1,.3-1.2*u),t*7,.05),brow=.4)
    h=g.HM[0]@Vector((.06,0,0)); G['B'].put(T(h.x,h.y,max(.36,h.z))@Ry(.2*math.sin(t*15)*(t<2.3))); cam((-2.9,-4.2,1.35),(.55,.8,1.0),36,3.6,(-.5,.6,1.1)); key((-1.8,-3.6,2.8),(-.5,.6,1),30); fp(prints(onpath,0,PL,.35),'full'); steam(t); flakes(TF+9+t)
@shot('R5',4)
def _(t):
    night(t,.48); g=A['girl']; q=smooth(.3,.9,t); sm=t>1.5; g.pose(0,2.25,.06,lerp(math.pi/2,-math.pi/2-.30,q),Rr=(.17,-.09,.14),L=(.17,.09,.13),Rk='grip',Lk='grip',head=(-.15*q,-.05+.28*math.exp(-((t-2.6)/.3)**2),0),lid=blink(t,(1.3,)),smile=sm,mouth=None if sm else .7,brow=.6,arc=2.3<t<3.0,tail=((-.25,.1,-.95),0,.02)); h=(g.HM[0]@Vector((.05,0,0))+g.HM[1]@Vector((.05,0,0)))/2; G['B'].put(T(h.x,h.y,h.z)@Rz(1.4))
    s=smooth(2.9,3.4,t); p=A['old']; p.pose(*PM,yaw=.85,Rr=(lerp(.05,.17,s),lerp(-.27,-.20,s),lerp(-.03,.70,s)),Rk='open',head=(0,0,0)); cam((-1.0,-1.65,1.45),(-.38,1.9,1.12),40,2.6,g.headworld().lerp(p.headworld(),.0)); key((.9,.3,2.2),(0,2.2,1.0),9); flakes(TF+13+t)
@shot('R6',2)
def _(t):
    night(t,0); clock(0,0,tick(t,1)); p=A['old']; b=t>.5; p.pose(*PM,yaw=YAW-.35,mouthw=1,Rk='grip',whistle=True,arc=b,brow=.3,must=1,head=(.1,-.18 if b else 0,0)); cam((-.25,-1.9,1.42),(-1.05,.45,1.29),50,2.2,p.headworld()); key((1.2,-2.2,2.2),(-1.2,.45,1.35),26); flakes(TF+17+t)
    if b: a=min(1,(t-.5)/1.0); q=p.headworld((.30,0,.10)); [G['F'].add(q+Vector((.12*k*a+.02,-.25*a-.05*k,.06*k*a)),.05*(1+k*.5)*a**.5*(1-.5*smooth(.7,1,a)),k+int(t*12)*.2) for k in range(4)]
@shot('R7',5)
def _(t):
    tx=-.33*max(0,t-.3)**2; mood('night'); train(tx); door(0); clock(0,0,5); g=A['girl']; w=math.sin(t*7); g.pose(1.62+tx,2.45,.18,-math.pi/2-.15,L=(.16,.20+.09*w,.42),Lk='open',Lrot=(.5*w,-1.35,0),Rr=(.1,-.2,.1),smile=True,arc=t>2.2,head=(0,0,.10*w),brow=.6,tail=((-.25,.1,-.95),0,.02))
    q=smooth(1.6,2.4,t); p=A['old']; p.pose(*PM,yaw=lerp(.9,1.5,smooth(1.5,3.5,t)),Rr=(lerp(.05,.20,q),lerp(-.27,-.34+.05*math.sin(t*5)*q,q),lerp(-.03,.72,q)),Rk='open',Rrot=(0,-1.35,0) if q>.6 else None,head=(lerp(-.3,.3,smooth(1,4,t)),0,0)); cam((-1.7,-3.3,1.5),(-.1,1.6,1.2),40,2.8,(.3,2.0,1.2)); key((-.2,-2.6,2.7),(-.9,.6,1.2),16); key((1.4+tx,.6,2.0),(1.6+tx,2.4,1.1),9); steam(t,tx); flakes(TF+20+t)
@shot('R8',5)
def _(t):
    tx=-15.5-2.2*t-.45*t*t; mood('night'); train(tx); door(0); clock(0,0,tick(t,11)); p=A['old']; p.pose(*PM,yaw=2.75,Rr=(.2,-.34,.72*(1-smooth(2.5,3.6,t))),Rk='open',Rrot=None,head=(0,-.05,0)); cam((2.6,-1.35,1.55),(-3.2,.75,1.35),36,2.8,(-1.2,.45,1.3)); key((.5,-2.5,2.6),(-1.2,.4,1.2),10); steam(t,tx); flakes(TF+26+t)
# ---- after
def rest_watch(): 
    w=G['W']; w.show(True); w.e.matrix_world=T(-.12,1.05,.045)@Rz(.35)@Rx(-1.35)@Matrix.Scale(1.35,4)@Matrix.Diagonal((.78,1,1.04,1)); sethands(w.H,0,0,0)
@shot('A1',3.5)
def _(t):
    mood('night'); train(-60,False); rest_watch(); r=np.random.RandomState(7)
    for i,s in enumerate(G['shards']): s.hide_render=False; s.location=(-.12+r.normal()*.10,.98+r.normal()*.06,.025); s.rotation_euler=(r.uniform(1,2),r.uniform(0,3),i)
    cam((.18-.02*t,.35,.40),(-.11,1.05,.07),46,2.6,(-.12,1.0,.06)); key((.9,.2,1.0),(-.1,1,.05),3.2,size=.6); setmarks([(-.12,1.05,.11,.10,.03)],'a1'); flakes(TF+32+t,cull=.45)
@shot('A2',5)
def _(t):
    mood('night'); train(-60,False); p=rolling(t,0); p.pose(*PM,z=-.02,yaw=YAW,head=(.3,.5,0)); cam((-.30,-1.5,.21),(-.88,.32,.155),62,2.2,(-.95,.28,.1)); key((.9,-1.6,1.4),(-1,.3,.1),9); flakes(TF+36+t)
@shot('A3',5)
def _(t):
    mood('night'); train(-60,False); clock(0,0,tick(t,24)); q=smooth(.6,1.8,t)-smooth(2.3,3.4,t); got=t>2.05; b=smooth(2.3,3.4,t); p=A['old']; pp=Vector((PM[0]+.27,PM[1]-.17,.06))
    tg=Vector((PM[0]+.18,PM[1]-.3,.60)).lerp(pp+Vector((-.05,-.03,.07)),smooth(.6,1.8,t)).lerp(Vector((PM[0]+.17,PM[1]-.24,1.03)),b)
    wipe=.03*math.sin(t*14)*(t>3.5); p.pose(*PM,yaw=YAW,lean=1.0*q,crouch=.27*q,Rr=tg,Rk='grip' if got else 'open',Rrot=(math.pi,.35*q-.1,0) if (got and b>.5) else None,L=Vector((PM[0]+.27+wipe,PM[1]-.16,1.12)) if b>.8 else (.22*q+.03,.22,.0-.05*q),head=(0,.30*q+.40*b,0),brow=.5,btilt=.4,lid=.25*b+.3*q,must=.4*b); h=p.HM[1]
    G['P'].put(0,(T(*(h@Vector((.065,0,-.075)))) if got else T(*pp)))
    cam((.75,-2.55,1.0),(-1.0,.35,lerp(.90,1.0,b)),36,2.6,(-1.0,.35,.9)); key((1.0,-2.0,2.4),(-1.1,.4,.9),22); rolling_marks(); flakes(TF+41+t)
def rolling_marks():
    x0,y0,x1,y1=1.7,-.35,PM[0]+.27,PM[1]-.17; L=math.dist((x0,y0),(x1,y1)); n=int(L/.035); setmarks([(lerp(x0,x1,k*.035/L),lerp(y0,y1,k*.035/L),.075,.075,.038) for k in range(n+1)],'rm')
@shot('A4',8)
def _(t):
    mood('night'); train(-60,False); clock(0,4,tick(t,10)); p=A['old']; up=smooth(2.6,3.4,t)*(1-smooth(4.0,4.6,t)); ch=4.2<t<7.0; bx,by=-5.75,-.30
    tr=(lerp(.27,.235,up),-.035,lerp(.13,.445,up)); tl=(lerp(.27,.235,up),.045,lerp(.11,.42,up)); p.pose(bx,by,0,-math.pi/2,crouch=.10,lean=.05,Rr=tr,L=tl,Rk='open',Lk='open',Rrot=(math.pi*.75,-.2,.5),Lrot=(-math.pi*.75,-.2,-.5),feet=((.30,0,0),(.30,0,0)),head=(0,lerp(.35,-.0,smooth(2.4,3.0,t))-.06*up-.12*smooth(5.6,6.4,t),0),arc=t>4.3,lid=blink(t,(1.5,),.25*(1-smooth(2.4,3,t))),brow=.6,btilt=.35*(1-up),must=(.5+.5*math.sin(t*13) if ch else .9*smooth(6.8,7.2,t)),skirt=(-.55,0))
    q=(p.HM[0]@Vector((.05,0,0))+p.HM[1]@Vector((.05,0,0)))/2; G['P'].put(0,T(q.x,q.y-.005,q.z+.035)@Rx(.25)); G['bite'].hide_render=t<3.9; G['bite'].location=(q.x+.035,q.y-.068,q.z+.062); G['bite'].rotation_euler=(-.7,0,.45); cam((-4.95+.12*t/8,-3.5+.25*t/8,1.15),(-5.45,-.3,.98),42,2.6,p.headworld()); key((-3.9,-3.0,2.6),(-5.7,-.3,1),24); breath(p,t+1.4 if t<3 else t+.5,3.2,1.1,(.8,-.7,0)); flakes(TF+46+t)
@shot('A5',7)
def _(t):
    mood('dawn'); train(-60,False); vis(G['crate'],True); a=smooth(1.6,2.6,t); b=smooth(3.2,3.7,t); rel=smooth(4.6,5.3,t); s=41-1*b; clock(7,31,s); an=math.radians(6*s); tip=Vector((-3.2+.42*math.sin(an),-.47,2.55+.42*math.cos(an)))
    p=A['old']; p.pose(-3.98,-.80,1.09,.18,lean=.10,Rr=Vector((-3.75,-1.05,1.75)).lerp(tip+Vector((-.085,-.085,.0)),a*(1-rel)),Rk='grip' if a>.7 and rel<.2 else 'open',Rrot=(math.pi/2,.0,.35) if a>.3 and rel<.5 else None,L=(.2,.25,.2),head=(lerp(-.05,-.75,rel),-.05,0),brow=.5,arc=t>5.6,must=.4+.5*rel,lid=blink(t,(1.0,)))
    u=smooth(0,7,t); cam((-2.35,-4.0+.35*u,2.45),(-3.45,-.5,2.42),42,3.2,(-3.4,-.6,2.5)); key((-1.5,-4,3.2),(-3.6,-.6,2.4),30,'#ffd0a8'); flakes(t,dens=.05,speed=.5)
@shot('A6',9)
def _(t):
    mood('dawn'); train(-60,False); clock(7,31,tick(t,40)); p=A['old']; p.pose(-2.3,-.55,0,.35,L=(-.16,.10,.02),Rr=(-.16,-.08,.02),head=(.1,-.1,0)); u=smooth(0,9,t); cam((-.6+.5*u,-9.6-.9*u,1.5+.25*u),(.9,0,2.75),27,5.6,(-2.5,-.4,1.5)); rolling_marks(); breath(p,t,3,1.1,(1,0,0)); flakes(t+9,dens=.04,speed=.5)
# ---- credits: the seat beside him keeps one persimmon
@shot('C1',38)
def _(t):
    mood('night'); train(-60,False); w=G['W']; w.show(True); w.e.matrix_world=T(-4.74,-.44,.562)@Rz(.30)@Rx(-1.22)@Matrix.Scale(1.35,4)@Matrix.Diagonal((.78,1,1.04,1)); sethands(w.H,0,0,0)
    G['P'].put(0,T(-5.0,-.36,.585)@Rz(.5)@Rx(.12)); u=smooth(-4,42,t); cam((-4.10-.12*u,-2.45+.12*u,1.02-.05*u),(-4.46,-.35,.665),50,2.4,(-4.9,-.42,.60)); key((-5.9,-1.9,2.0),(-5.0,-.4,.55),7,'#ffd2a0',.7); flakes(TF+70+t,speed=.8,cull=1.75)
