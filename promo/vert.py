"""native 9:16 renders of film shots. vert.py outdir height spp mode  (mode: test | go)"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'film'))
import sys,os,time
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import shots; from shots import *
import world
out,H,spp,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; only=sys.argv[5].split(',') if len(sys.argv)>5 else None
setup(round(H*9/16/2)*2,H,spp,0); build(); init(); s=bpy.context.scene
SH={n:f for n,d,p,f in S}
# name: (t0,t1, mm scale, dx, dy) dx,dy = target shift in metres (camera right / up)
V=dict(L1=(1.0,5.0,.80,0,0),P8=(1.0,4.6,.95,0,0),A2=(.6,2.8,.80,0,0),T13=(0,2.3,.62,0,0),L5=(1.5,4.5,.85,0,0),L9=(.9,4.0,.80,0,0),L13=(.6,2.8,.80,0,0),L3=(.6,2.6,.8,0,0),R4=(.6,2.6,.9,0,0))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vert_over.py')).read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vert_over.py')) else None
cur=[None]; _cam=world.cam
def vcam(loc,tgt,mm=35,f=None,focus=None,roll=0):
    a,b,k,dx,dy=V[cur[0]]; L=Vector(loc); T_=Vector(tgt); d=(T_-L).normalized(); r=d.cross(Vector((0,0,1))).normalized(); u=r.cross(d)
    _cam(L,T_+r*dx+u*dy,mm*k,f,focus if focus is not None else T_,roll)
shots.cam=vcam
for n,(a,b,*_) in V.items():
    if only and n not in only: continue
    os.makedirs(f'{out}/{n}',exist_ok=True); F0,F1=round(a*FPS),round(b*FPS)
    fr=[F0,(F0+F1)//2,F1-1] if mode=='test' else [i for i in range(F0,F1) if not os.path.exists(f'{out}/{n}/{i:04d}.png')]
    if not fr: continue
    cur[0]=n
    def fn(i,f=SH[n]):
        try: off(); f(i/FPS)
        except Exception:
            import traceback; traceback.print_exc(); os._exit(1)
        s.cycles.seed=i*7+3
    HH=bpy.app.handlers.frame_change_pre; HH.clear(); HH.append(lambda sc,dg=None:fn(sc.frame_current)); t0=time.time()
    for i in fr:
        s.frame_set(i-1 if i else 1); s.frame_start=s.frame_end=i; s.render.filepath=f'{out}/{n}/'; bpy.ops.render.render(animation=True)
    print('T',n,len(fr),round((time.time()-t0)/len(fr),2),flush=True)
