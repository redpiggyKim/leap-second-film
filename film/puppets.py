from kit import *
from world import W
R=math.radians
def Rx(a):return Matrix.Rotation(a,4,'X')
def Ry(a):return Matrix.Rotation(a,4,'Y')
def Rz(a):return Matrix.Rotation(a,4,'Z')
def T(*p):return Matrix.Translation(p if len(p)==3 else p[0])
def pmats():
    M=W['M']
    M['skin']=mat('skin','#e3ab86',.65,bump=.12,bscale=40,detail=2); M['skinf']=mat('skinf','#eebc9c',.65,bump=.1,bscale=40,detail=2); M['nose']=mat('nose','#d98a6c',.65); M['blush']=mat('blush','#e08a78',.8)
    M['navy']=mat('navy','#1d2c4d',.95,bump=.5,bscale=90,sheen=.5,detail=2,col2='#22355c',cscale=30); M['capn']=mat('capn','#1a2848',.9,bump=.4,bscale=90,sheen=.4,detail=2)
    M['band']=mat('band','#8e2a22',.9,bump=.4,bscale=90,detail=2); M['white']=mat('white','#f1eee6',.95,bump=.6,bscale=60,detail=2,sheen=.4); M['glove']=mat('glove','#ece8dd',.95,bump=.3,bscale=110,detail=2,sheen=.4)
    M['trou']=mat('trou','#151c2c',.95,bump=.3,bscale=90,detail=2); M['boot']=mat('boot','#17130f',.4,bump=.1,bscale=30); M['eye']=mat('eye','#050506',.12,coat=1); M['glint']=mat('glint','#ffffff',.5,emit=1.5)
    M['must']=mat('must','#cf9a34',.95,bump=.5,bscale=80,detail=2,sheen=.5,col2='#c18a2a',cscale=25); M['hair']=mat('hair','#241a17',.7,bump=.6,bscale=35,detail=2,sheen=.3); M['scarf']=mat('scarf','#b5442f',.95,bump=.9,bscale=70,detail=2,sheen=.5)
    M['hat']=mat('hat','#e8e0cf',.95,bump=.9,bscale=60,detail=2,sheen=.4); M['bboot']=mat('bboot','#6b3524',.6,bump=.2,bscale=30); M['tight']=mat('tight','#3b3a4a',.95,bump=.3,bscale=90,detail=2)
    M['jade']=mat('jade','#7fae9b',.9,bump=.4,bscale=70,detail=2,sheen=.4); M['patch']=mat('patch','#d9c27e',.9,bump=.4,bscale=70,detail=2)
    M['jeo']=mat('jeo','#d8d3c6',.95,bump=.5,bscale=70,detail=2,sheen=.3); M['chima']=mat('chima','#6d6a78',.95,bump=.5,bscale=60,detail=2,sheen=.3,col2='#625f6e',cscale=12); M['headc']=mat('headc','#e9e5da',.95,bump=.5,bscale=70,detail=2)
    M['pers']=mat('pers','#f0561a',.38,bump=.06,bscale=12,detail=2,coat=.3,col2='#e2440f',cscale=5,emit=.06,ecol='#ff5a1a'); M['calyx']=mat('calyx','#5d6a35',.85,bump=.4,bscale=40,detail=2); M['stem']=mat('stem','#4a3722',.9)
def hand(M,m,side,kind,parent):
    e=empty('hand'); o=[ell('p',(.05,.042,.026),m,e,(.045,0,0),seg=14,rings=10)]
    curl={'open':.35,'grip':1.35,'point':1.35}[kind]
    for i in range(4):
        y=(-.028+.0187*i)*side; c=0.08 if(kind=='point' and i==3) else curl*(1+.05*i); L=.03
        p=[(.075,y,0)]; a=0
        for k in range(3): a+=c*.75; p.append((p[-1][0]+L*math.cos(a),y,p[-1][2]-L*math.sin(a)))
        o.append(tube('f',np.array(p),[.0135,.0135,.0125,.009],m,e,8))
    th=[(.02,.03*side,-.005),(.05,.058*side,-.012),(.08,.056*side,-.02)] if kind!='grip' else [(.02,.03*side,-.005),(.055,.05*side,-.03),(.085,.025*side,-.045)]
    o.append(tube('t',np.array(th),[.014,.015,.009],m,e,8)); bakegroup(e); e.parent=parent; return e
class Watch:
    def __init__(s,parent=None):
        M=W['M']; s.e=empty('watch',parent); r=.052
        c=lathe('case',[(r*.9,-.012),(r*1.08,-.008),(r*1.1,.004),(r*1.0,.010)],M['brass'],s.e,40); c.rotation_euler=(R(90),0,0)
        f=empty('f',s.e); f.location=(0,-.0105,0); s.H=clockface_small(M,f,r); s.f=f
        t=tube('ring',[(.017*math.cos(a),0,r*1.28+.017*math.sin(a)) for a in np.linspace(0,6.28,20)],.0035,M['brass'],s.e,8); box('cr',(.012,.01,.014),M['brass'],s.e,(0,0,r*1.13),bev=.003)
        bpy.context.view_layer.update(); bakegroup(s.e,list(s.H.values())); [bakegroup(h) for h in s.H.values()]
        c=s.crack=empty('crack',s.e); c.location=(0,-.0125,0); rr=np.random.RandomState(4); o=(.012,.010)
        for k in range(8):
            a=k*.785+rr.uniform(-.2,.2); p=o; 
            for j in range(3):
                q=(p[0]+.016*math.cos(a),p[1]+.016*math.sin(a)); a+=rr.uniform(-.5,.5)
                if math.hypot(*q)<r*.9: box('ck',(.0165,.0006,.0011),M['ink'],c,((p[0]+q[0])/2,0,(p[1]+q[1])/2),(0,-math.atan2(q[1]-p[1],q[0]-p[0]),0),0)
                p=q
        bpy.context.view_layer.update(); bakegroup(c)
    def show(s,crack=False): vis(s.e,True); vis(s.crack,crack)
def clockface_small(M,f,r):
    from world import clockface; return clockface(M,f,r)
class Puppet:
    def __init__(s,kind):
        M=W['M']; s.k=kind; s.root=empty(kind); s.t=empty('torso',s.root); s.sk=empty('skirt',s.root); s.h=empty('head',s.root); s.V={}
        old=kind in('old','young')
        s.D=dict(old=dict(hip=.62,neck=.5,sh=.17,shz=.40,arm=.50,hr=.155),girl=dict(hip=.45,neck=.36,sh=.125,shz=.27,arm=.36,hr=.165),mother=dict(hip=.54,neck=.42,sh=.14,shz=.32,arm=.42,hr=.145))['old' if old else kind]
        D=s.D; skin=M['skin'] if old else M['skinf']; H=s.h; hr=D['hr']; cz=hr*1.02
        # --- torso
        if old:
            cm=M['navy']; lathe('body',[(.185,-.06),(.18,.0),(.19,.12),(.205,.26),(.19,.36),(.13,.44),(.07,.49),(.06,.52)],cm,s.t,32,sy=.92)
            lathe('belt',[(.189,-.035),(.196,-.03),(.196,.02),(.189,.025)],M['boot'],s.t,32,sy=.92); box('bk',(.02,.06,.06),M['brass'],s.t,(.192,0,-.005),bev=.008)
            for i in range(3):
                for y in(-.06,.06): ell('bt',.015,M['brass'],s.t,(.19+.012*(i>0)-.012*(i>1),y,.09+.11*i),seg=10,rings=6)
            lathe('coll',[(.095,.435),(.10,.47),(.085,.53)],cm,s.t,24,cap=False); 
            for y in(-1,1): box('ep',(.08,.09,.014),M['band'],s.t,(0,y*.155,.415),(-y*.55,0,0),bev=.006)
            lathe('skirt',[(.275,-.40),(.262,-.36),(.235,-.2),(.20,-.05),(.186,.02)],cm,s.sk,48,lambda a,t:(1-t)*(.05*math.sin(7*a+1)+.025*math.sin(11*a)),sy=.92)
            sl,gl,tr,bo=cm,M['glove'],M['trou'],M['boot']; s.ar=[.062,.058,.054,.052,.056]; cuff=.058
        elif kind=='girl':
            cm=M['must']; lathe('body',[(.14,-.04),(.135,.0),(.14,.1),(.145,.18),(.125,.26),(.08,.32),(.05,.37)],cm,s.t,32)
            for i in range(3): ell('bt',.014,M['white'],s.t,(.138+.006*(i>0)-.006*(i>1),0,.02+.075*i),seg=10,rings=6)
            lathe('skirt',[(.235,-.22),(.225,-.19),(.18,-.09),(.14,.02)],cm,s.sk,40,lambda a,t:(1-t)*(.06*math.sin(6*a+1)))
            o=ell('sc',(.125,.125,.052),M['scarf'],s.t,(0,0,.335),(0,.1,0)); ell('kn',(.045,.045,.04),M['scarf'],s.t,(-.1,.06,.33))
            sl,gl,tr,bo=cm,M['hat'],M['tight'],M['bboot']; s.ar=[.05,.047,.044,.043,.046]; cuff=.046
        else:
            cm=M['jeo']; lathe('body',[(.15,-.02),(.15,.08),(.165,.2),(.15,.3),(.10,.37),(.05,.42)],cm,s.t,32); box('git',(.012,.035,.25),M['white'],s.t,(.156,.0,.2),(.35,-.05,0),bev=.006); box('gor',(.012,.03,.2),M['chima'],s.t,(.155,-.05,.08),(0,.08,0),bev=.006)
            lathe('skirt',[(.30,-.50),(.295,-.46),(.25,-.22),(.17,-.02),(.148,.05)],M['chima'],s.sk,56,lambda a,t:(1-t)*(.05*math.sin(12*a)+.03*math.sin(5*a)))
            sl,gl,tr,bo=cm,skin,M['white'],M['white']; s.ar=[.055,.06,.062,.058,.05]; cuff=.05
        # --- head
        def hf(p):
            q=p.copy(); 
            if p[2]<0: q[0]*=1+.06*-p[2]; q[1]*=1-.12*-p[2]
            return q
        ell('skull',(hr,hr*.96,hr*1.08),skin,H,(0,0,cz),fn=hf); ell('neck',(.055,.055,.08),skin,H,(0,0,0))
        fx=hr*.95; ey=hr*.40; ez=cz+hr*(-.02 if old else .06); s.eyes=[];s.lids=[];s.brows=[];s.arcs=[]
        er={'old':.021,'young':.021,'girl':.027,'mother':.018}[kind]
        for y in(-1,1):
            e=empty('eye',H); e.location=(fx*.945,y*ey,ez); e.rotation_euler=(0,0,y*.40); ell('ey',(er*.6,er*.95,er*1.12),M['eye'],e,seg=14,rings=10); ell('gl',er*.24,M['glint'],e,(er*.55,-er*.25,er*.45),seg=8,rings=6); s.eyes.append(e)
            l=empty('lid',H); l.location=e.location; l.rotation_euler=e.rotation_euler; ell('ld',(er*.95,er*1.25,er*1.3),skin,l,seg=14,rings=10); s.lids.append(l)
            bm={'old':M['white'],'young':M['hair'],'girl':M['hair'],'mother':M['hair']}[kind]; br={'old':(.016,.04,.014),'young':(.010,.034,.009),'girl':(.007,.026,.006),'mother':(.007,.026,.006)}[kind]
            b=empty('brow',H); b.location=(fx*.96,y*ey*1.02,ez+er*2.3); b.rotation_euler=(0,0,y*.40); ell('br',br,bm,b,seg=12,rings=8); s.brows.append((b,b.location.copy(),y))
            a=empty('arc',H); a.location=(fx*.99,y*ey,ez-.003); a.rotation_euler=(0,0,y*.40); tube('ar',[(0,er*1.5*math.cos(q),er*.8*math.sin(q)) for q in np.linspace(.15,math.pi-.15,10)],[.002]+[.0045]*8+[.002],M['eye'],a,8); s.arcs.append(a)
            if kind!='young' : ell('ch',(.012,hr*.2,hr*.14),M['blush'],H,(fx*.86,y*hr*.56,cz-hr*.24),(0,.2,y*.60),seg=14,rings=8)
            ell('ear',(.022,.016,.035),skin,H,(-.005,y*hr*.97,cz),seg=12,rings=8)
        s.mst=None; s.mo=None
        if old:
            ell('nose',(.034,.03,.03),M['nose'],H,(fx+.015,0,cz-.018))
            hb=M['white'] if kind=='old' else M['hair']
            ell('hb',(hr*1.0,hr*1.02,hr*.9),hb,H,(-hr*.13,0,cz+.004),fn=lambda p:p*(1.03 if p[2]>-.45 else .9))
            if kind=='old':
                s.mst=empty('mst',H); s.mst.location=(fx+.012,0,cz-.058)
                for y in(-1,1):
                    pts=bez((0,y*.004,.004),(.006,y*.05,.012),(-.035,y*.098,-.028),12); tube('ms',pts,[.017,.023,.026,.027,.027,.026,.024,.021,.017,.013,.009,.004],M['white'],s.mst,12)
            else: tube('mouth',bez((fx*.93,-.028,cz-.075),(fx*1.0,0,cz-.078),(fx*.93,.028,cz-.075)),[.002]+[.004]*10+[.002],M['nose'],H,8)
            zc=cz+hr*.66; lathe('band',[(hr*1.02,zc-.02),(hr*1.045,zc-.015),(hr*1.045,zc+.032),(hr*1.02,zc+.035)],M['band'],H,40); lathe('crown',[(hr*1.02,zc+.03),(hr*1.13,zc+.055),(hr*1.22,zc+.078),(hr*1.16,zc+.096),(hr*.5,zc+.108),(.01,zc+.11)],M['capn'],H,40)
            n=16; v=[]
            for r0,dz in((hr*1.0,0),(hr*1.42,-.012),(hr*1.42,-.019),(hr*1.0,-.012)):
                for k in range(n+1):
                    a=-1.15+2.3*k/n; rr=hr*1.0+(r0-hr*1.0)*math.cos(a*1.15)**.5 if abs(a*1.15)<1.57 else hr; v.append((rr*math.cos(a),rr*math.sin(a),zc-.012+dz*(rr-hr)/(hr*.55) if r0>hr else zc-.012+dz))
            N=n+1; mesh('visor',v,[(j*N+k,j*N+k+1,((j+1)%4)*N+k+1,((j+1)%4)*N+k) for j in range(4) for k in range(n)],M['black'],H)
            ell('bdg',(.008,.022,.022),M['brass'],H,(hr*1.05,0,zc+.012)); tube('strap',[(hr*1.06*math.cos(a),hr*1.06*math.sin(a),zc-.008) for a in np.linspace(-1.2,1.2,16)],.005,M['brass'],H,8)
            s.captop=zc
        elif kind=='girl':
            ell('nose',(.018,.016,.014),M['nose'],H,(fx+.012,0,cz-.02),seg=12,rings=8)
            s.mo=empty('mo',H); s.mo.location=(fx*.955,0,cz-.072); ell('mo',(.008,.016,.016),M['band'],s.mo,seg=12,rings=8)
            s.sm=empty('sm',H); tube('smi',bez((fx*.93,-.03,cz-.062),(fx*1.02,0,cz-.092),(fx*.93,.03,cz-.062)),[.002]+[.004]*10+[.002],M['band'],s.sm,8)
            # bob hair
            ell('hr',(hr*1.10,hr*1.13,hr*1.12),M['hair'],H,(-hr*.10,0,cz+.012),fn=lambda p:(p*np.array([1,1,.55]) if p[2]<0 else p)*(np.array([.72,1,1]) if p[0]>0 and p[2]<.42 else 1))
            for y in(-1,1): ell('sd',(hr*.42,hr*.2,hr*.62),M['hair'],H,(hr*.12,y*hr*.98,cz-hr*.18),(0,.12,0))
            for i,y in enumerate(np.linspace(-.62,.62,6)): ell('bg',(hr*.13,hr*.17,hr*.24),M['hair'],H,(hr*math.cos(y*1.1)*.93,hr*math.sin(y*1.1)*1.0,cz+hr*.52),(0,.25,y),seg=12,rings=8)
            lathe('hat',[(hr*1.16,cz+hr*.52),(hr*1.21,cz+hr*.56),(hr*1.21,cz+hr*.76),(hr*1.13,cz+hr*.8),(hr*1.08,cz+hr*.95),(hr*.8,cz+hr*1.28),(hr*.35,cz+hr*1.45),(.01,cz+hr*1.48)],M['hat'],H,48,lambda a,t:.018*math.sin(24*a)); ell('pom',.05,M['scarf'],H,(0,0,cz+hr*1.62),fn=lambda p:p*(1+.12*math.sin(9*p[0]+7*p[1])*math.sin(8*p[2])))
        else:
            ell('nose',(.02,.017,.018),skin,H,(fx+.01,0,cz-.02),seg=12,rings=8); tube('mouth',bez((fx*.93,-.022,cz-.066),(fx*1.0,0,cz-.062),(fx*.93,.022,cz-.066)),[.002]+[.0035]*10+[.002],M['nose'],H,8)
            ell('hr',(hr*1.0,hr*1.0,hr*1.05),M['hair'],H,(-hr*.06,0,cz+.022)); ell('hc',(hr*1.13,hr*1.14,hr*1.13),M['headc'],H,(-hr*.22,0,cz+.03),fn=lambda p:p*(1+.03*math.sin(9*p[1]+4*p[2]))); ell('hk',(.04,.05,.035),M['headc'],H,(-hr*1.15,0,cz-hr*.7)); 
            for y in(-1,1): ell('hk2',(.03,.022,.07),M['headc'],H,(-hr*1.2,y*.03,cz-hr*1.15),(y*.3,0,0),seg=12,rings=8)
        # bake static head/torso
        bpy.context.view_layer.update()
        bakegroup(s.t); bakegroup(s.sk)
        sp=[x for x in H.children if x.type=='EMPTY']; bakegroup(H,sp); [bakegroup(x) for x in sp]
        # --- limbs
        s.arm=[tube('arm',np.linspace((0,0,0),(0,0,1),12),.05,sl,s.root,12) for _ in(0,1)]
        s.cf=[lathe('cf',[(cuff*1.0,-.03),(cuff*1.12,-.025),(cuff*1.12,.02),(cuff*1.0,.024)],(M['band'] if old else cm),s.root,16) for _ in(0,1)]
        s.leg=[tube('leg',np.linspace((0,0,0),(0,0,1),10),.05,tr,s.root,12) for _ in(0,1)]
        s.boot=[]
        for y in(0,1):
            b=empty('boot',s.root); k=1 if old else .78
            ell('bt',(.105*k,.055*k,.05*k),bo,b,(.035*k,0,.045*k),fn=lambda p:np.array([p[0],p[1],max(p[2],-.75)])); lathe('sh',[(.05*k,.03*k),(.052*k,.12*k),(.057*k,.2*k),(.05*k,.21*k)],bo,b,16); 
            if kind!='mother': box('sole',(.2*k,.1*k,.02),M['dark'],b,(.035*k,0,.012),bev=.009)
            bpy.context.view_layer.update(); bakegroup(b); s.boot.append(b)
        s.hands=[{k:hand(M,gl,(-1 if i==0 else 1),k,s.root) for k in('open','grip','point')} for i in(0,1)]   # 0=L(+y) thumb inward,1=R
        if kind=='girl':
            s.tn=16; s.tail=mesh('tail',np.zeros((s.tn*4,3)),[(i*4+k,i*4+(k+1)%4,(i+1)*4+(k+1)%4,(i+1)*4+k) for i in range(s.tn-1) for k in range(4)]+[(3,2,1,0),tuple((s.tn-1)*4+k for k in range(4))],M['scarf'],s.root)
        s.legw=.075 if old else .055; s.legr=.058 if old else .042
        if old:
            s.whistle=empty('wh',s.root); o=lathe('w',[(.012,-.02),(.012,.02)],M['brass'],s.whistle,14); o.rotation_euler=(R(90),0,0); box('wb',(.035,.02,.012),M['brass'],s.whistle,(-.018,0,.007),bev=.003); bpy.context.view_layer.update(); bakegroup(s.whistle)
        s.show(False)
    def show(s,on): vis(s.root,on); s.on=on
    def pose(s,x=0,y=0,z=0,yaw=0,lean=0,side=0,twist=0,crouch=0,bob=0,head=(0,0,0),L=None,Rr=None,Lk='open',Rk='open',Lrot=None,Rrot=None,feet=None,skirt=(0,0),brow=0,btilt=0,lid=0,arc=False,mouth=None,smile=False,must=0,whistle=False,tail=((-.25,.05,-.95),0,.05),scale=1,ebow=1,mouthw=0):
        if not s.on: s.show(True)
        D=s.D; s.root.matrix_world=T(x,y,z)@Rz(yaw)@Matrix.Scale(scale,4); hz=D['hip']-crouch+bob
        Mt=T(0,0,hz)@Rz(twist)@Rx(side)@Ry(lean); s.t.matrix_local=Mt; s.sk.matrix_local=T(0,0,hz)@Rz(twist*.5)@Rx(side*.4+skirt[1])@Ry(lean*.25+skirt[0])
        Mh=Mt@T(0,0,D['neck'])@Rz(head[0])@Ry(head[1]-lean*.75)@Rx(head[2]); s.h.matrix_local=Mh; s.Mh=Mh; s.Mt=Mt
        # face
        for e in s.eyes: vis(e,not arc)
        for a in s.arcs: vis(a,arc)
        for l,e in zip(s.lids,s.eyes):
            vis(l,not arc and lid>.05); er={'old':.021,'young':.021,'girl':.027,'mother':.018}[s.k]; l.location=e.location+Vector((-.004+.006*min(1,max(0,lid)),0,er*2.0*(1-lid)))
        for b,l0,sy in s.brows: b.location=l0+Vector((0,0,brow*.02)); b.rotation_euler=(sy*-btilt,0,sy*.40)
        if s.mst: s.mst.rotation_euler=(0,must*-.25,0); s.mst.scale=(1,1+.06*must,1); 
        if s.mo is not None:
            vis(s.mo,bool(mouth)); vis(s.sm,smile and not mouth); s.mo.scale=(1,mouth or 1,(mouth or 1)*1.1)
        # arms
        s.HM=[]
        for i,(tg,kd,ro) in enumerate(((L,Lk,Lrot),(Rr,Rk,Rrot))):
            sy=1 if i==0 else -1
            if tg is None: tg=(.03,sy*(D['sh']+.10),D['shz']-D['arm']*.93)
            S=Mt@Vector((0,sy*D['sh'],D['shz'])); Hn=s.root.matrix_world.inverted()@tg if isinstance(tg,Vector) else Mt@Vector(tg)
            if i==1 and mouthw>0: mp=Mh@Vector((D['hr']*.95+.075,-.055,D['hr']*1.02-.115)); Hn=Hn.lerp(mp,mouthw)+Vector((.10*math.sin(math.pi*mouthw),0,0))
            d=(Hn-S); A=D['arm']
            if d.length>A: Hn=S+d*(A/d.length); d=Hn-S
            h=math.sqrt(max(0,(A/2)**2-(d.length/2)**2)); b=Mt.to_3x3()@Vector((-.45,sy*.55*ebow,-.7)); b-=d*(b.dot(d)/max(1e-6,d.length_squared)); b.normalize()
            c=(S+Hn)/2+b*h*1.5+b*.02; pts=bez(S,c,Hn,12); r=np.interp(np.linspace(0,1,12),np.linspace(0,1,5),s.ar); setv(s.arm[i],tubeverts(pts,r,12))
            tan=Vector(pts[-1]-pts[-3]).normalized()
            if ro is None:
                up=Mt.to_3x3()@Vector((0,sy*1,.0001)); zz=up-tan*up.dot(tan)
                if zz.length<.1: zz=Vector((0,0,1))-tan*tan.z
                zz.normalize(); yy=zz.cross(tan); rot=Matrix((tan,yy,zz)).transposed().to_4x4()
            else: rot=Mt.to_3x3().to_4x4()@Euler(ro).to_matrix().to_4x4()
            Mhd=T(Hn)@rot; s.HM.append(s.root.matrix_world@Mhd)
            for k,o in s.hands[i].items(): vis(o,k==kd); o.matrix_local=Mhd
            q=tan.to_track_quat('Z','X').to_matrix().to_4x4(); s.cf[i].matrix_local=T(Hn-tan*.02)@q
        # legs
        for i in(0,1):
            sy=1 if i==0 else -1; fx,fz,fp=(feet[i] if feet else (0,0,0)); hp=Vector((0,sy*s.legw*.8,hz-.02)); an=Vector((fx,sy*s.legw,fz+.13)); 
            Mb=T(fx,sy*s.legw,fz)@Ry(fp); s.boot[i].matrix_local=Mb
            an=(Mb@Vector((0,0,.14))); kn=(hp+an)/2+Vector((max(0,(D['hip']-.14)-(hp-an).length)*1.2+.01,0,0)); setv(s.leg[i],tubeverts(bez(hp,kn,an,10),s.legr,12))
        if s.k=='girl':
            di,ph,am=tail; di=Vector(di).normalized(); a0=Mt@Vector((-.11,.06,.32)); L=.55; pts=[]; 
            for j in range(s.tn):
                u=j/(s.tn-1); w=am*u*1.6; pts.append(a0+di*(L*u)+Vector((0,math.sin(ph-u*6)*w,math.cos(ph*1.1-u*5)*w)))
            pts=np.array(pts); tn=np.gradient(pts,axis=0); tn/=np.linalg.norm(tn,axis=1)[:,None]; wd=np.cross(tn,np.array([0,1,0.])); wd/=np.linalg.norm(wd,axis=1)[:,None]+1e-6; nn=np.cross(tn,wd); V=[]
            for j in range(s.tn):
                a=.045+.012*j/s.tn; V+= [pts[j]+wd[j]*a+nn[j]*.009,pts[j]-wd[j]*a+nn[j]*.009,pts[j]-wd[j]*a-nn[j]*.009,pts[j]+wd[j]*a-nn[j]*.009]
            setv(s.tail,np.array(V))
        if hasattr(s,'whistle'):
            vis(s.whistle,whistle); s.whistle.matrix_local=Mh@T(D['hr']*.95+.055,0,D['hr']*1.02-.078)
    def headworld(s,p=(0,0,.16)): return s.root.matrix_world@s.Mh@Vector(p)
def walkfeet(phi,S=.42,lift=.09,duty=.6):
    f=[]
    for i in(0,1):
        p=(phi+.5*i)%1
        if p<duty: u=p/duty; f.append((S*(.5-u),0,-.25*max(0,1-u*6)+.35*max(0,(u-.8)*5)))
        else: u=(p-duty)/(1-duty); e=u*u*(3-2*u); f.append((S*(-.5+e),lift*math.sin(math.pi*u),.5*(1-u)-.25*u))
    return f
def smooth(a,b,x): 
    x=min(1,max(0,(x-a)/(b-a) if b!=a else float(x>=a))); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
class Persim:
    def __init__(s,n=9):
        M=W['M']; s.o=[]
        def f(p): 
            a=math.atan2(p[1],p[0]); q=p*np.array([1+.035*math.cos(4*a),1+.035*math.cos(4*a),1]); q[2]-=.16*math.exp(-((p[0]**2+p[1]**2)/.08))*np.sign(p[2]); return q
        e=empty('per'); ell('p',(.085,.085,.066),M['pers'],e,fn=f,seg=28,rings=16)
        for k in range(4):
            a=k*math.pi/2+.4; ell('c',(.036,.024,.006),M['calyx'],e,(.03*math.cos(a),.03*math.sin(a),.056),(0,-.12,a),seg=10,rings=6)
        tube('st',[(0,0,.05),(.002,0,.07),(.008,0,.085)],.006,M['stem'],e,8); bpy.context.view_layer.update(); b=bakegroup(e); s.o=[e]+[dup1(e) for _ in range(n-1)]
        for o in s.o: vis(o,False)
    def put(s,i,m,on=True): 
        vis(s.o[i],on)
        if on: s.o[i].matrix_world=m if isinstance(m,Matrix) else T(m)
def dup1(o):
    q=o.copy(); link(q); 
    for c in o.children: d=c.copy(); link(d,q)
    return q
class Bundle:
    def __init__(s):
        M=W['M']; s.c=empty('bclosed'); J=M['jade']
        ell('b',(.17,.17,.135),J,s.c,(0,0,-.20),fn=lambda p:p*(1+.05*math.sin(5*math.atan2(p[1],p[0]))*max(0,p[2]+.3)+.02*math.sin(11*p[0]+3)*math.cos(9*p[1])),seg=32,rings=18)
        lathe('nk',[(.09,-.10),(.04,-.055),(.032,-.03),(.045,0)],J,s.c,24,lambda a,t:.12*math.sin(6*a)); ell('kt',(.045,.04,.032),J,s.c,(0,0,-.015),seg=14,rings=8)
        for y,q in((-1,.5),(1,-.35)):
            pts=bez((0,y*.01,-.01),(.02*q,y*.09,.075),(.03*q,y*.15,.02),10); tube('ea',pts,[.012,.02,.027,.033,.036,.036,.032,.025,.016,.005],J,s.c,10)
        box('pt',(.07,.006,.07),M['patch'],s.c,(.05,-.158,-.21),(.1,0,.3),bev=.002)
        # open bowl
        s.o=empty('bopen'); n=40; v=[];f=[]; K=9
        for i in range(K):
            t=i/(K-1)
            for k in range(n):
                a=2*math.pi*k/n; cr=abs(math.cos(2*a))**3; r=.17*math.sin(min(1,t*1.5)*math.pi/2)+max(0,t-.66)*(.12+.42*cr); z=-.335+.13*(1-math.cos(min(1,t*1.5)*math.pi/2))+max(0,t-.66)*(.16+.20*math.sin(3*a)*.4-.22*cr)
                v.append((r*math.cos(a),r*math.sin(a),z+.01*math.sin(7*a)*t))
        f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(K-1) for k in range(n)]; q=mesh('bo',v,f,J,s.o); so=q.modifiers.new('s','SOLIDIFY'); so.thickness=.01; box('pt',(.07,.006,.07),M['patch'],s.o,(.05,-.158,-.24),(.35,0,.3),bev=.002)
        bpy.context.view_layer.update(); bakegroup(s.c); bakegroup(s.o); s.put(None)
    def put(s,m,open=False):
        vis(s.c,m is not None and not open); vis(s.o,m is not None and open)
        if m is not None: (s.o if open else s.c).matrix_world=m if isinstance(m,Matrix) else T(m)
class Puffs:
    def __init__(s,n=24):
        M=W['M']; s.o=[]; r=np.random.RandomState(2)
        for j in range(4):
            e=empty('puff')
            for k in range(8):
                p=r.normal(size=3); p/=np.linalg.norm(p); p*=r.uniform(.3,.62); q=r.uniform(.35,.55); ell('b',q,M['cotton'],e,p,seg=16,rings=10,fn=lambda p:p*(1+.05*math.sin(9*p[0])*math.cos(8*p[1]+p[2]*7)))
            bpy.context.view_layer.update(); bakegroup(e); s.o.append(e)
        for i in range(n-4): s.o.append(dup1(s.o[i%4]))
        s.off()
    def off(s): 
        for o in s.o: vis(o,False)
        s.i=0
    def add(s,p,r,rot=0.,flat=1):
        if s.i>=len(s.o) or r<.004: return
        o=s.o[s.i]; s.i+=1; vis(o,True); o.matrix_world=T(*p)@Rz(rot)@Rx(rot*1.7)@Matrix.Diagonal((r,r,r*flat,1))
