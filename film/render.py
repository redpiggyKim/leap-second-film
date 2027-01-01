import sys,os,time
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from shots import *
# usage: render.py outdir height spp step shot[,shot]|all [threads]
out,h,spp,step=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); names=sys.argv[5].split(','); th=int(sys.argv[6]) if len(sys.argv)>6 else 0
H=h; Wd=round(h*1120/476/2)*2; Wp=round(h*640/476/2)*2
setup(Wd,H,spp,th); build(); init(); s=bpy.context.scene; s.render.use_overwrite=False
t00=time.time()
passes=[(0,step)]
if step==0: passes=[(0,4),(2,4),(1,2)]
for a,st in passes:
  for name,dur,past,f in S:
    if names!=['all'] and name not in names: continue
    n=round(dur*FPS); s.render.resolution_x=Wp if past else Wd; os.makedirs(f'{out}/{name}',exist_ok=True)
    ex=set(os.listdir(f'{out}/{name}')); fr=[i for i in range(a,n,st) if f'{i:04d}.png' not in ex]
    if not fr: continue
    def fn(i,f=f):
        try: off(); f(i/FPS)
        except Exception as e:
            import traceback; print('ERR',name,i); traceback.print_exc(); sys.stdout.flush(); os._exit(1)
        s.cycles.seed=i*7+3
    t0=time.time(); H=bpy.app.handlers.frame_change_pre; H.clear(); H.append(lambda sc,dg=None:fn(sc.frame_current)); s.frame_set(fr[0])
    s.frame_start=fr[0]; s.frame_end=n-1; s.frame_step=st; s.render.filepath=f'{out}/{name}/'; bpy.ops.render.render(animation=True)
    print('T',a,st,name,len(fr),round((time.time()-t0)/len(fr),2),'tot',round(time.time()-t00),flush=True)
