"""extra 9:16 passes for the making-of film. making.py outdir height spp test|go"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'film'))
import sys,os,time
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import shots; from shots import *
import world
out,H,spp,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
WIDE='wide' in sys.argv; HALF=.5 if 'half' in sys.argv else 0
setup(round(H*(16/9 if WIDE else 9/16)/2)*2,H,spp,0); build(); init(); s=bpy.context.scene; vl=bpy.context.view_layer
SH={n:f for n,d,p,f in S}; _cam=world.cam; K=[1.12,0,.08]
def vcam(loc,tgt,mm=35,f=None,focus=None,roll=0):
    k,dx,dy=K; L=Vector(loc); T_=Vector(tgt); d=(T_-L).normalized(); r=d.cross(Vector((0,0,1))).normalized(); u=r.cross(d); _cam(L,T_+r*dx+u*dy,mm*k,f,focus if focus is not None else T_,roll)
shots.cam=vcam
clay=bpy.data.materials.new('clay'); clay.use_nodes=True; b=clay.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.55,.55,.55,1); b.inputs['Roughness'].default_value=.9
wire=bpy.data.materials.new('wire'); wire.use_nodes=True; t=wire.node_tree; n=t.nodes; n.clear(); w=n.new('ShaderNodeWireframe'); w.use_pixel_size=True; w.inputs[0].default_value=.8; e1=n.new('ShaderNodeEmission'); e1.inputs[0].default_value=(.008,.014,.03,1); e2=n.new('ShaderNodeEmission'); e2.inputs[0].default_value=(.45,.72,1,1); e2.inputs[1].default_value=.8; mx=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); t.links.new(w.outputs[0],mx.inputs[0]); t.links.new(e1.outputs[0],mx.inputs[1]); t.links.new(e2.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
sunL=light('SUN',(0,0,10),2.2,'#ffffff',.6,rot=(.75,-.35,.4)); sunL.hide_render=True
def flat(on):
    sunL.hide_render=not on
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o is not sunL: o.hide_render=on or o.get('_h',False)
def hero(t,k):
    K[:]=[.92,0,.02] if WIDE else [1.12,0,.08]; SH['L1'](t)
    W['flakes'].hide_render=k!='snow' ; vl.material_override=dict(wire=wire,clay=clay).get(k); flat(k in('clay','color'))
    if k in('clay','color'): s.world.node_tree.nodes; 
def puppet(t):
    K[:]=[.62,0,-.02] if WIDE else [.80,0,.05]; mood('night'); train(0); door(.48); p=A['old']; q=lambda a,b:smooth(a,b,t)
    p.pose(*PM,yaw=YAW-.35,head=(.6*math.sin(t*2.2),.25*math.sin(t*3.1),0),brow=1.3*max(0,math.sin(t*3)),btilt=.4,lid=1 if (t%1.0)<.17 else 0,must=math.sin(t*5),L=(.18,.22,.30+.30*math.sin(t*2.6)),Lk='open',Rr=(.18,-.22,.30-.30*math.sin(t*2.6)),Rk='open')
    cam_=vcam((.35,-2.7,1.35),(-1.13,.45,1.08),52,3.2,p.headworld()); key((1.2,-2.4,2.3),(-1.2,.45,1.2),30); W['flakes'].hide_render=True
def tunnel(t): K[:]=[1,0,.05]; W['flakes'].hide_render=False; SH['L6'](t)
J_=[('wire',lambda t:hero(t,'wire'),1.0,2.6),('clay',lambda t:hero(t,'clay'),1.9,3.6),('color',lambda t:hero(t,'color'),2.9,4.6),('lit',lambda t:hero(t,'lit'),3.9,5.6),('snow',lambda t:hero(t,'snow'),4.9,7.0),('puppet',puppet,0,3.4),('tunnel',tunnel,.3,3.6)]
if HALF: J_=[(n+'_h',f,a,b) for n,f,a,b in J_ if n in('wire','clay','color','lit','snow')]
if 'notunnel' in sys.argv: J_=[j for j in J_ if j[0]!='tunnel']
H_=bpy.app.handlers.frame_change_pre
for name,f,a,b in J_:
    os.makedirs(f'{out}/{name}',exist_ok=True); F0,F1=round(a*FPS),round(b*FPS); fr=[F0,(F0+F1)//2,F1-1] if mode=='test' else [i for i in range(F0,F1) if not os.path.exists(f'{out}/{name}/{i:04d}.png')]
    def fn(i,f=f):
        try: vl.material_override=None; off(); flat(False); f((i+HALF)/FPS)
        except Exception:
            import traceback; traceback.print_exc(); os._exit(1)
        s.cycles.seed=i*7+3
    H_.clear(); H_.append(lambda sc,dg=None:fn(sc.frame_current)); t0=time.time(); s.cycles.use_denoising=name!='wire'
    for i in fr: s.frame_set(i-1 if i else 1); s.frame_start=s.frame_end=i; s.render.filepath=f'{out}/{name}/'; bpy.ops.render.render(animation=True)
    print('T',name,len(fr),round((time.time()-t0)/max(1,len(fr)),2),flush=True)
