from kit import *
W={}
def materials():
    M={}
    M['snow']=mat('snow','#e9eef7',.65,bump=.5,bscale=9,detail=3,spec=.35)
    M['wood']=mat('wood','#5a4332',.75,bump=.4,bscale=25,col2='#3f2e24',cscale=6)
    M['dwood']=mat('dwood','#38302e',.8,bump=.4,bscale=25)
    M['iron']=mat('iron','#23303a',.5,metal=.3,bump=.15,bscale=30)
    M['green']=mat('green','#1f4a4a',.45,bump=.12,bscale=14,col2='#1a3f42',cscale=2,coat=.2)
    M['cream']=mat('cream','#e6d6b0',.5,bump=.12,bscale=14)
    M['int']=mat('int','#c99b62',.7); M['seat']=mat('seat','#7a3b34',.9,sheen=.4)
    M['dark']=mat('dark','#0e1218',.7); M['black']=mat('black','#0b0b0d',.45)
    M['brass']=mat('brass','#c89a45',.3,metal=1); M['paper']=mat('paper','#efe6cf',.9,bump=.1,bscale=40)
    M['dial']=mat('dial','#f4ecd6',.6,emit=.55,ecol='#ffe9b8'); M['ink']=mat('ink','#1a1a1e',.6); M['red']=mat('red','#c8321e',.5)
    M['bulb']=mat('bulb','#ffd890',.5,emit=9,ecol='#ffc56a'); M['win']=mat('win','#ffc870',.5,emit=1.15,ecol='#ffb55a')
    M['pine']=mat('pine','#1b3534',.95,bump=.6,bscale=20); M['stone']=mat('stone','#4c5560',.9,bump=.5,bscale=12)
    M['hill']=mat('hill','#8fa3c4',.95,bump=.3,bscale=1); M['cotton']=mat('cotton','#eef1f6',1,bump=1,bscale=22,sheen=.5,detail=2)
    M['tail']=mat('tail','#ff3a20',.4,emit=6); M['flake']=mat('flake','#ffffff',.7,emit=.10,ecol='#dfe9ff')
    M['wall']=mat('wall','#b9a98c',.9,bump=.3,bscale=10); M['tile']=mat('tile','#39424e',.8,bump=.3,bscale=10)
    M['glass']=mat('glass','#ffffff',.05)
    return M
SX0,SX1,SY0,SY1=-15,15,-3.4,1.55
class Snowtop:
    def __init__(s,M,x0,x1,y0,y1,st):
        s.xs=np.arange(x0,x1+st/2,st); s.ys=np.arange(y0,y1+st/2,st); s.X,s.Y=np.meshgrid(s.xs,s.ys,indexing='ij')
        nx,ny=s.X.shape; idx=np.arange(nx*ny).reshape(nx,ny)
        f=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
        s.base=.02*noise2(s.X*1.6,s.Y*1.6,3)+.008*noise2(s.X*7,s.Y*7,5)
        edge=np.minimum(s.Y-y0,y1-s.Y); s.base=s.base-.09*np.exp(-(edge/.08))
        s.o=mesh('snowtop',np.stack([s.X,s.Y,s.base],-1).reshape(-1,3),f,M['snow'])
        s.key=None
    def set(s,marks,key):
        """marks: list of (x,y,rx,ry,depth)"""
        if key==s.key: return
        s.key=key; z=s.base.copy()
        for (x,y,rx,ry,d) in marks:
            i0,i1=np.searchsorted(s.xs,[x-3*rx,x+3*rx]); j0,j1=np.searchsorted(s.ys,[y-3*ry,y+3*ry])
            if i0>=i1 or j0>=j1: continue
            q=((s.X[i0:i1,j0:j1]-x)/rx)**2+((s.Y[i0:i1,j0:j1]-y)/ry)**2
            z[i0:i1,j0:j1]=np.minimum(z[i0:i1,j0:j1],s.base[i0:i1,j0:j1]-d*np.exp(-q**2)+.25*d*np.exp(-(q-2)**2))
        setv(s.o,np.stack([s.X,s.Y,z],-1).reshape(-1,3))
def clockface(M,parent,r,nums=True):
    """dial in local xz-plane facing -y; returns hand empties"""
    seg=64; v=[(0,0,0)]+[(r*math.cos(2*math.pi*k/seg),0,r*math.sin(2*math.pi*k/seg)) for k in range(seg)]
    mesh('dial',v,[(0,k+1,(k+1)%seg+1) for k in range(seg)],M['dial'],parent,False)
    for k in range(60):
        a=math.radians(6*k); L=.10 if k%5==0 else .055; w=.022 if k%5==0 else .009
        rr=r*(.94-L/2); box('tick',(w*r,.006*r,L*r),M['ink'],parent,(rr*math.sin(a),-.006*r,rr*math.cos(a)),(0,a,0),0)
    if nums:
        for h in range(1,13):
            a=math.radians(30*h); text(str(h),.2*r,M['ink'],parent,(.68*r*math.sin(a),-.008*r,.68*r*math.cos(a)-.01*r),(math.pi/2,0,0),FONT_M,.002*r)
    H={}
    for nm,L,w,m,d in(('h',.45,.055,'ink',.02),('m',.72,.036,'ink',.032),('s',.84,.016,'red',.045)):
        e=empty('hand_'+nm,parent); e.location=(0,-d*r,0)
        v=[(-w*r,0,-.12*r),(w*r,0,-.12*r),(w*r*.5,0,L*r),(-w*r*.5,0,L*r)]; v+= [(x,-.012*r,z) for x,_,z in v]
        mesh(nm,v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],M[m],e,False); H[nm]=e
    ell('hub',(.05*r,.03*r,.05*r),M['red'],parent,(0,-.05*r,0)); return H
def sethands(H,hh,mm,ss):
    """hh mm set; ss float seconds"""
    H['s'].rotation_euler=(0,math.radians(6*ss),0); m=mm+ss/60; H['m'].rotation_euler=(0,math.radians(6*m),0); H['h'].rotation_euler=(0,math.radians(30*(hh+m/60)),0)
def coach(M,root,x0,L,door=None,nwin=5,H0=.05,cab=False):
    y0,y1=1.85,4.25; zf=H0; zt=2.45
    P=root
    box('floor',(L,y1-y0,.12),M['dwood'],P,(x0+L/2,(y0+y1)/2,zf-.02),bev=0)
    box('under',(L-.6,1.7,.5),M['dark'],P,(x0+L/2,(y0+y1)/2,-.4),bev=.05)
    for wx in(.9,1.9,L-1.9,L-.9):
        for yy in(y0+.35,y1-.35): 
            o=lathe('wheel',[(.0,-.06),(.36,-.06),(.4,0),(.36,.06),(0,.06)],M['iron'],P,24); o.location=(x0+wx,yy,-.72); o.rotation_euler=(math.pi/2,0,0)
    wz0,wz1=1.0,1.85
    doors=[door] if door is not None else []
    for yy,side in((y0,0),(y1,1)):
        segs=[]; 
        if side==0 and door is not None: segs=[(x0,door-.5),(door+.5,x0+L)]
        else: segs=[(x0,x0+L)]
        for a,b in segs:
            box('low',(b-a,.09,wz0-zf+.1),M['green'],P,((a+b)/2,yy,(wz0+zf-.1)/2),bev=.015); box('band',(b-a,.105,.1),M['cream'],P,((a+b)/2,yy,wz0-.12),bev=.01)
            box('top',(b-a,.09,zt-wz1),M['cream'],P,((a+b)/2,yy,(zt+wz1)/2),bev=.015)
            n=max(1,round((b-a)/1.35)); w=(b-a)/n
            for i in range(n+1):
                pw=.3 if 0<i<n else .16; cx=a+w*i+(0.08 if i==0 else -.08 if i==n else 0)
                box('pil',(pw,.09,wz1-wz0+.02),M['green'],P,(cx,yy,(wz0+wz1)/2),bev=.01)
            for i in range(n):
                cx=a+w*(i+.5); box('sill',(w-.24,.14,.035),M['snow'],P,(cx,yy-(.03 if side==0 else -.03),wz0+.01),bev=.012)
                if side==1: continue
                box('mull',(.03,.05,wz1-wz0),M['cream'],P,(cx,yy,(wz0+wz1)/2),bev=0)
        if side==0 and door is not None: box('dtop',(1,.09,.35),M['cream'],P,(door,yy,zt-.17),bev=.015)
    for xx in(x0,x0+L): box('end',(.09,y1-y0,zt-zf+.1),M['green'],P,(xx,(y0+y1)/2,(zt+zf)/2),bev=.03)
    # roof
    n=14; v=[];f=[]
    for e,(xx,s) in enumerate(((x0-.08,1),(x0+L+.08,1))):
        for k in range(n+1):
            a=math.pi*k/n; v.append((xx,(y0+y1)/2-math.cos(a)*1.3,zt-.03+math.sin(a)*.42))
    f=[(k,k+1,n+1+k+1,n+1+k) for k in range(n)]+[tuple(range(n+1)),tuple(range(n+1,2*n+2))[::-1]]
    mesh('roof',v,f,M['iron'],P)
    v2=[(x+(-.03 if i<=n else .03),2*0+y if 0 else (y0+y1)/2+(y-(y0+y1)/2)*.93,z+.06+.05*math.sin(3*y)) for i,(x,y,z) in enumerate(v)]
    mesh('roofsnow',v2,f,M['snow'],P)
    # interior seats + light
    for sx in np.arange(x0+.9,x0+L-.5,1.35):
        if door is not None and abs(sx-door)<1.0: continue
        box('seat',(.5,1.0,.12),M['seat'],P,(sx,y1-.6,.5),bev=.04); box('sback',(.12,1.0,.8),M['seat'],P,(sx+.25,y1-.6,.85),bev=.04)
    box('ceil',(L-.2,y1-y0-.1,.04),M['int'],P,(x0+L/2,(y0+y1)/2,zt),bev=0)
    box('iwall',(L-.2,.02,.9),M['int'],P,(x0+L/2,y1-.06,.55),bev=0)
    W['trainlights'].append(light('AREA',(x0+L/2,(y0+y1)/2,zt-.08),70*L/9,'#ffb765',1.2,P,shape='RECTANGLE',size_y=1.0)); W['trainlights'][-1].data.size=L-1
def pine(M,h,seed):
    r=np.random.RandomState(seed); root=empty('pine')
    lathe('trunk',[(.09*h/3,0),(.05*h/3,h*.5)],M['dwood'],root,8)
    n=5
    for i in range(n):
        z=h*(.18+.16*i); R=h*(.27-.045*i); ph=r.uniform(0,6)
        fo=lambda a,t,ph=ph:.13*math.sin(9*a+ph)*(1-t)+.06*math.sin(5*a+ph)
        lathe('b',[(R*.2,z+.02*h),(R,z-.03*h),(R*.55,z+.1*h),(.02,z+.27*h)],M['pine'],root,36,fo)
        lathe('s',[(R*.86,z+.0*h),(R*.52,z+.115*h),(.01,z+.285*h)],M['snow'],root,36,lambda a,t,ph=ph:.2*math.sin(9*a+ph)*(1-t)+.12*math.sin(4*a+2*ph)*(1-t),cap=False)
    return root
def dup(o,parent=None):
    q=o.copy(); bpy.context.scene.collection.objects.link(q); q.parent=parent
    for c in o.children: dup(c,q)
    return q
def build():
    M=W['M']=materials(); W['trainlights']=[]; W['lamps']=[]
    # platform
    box('plat',(30,SY1-SY0-.04,.95),M['stone'],None,(0,(SY0+SY1)/2,-.62),bev=.03)
    box('platedge',(30,.22,.16),M['wall'],None,(0,SY1-.06,-.1),bev=.03)
    W['snowtop']=Snowtop(M,SX0,SX1,SY0,SY1-.12,.04)
    g=np.arange(-60,60.1,1.2); X,Y=np.meshgrid(g,g,indexing='ij'); Z=-1.15+.12*noise2(X*.5,Y*.5,1)
    Z=np.where(Y>6,Z+np.minimum((Y-6)*.12,3)+.3*noise2(X*.25,Y*.25,8)*np.clip((Y-6)/6,0,1),Z); nx=len(g); idx=np.arange(nx*nx).reshape(nx,nx)
    mesh('ground',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4),M['snow'])
    for y in(2.5,3.6): box('rail',(120,.07,.12),M['iron'],None,(0,y,-1.08),bev=0)
    for i in range(-40,41): box('tie',(.22,2.0,.1),M['dwood'],None,(i*.8,3.05,-1.18),bev=0)
    # hills
    for j,(y,h,s) in enumerate(((34,8,2),(46,14,5),(58,22,9))):
        x=np.linspace(-90,90,140); top=h*(.55+.16*noise2(x*.06*(1+j*.2),x*0,s)+.03*noise2(x*.5,x*0,s+1))
        v=[(a,y,-3) for a in x]+[(a,y+4,b) for a,b in zip(x,top)]+[(a,y+14,b*.6) for a,b in zip(x,top)]; n=len(x)
        mesh('hill',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[(n+i,n+i+1,2*n+i+1,2*n+i) for i in range(n-1)],M['hill'])
    # pines
    protos=[pine(M,h,i) for i,h in enumerate((3.2,4.2,5.2,3.7))]; r=np.random.RandomState(4)
    for p in protos: bakegroup(p); p.location=(0,-80,0)
    for i in range(70):
        x=r.uniform(-38,38); y=r.uniform(7.5,30)
        if abs(x-13.5)<2.2 and y<9: continue
        o=dup(protos[i%4]); z=-1.3+min((y-6)*.12,3)+.3*float(noise2(np.array(x*.25),np.array(y*.25),8))*min(1,(y-6)/6); s=r.uniform(.8,1.35)
        o.location=(x,y,z); o.scale=(s,s,s*r.uniform(.9,1.15)); o.rotation_euler=(0,0,r.uniform(0,6))
    for x,y in((-17,-6),(-19,-3),(17.5,-5),(19,-1),(-18,1),(20,2),(-22,-8)):
        o=dup(protos[int(abs(x))%4]); o.location=(x,y,-1.2)
    # lamp posts
    def lamp(x,y,e=120):
        lathe('post',[(.09,0),(.07,.12),(.035,.2),(.03,2.9),(.045,2.95)],M['iron'],None,12,loc=(x,y,0))
        tube('arm',bez((x,y,2.8),(x,y-.05,3.25),(x-.45,y,3.15)),.022,M['iron'])
        lathe('shade',[(.26,2.98),(.2,3.08),(.06,3.18),(.03,3.24)],M['green'],None,24,loc=(x-.45,y,0),cap=False)
        lathe('shsnow',[(.21,3.09),(.12,3.18),(.01,3.23)],M['snow'],None,20,loc=(x-.45,y,.01))
        ell('bulb',.075,M['bulb'],None,(x-.45,y,3.0)); W['lamps'].append(light('POINT',(x-.45,y,2.86),e,'#ffb35c',.09))
    lamp(-7.4,-2.4); lamp(3.6,-2.3); lamp(10.4,-3.0)
    # clock
    c=W['clock']=empty('clock'); c.location=(-3.2,-.3,2.55)
    lathe('cpost',[(.13,-2.55),(.1,-2.35),(.05,-2.2),(.045,-.6),(.07,-.5)],M['iron'],c,16)
    o=lathe('drum',[(.56,-.13),(.62,-.15),(.62,.15),(.56,.13)],M['iron'],c,64); o.rotation_euler=(math.pi/2,0,0)
    fA=empty('fA',c); fA.location=(0,-.131,0); fB=empty('fB',c); fB.location=(0,.131,0); fB.rotation_euler=(0,0,math.pi)
    W['hands']=[clockface(M,fA,.55),clockface(M,fB,.55)]
    v=[];n=20
    for yy in(-.17,.17):
        for k in range(n+1):
            a=math.pi*(.14+.72*k/n); v.append((.63*math.cos(a),yy,.63*math.sin(a)))
        for k in range(n+1):
            a=math.pi*(.14+.72*k/n); h=.10*math.sin(math.pi*k/n)**.5; v.append(((.63+h)*math.cos(a),yy*.9,(.63+h)*math.sin(a)))
    N=n+1; f=[(k,k+1,N+k+1,N+k) for k in range(n)]+[(2*N+k,3*N+k,3*N+k+1,2*N+k+1) for k in range(n)]+[(N+k,N+k+1,3*N+k+1,3*N+k) for k in range(n)]
    mesh('csnow',v,f,M['snow'],c)
    # bench
    b=empty('bench'); b.location=(-5.4,-.2,0)
    for i in range(3): box('sl',(1.7,.13,.05),M['wood'],b,(0,-.05-.16*i,.46),bev=.015); 
    for i in range(2): box('bk',(1.7,.05,.14),M['wood'],b,(0,.12,.68+.2*i),(.12,0,0),bev=.015)
    for sx in(-.7,.7): box('lg',(.07,.45,.46),M['iron'],b,(sx,-.2,.23)); box('lg2',(.07,.06,.55),M['iron'],b,(sx,.13,.65),(.12,0,0))
    box('bs',(.62,.4,.05),M['snow'],b,(.52,-.2,.5),bev=.025,seg=3); box('bs2',(1.6,.09,.05),M['snow'],b,(0,.14,.97),bev=.025,seg=3)
    # notice board
    nb=W['board']=empty('nb'); nb.location=(-8.3,-1.2,0)
    for sx in(-.62,.62): box('p',(.09,.09,1.9),M['wood'],nb,(sx,0,.95))
    box('bd',(1.3,.06,.95),M['wood'],nb,(0,0,1.35)); box('rf',(1.55,.34,.06),M['wood'],nb,(0,-.04,1.92)); box('rs',(1.5,.32,.1),M['snow'],nb,(0,-.04,1.99),bev=.045,seg=3)
    box('ol',(.36,.01,.5),M['wall'],nb,(-.42,-.04,1.3),(0,.04,0),0); box('ol2',(.3,.01,.34),M['cream'],nb,(.45,-.04,1.42),(0,-.05,0),0)
    pp=W['notice']=empty('notice',nb); pp.location=(0.02,-.045,1.36)
    box('pap',(.46,.006,.62),M['paper'],pp,bev=0)
    for s,sz,z,m in(('알  림',.082,.215,'ink'),('오늘 밤 자정,',.047,.085,'ink'),('1초가 더해집니다.',.047,.02,'ink'),('23 : 59 : 60',.066,-.115,'red'),('철  도  국',.036,-.235,'ink')):
        text(s,sz,M[m],pp,(0,-.005,z),(math.pi/2,0,0),FONT_M,.0008)
    ell('pin',.016,M['red'],pp,(0,-.012,.29))
    # station sign
    s=empty('sign'); s.location=(5.9,.9,0)
    for sx in(-.8,.8): box('p',(.07,.07,1.5),M['iron'],s,(sx,0,.75))
    box('b',(1.8,.06,.62),M['paper'],s,(0,0,1.35)); box('bs',(1.8,.1,.07),M['snow'],s,(0,0,1.7),bev=.03,seg=3); box('bl',(1.8,.065,.09),M['green'],s,(0,0,1.12),bev=0)
    text('달 재',.3,M['ink'],s,(0,-.034,1.42),(math.pi/2,0,0),FONT_G); text('눈고개',.075,M['cream'],s,(-.65,-.036,1.12),(math.pi/2,0,0)); text('솔내',.075,M['cream'],s,(.68,-.036,1.12),(math.pi/2,0,0))
    # station house (west end)
    h=empty('house'); h.location=(-12.3,-1.6,0)
    box('w',(4.4,2.8,2.5),M['wall'],h,(0,0,1.25)); 
    for xx in(-2.2,-.75,.75,2.2): box('tb',(.12,.06,2.5),M['wood'],h,(xx,-1.41,1.25)); 
    for zz in(.1,1.0,2.4): box('tb',(4.4,.05,.1),M['wood'],h,(0,-1.41,zz))
    for xx in(-1.45,1.45): box('wi',(.8,.03,.8),M['win'],h,(xx,-1.42,1.55),bev=0); box('wm',(.04,.05,.8),M['wood'],h,(xx,-1.44,1.55),bev=0); box('wm',(.8,.05,.04),M['wood'],h,(xx,-1.44,1.55),bev=0)
    box('wi',(.03,.9,.8),M['win'],h,(2.21,0,1.55),bev=0); box('wm',(.05,.04,.8),M['wood'],h,(2.23,0,1.55),bev=0); box('wm',(.05,.9,.04),M['wood'],h,(2.23,0,1.55),bev=0)
    box('dr',(.85,.05,1.9),M['green'],h,(0,-1.42,.95))
    for sgn in(-1,1):
        box('rf',(5.2,2.1,.1),M['tile'],h,(0,sgn*.85,3.0),(-sgn*.55,0,0)); box('rs',(5.25,2.0,.2),M['snow'],h,(0,sgn*.84,3.13),(-sgn*.55,0,0),bev=.09,seg=4)
    box('chim',(.35,.35,1.1),M['stone'],h,(-1.2,.3,3.7)); box('cs',(.4,.4,.1),M['snow'],h,(-1.2,.3,4.28),bev=.045)
    # gable
    for xx in(-2.19,2.19): mesh('gb',[(xx,-1.4,2.45),(xx,1.4,2.45),(xx,0,3.4)],[(0,1,2)],M['wall'],h,False)
    # stairs: bottom x=8.9 rising to +x
    st=W['stairs']=empty('st'); N=14; run,rise=.33,.24
    W['step']=lambda i:(8.9+run*(i+.5),rise*(i+1))
    for i in range(N):
        x=8.9+run*(i+.5); z=rise*(i+1)
        box('s',(run+.05,1.6,.1),M['wood'],st,(x,-1.0,z-.09),bev=.012); box('ss',(run-.02,1.5,.06),M['snow'],st,(x,-1.0,z-.025),bev=.025,seg=2)
    L=math.hypot(N*run,N*rise); an=-math.atan2(rise,run)
    for yy in(-1.83,-.17):
        box('str',(L+.2,.09,.3),M['green'],st,(8.9+N*run/2,yy,N*rise/2),(0,an,0)); box('hr',(L+.2,.07,.06),M['wood'],st,(8.9+N*run/2,yy,N*rise/2+1.0),(0,an,0)); box('hrs',(L+.1,.06,.04),M['snow'],st,(8.9+N*run/2,yy,N*rise/2+1.045),(0,an,0),bev=.018)
        for i in range(0,N+1,2): box('bal',(.045,.045,1.0),M['iron'],st,(8.9+run*i,yy,rise*i+.5),bev=0)
    bx=8.9+N*run; bz=N*rise
    box('br',(1.9,9,.16),M['wood'],st,(bx+.95,2.6,bz-.06)); box('brs',(1.8,8.9,.07),M['snow'],st,(bx+.95,2.6,bz+.04),bev=.03)
    for xx in(bx+.02,bx+1.88):
        ys=(-1.9,7.1) if xx>bx+1 else (-.1,7.1)
        box('rl',(.07,ys[1]-ys[0],.07),M['wood'],st,(xx,sum(ys)/2,bz+1.0)); box('rls',(.06,ys[1]-ys[0],.05),M['snow'],st,(xx,sum(ys)/2,bz+1.05),bev=.02); box('gd',(.06,ys[1]-ys[0],.34),M['green'],st,(xx,sum(ys)/2,bz-.1))
        for y in np.arange(ys[0],ys[1]+.1,.9): box('bl',(.045,.045,1.0),M['iron'],st,(xx,y,bz+.5),bev=0)
    for y in(-1.7,1.2,6.2): 
        for xx in(bx+.15,bx+1.75): box('pr',(.14,.14,bz+1.2),M['iron'],st,(xx,y,bz/2-.6))
    # train
    T=W['train']=empty('train'); coach(M,T,-4.6,9.0,0.0); coach(M,T,4.75,9.0,None)
    for sgn in(-1,1):
        d=empty('door',T); d.location=(0,1.83,0); W['door%d'%(0 if sgn<0 else 1)]=d
        box('dl',(.5,.06,2.05),M['green'],d,(sgn*.25,0,1.08),bev=.015); box('dw',(.28,.07,.75),M['win'],d,(sgn*.25,0,1.45),bev=0); box('dr',(.03,.08,2.05),M['black'],d,(sgn*.012,0,1.08),bev=0)
    ell('tl',.07,M['tail'],T,(13.8,2.3,.6)); ell('tl',.07,M['tail'],T,(13.8,3.8,.6)); W['tail']=light('POINT',(14.1,3.05,.6),25,'#ff3a20',.1,T)
    ell('hl',.12,M['bulb'],T,(-4.68,3.05,.75)); W['head']=light('SPOT',(-4.8,3.05,.9),900,'#ffdf9e',.1,T,(math.pi/2,0,math.pi/2),spot_size=1.0,spot_blend=.8)
    box('step',(1.0,.3,.08),M['iron'],T,(0,1.66,-.03))
    # sky
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; L=w.node_tree.links.new; bg=n['Background']
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); rp=n.new('ShaderNodeValToRGB'); rp.name='ramp'
    L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs[2],rp.inputs[0])
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=70; lt=n.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=.045
    wn=n.new('ShaderNodeSeparateColor'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu2=n.new('ShaderNodeMath'); mu2.name='stars'; mu2.operation='MULTIPLY'; mu2.inputs[1].default_value=.9
    L(tc.outputs['Generated'],vo.inputs['Vector']); L(vo.outputs['Distance'],lt.inputs[0]); L(vo.outputs['Color'],wn.inputs[0]); L(lt.outputs[0],mu.inputs[0]); L(wn.outputs[0],mu.inputs[1]); L(mu.outputs[0],mu2.inputs[0])
    ad=n.new('ShaderNodeMixRGB'); ad.blend_type='ADD'; ad.inputs[0].default_value=1; L(rp.outputs[0],ad.inputs[1]); L(mu2.outputs[0],ad.inputs[2]); L(ad.outputs[0],bg.inputs[0])
    W['world']=w; W['moon']=light('SUN',(0,0,20),1,'#9db8ff',.03)
    W['key']=light('AREA',(0,-5,3),0,'#ffd9b0',1.2)
    # snow points
    bpy.context.view_layer.update()
    bakegroup(T,(W['door0'],W['door1'])); bakegroup(W['door0']); bakegroup(W['door1'])
    hs=[h for H in W['hands'] for h in H.values()]
    for h in hs: bakegroup(h)
    bakegroup(c,hs)
    keep={W['snowtop'].o}|set(T.children_recursive)|set(c.children_recursive)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith('pine'): keep|=set(o.children_recursive)
    nbk=set(nb.children_recursive); bake([o for o in bpy.context.scene.objects if o not in keep and o not in nbk],None,'static'); bakegroup(nb)
    build_flakes(M)
    return W
NF=11000
def build_flakes(M):
    pc=bpy.data.pointclouds.new('flakes'); pc.resize(NF); pc.materials.append(M['flake']); o=link(bpy.data.objects.new('flakes',pc)); W['flakes']=o
    r=np.random.RandomState(11); W['f_seed']=r.uniform(0,1,(NF,3)); W['f_ph']=r.uniform(0,6.28,(NF,2)); W['f_v']=r.uniform(.55,1.0,NF)
    rad=r.uniform(.0055,.0125,NF); 
    if 'radius' not in pc.attributes: pc.attributes.new('radius','FLOAT','POINT')
    pc.attributes['radius'].data.foreach_set('value',rad.astype(np.float32)); W['f_rad']=rad
BOX=(-10,14,-6.5,5.5,0,5.5); NEAR=7000
def flakes(t,carve=None,speed=1,dens=1.0,wind=.25,box=None,cull=1.25):
    B_=box or BOX
    """t snow-time; first NEAR flakes inside platform box, the rest wider"""
    s=W['f_seed']; ph=W['f_ph']; P=np.empty((NF,3)); lo=np.array([B_[0],B_[2],B_[4]],float); sz=np.array([B_[1]-B_[0],B_[3]-B_[2],B_[5]-B_[4]],float)
    lo2=np.array([-22,-9,-.5]); sz2=np.array([44,26,11.])
    L=np.where(np.arange(NF)[:,None]<NEAR,lo,lo2); S=np.where(np.arange(NF)[:,None]<NEAR,sz,sz2)
    fall=W['f_v']*speed
    P[:]=s; P[:,2]=(s[:,2]-(fall*t)/S[:,2])%1; P[:,0]=(s[:,0]-(wind*t*W['f_v'])/S[:,0])%1
    P=L+P*S; P[:,0]+=.09*np.sin(t*1.3+ph[:,0]); P[:,1]+=.09*np.cos(t*1.1+ph[:,1])
    tr=(P[:,1]>1.6)&(P[:,1]<4.6)&(P[:,2]<3.0)&W.get('train_here',True)&(P[:,0]>-4.7)&(P[:,0]<13.9); P[tr,2]=-20
    if carve is not None: P=carve(P)
    cl=np.array(W['cam'].location); P[((P-cl)**2).sum(1)<cull*cull,2]=-20
    if W.get('clear'):
        a,b=W['clear']; L=np.linalg.norm(b-a); d=(b-a)/L; r=P-a; k=r@d; e=np.linalg.norm(r-k[:,None]*d,axis=1); P[(k>0)&(k<L+.05)&(e<.05+.11*k/L),2]=-20
    if dens<1: P[int(NEAR*dens):NEAR,2]=-20
    W['flakes'].data.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); W['flakes'].data.update_tag(); return P
def ramp(stops,strength,stars):
    r=W['world'].node_tree.nodes['ramp'].color_ramp
    while len(r.elements)>2: r.elements.remove(r.elements[-1])
    while len(r.elements)<len(stops): r.elements.new(.5)
    for e,(p,c) in zip(r.elements,stops): e.position=p; e.color=lin(c)
    W['world'].node_tree.nodes['Background'].inputs[1].default_value=strength; W['world'].node_tree.nodes['stars'].inputs[1].default_value=stars
def mood(k):
    mo=W['moon']
    if k=='night':
        ramp([(0,'#39507f'),(.12,'#22365f'),(.45,'#101b38')],.75,.9); mo.data.energy=1.1; mo.data.color=lin('#8fb0ff')[:3]; mo.data.angle=.05; mo.rotation_euler=(.75,-.45,.3); fog('#2c4270',.018,9); le,te=120,70
    elif k=='past':
        ramp([(0,'#4a5674'),(.12,'#313b58'),(.45,'#1a2036')],.8,.5); mo.data.energy=.9; mo.data.color=lin('#a9b8dd')[:3]; mo.data.angle=.05; mo.rotation_euler=(.75,-.45,.3); fog('#3c4763',.022,8); le,te=95,60
    elif k=='frozen':
        ramp([(0,'#4672a8'),(.12,'#28508a'),(.45,'#122a55')],.95,1.5); mo.data.energy=1.7; mo.data.color=lin('#a6d0ff')[:3]; mo.data.angle=.03; mo.rotation_euler=(.75,-.45,.3); fog('#36609a',.016,10); le,te=95,60
    elif k=='dawn':
        ramp([(0,'#ffb98a'),(.08,'#f3a894'),(.25,'#9fa9d0'),(.6,'#5f7fb8')],1.0,.0); mo.data.energy=3.2; mo.data.color=lin('#ffb27a')[:3]; mo.data.angle=.03; mo.rotation_euler=(1.32,0,-.75); fog('#e9b3a2',.017,9); le,te=12,40
    for l in W['lamps']: l.data.energy=le
    for l in W['trainlights']: l.data.energy=te
def train(x,here=True):
    W['train'].location.x=x; vis(W['train'],here); W['train_here']=here and abs(x)<.05
def door(g):
    """g half-gap 0..0.48"""
    W['door0'].location.x=-g; W['door1'].location.x=g
def clock(hh,mm,ss):
    for H in W['hands']: sethands(H,hh,mm,ss)
def cam(loc,tgt,mm=35,f=None,focus=None,roll=0):
    W['clear']=None if focus is None else (np.array(loc,float),np.array(focus,float))
    c=W['cam']; loc=Vector(loc); tgt=Vector(tgt); c.location=loc; q=(tgt-loc).to_track_quat('-Z','Y'); c.rotation_mode='QUATERNION'
    from mathutils import Quaternion
    c.rotation_quaternion=q@Quaternion((0,0,1),roll); c.data.lens=mm; c.data.dof.use_dof=f is not None
    if f: c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=(Vector(focus)-loc).length if focus is not None else (tgt-loc).length
def setup(w=1280,h=544,spp=12,threads=0):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='HIGH'
    c.max_bounces=2; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=1; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=20
    c.use_adaptive_sampling=False; c.use_light_tree=False; s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='PNG'; s.render.image_settings.compression=30
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    if threads: s.render.threads_mode='FIXED'; s.render.threads=threads
    cd=bpy.data.cameras.new('c'); W['cam']=link(bpy.data.objects.new('c',cd)); s.camera=W['cam']; cd.sensor_width=36; cd.clip_end=300

def run(fn,frames,pathfn,write=True):
    """render frames through the animation path; fn(i) poses the scene"""
    s=bpy.context.scene; import time
    H=bpy.app.handlers.frame_change_pre; H.clear()
    for a,b in chunks(frames):
        H.clear(); H.append(lambda sc,dg=None:fn(sc.frame_current))
        s.frame_start=a; s.frame_end=b; s.render.filepath=pathfn; bpy.ops.render.render(animation=True)
def chunks(fr):
    fr=sorted(fr); out=[]; 
    for f in fr:
        if out and f==out[-1][1]+1: out[-1][1]=f
        else: out.append([f,f])
    return out

def key(loc,tgt,e,col='#ffd9b0',size=1.2):
    k=W['key']; k.location=loc; k.data.energy=e; k.data.color=lin(col)[:3]; k.data.size=size; k.rotation_mode='QUATERNION'; k.rotation_quaternion=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); k.hide_render=e<=0
