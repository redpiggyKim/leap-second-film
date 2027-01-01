import bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler
FONT_M='/usr/share/fonts/truetype/nanum/NanumMyeongjoExtraBold.ttf'
FONT_G='/usr/share/fonts/truetype/nanum/NanumSquareB.ttf'
_f={}
def font(p):
    if p not in _f: _f[p]=bpy.data.fonts.load(p)
    return _f[p]
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
FOG=None
def foggroup():
    global FOG
    if FOG: return FOG
    g=bpy.data.node_groups.new('Fog','ShaderNodeTree')
    g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader')
    g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    n=g.nodes; i=n.new('NodeGroupInput'); o=n.new('NodeGroupOutput')
    cam=n.new('ShaderNodeCameraData'); d=n.new('ShaderNodeValue'); d.name='dens'; d.outputs[0].default_value=.02
    st=n.new('ShaderNodeValue'); st.name='start'; st.outputs[0].default_value=8
    sub=n.new('ShaderNodeMath'); sub.operation='SUBTRACT'; mx=n.new('ShaderNodeMath'); mx.operation='MAXIMUM'; mx.inputs[1].default_value=0
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; ng=n.new('ShaderNodeMath'); ng.operation='MULTIPLY'; ng.inputs[1].default_value=-1
    ex=n.new('ShaderNodeMath'); ex.operation='EXPONENT'; on=n.new('ShaderNodeMath'); on.operation='SUBTRACT'; on.inputs[0].default_value=1
    lp=n.new('ShaderNodeLightPath'); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'
    em=n.new('ShaderNodeEmission'); em.name='col'; mix=n.new('ShaderNodeMixShader'); L=g.links.new
    L(cam.outputs['View Distance'],sub.inputs[0]);L(st.outputs[0],sub.inputs[1]);L(sub.outputs[0],mx.inputs[0]);L(mx.outputs[0],mu.inputs[0]);L(d.outputs[0],mu.inputs[1])
    L(mu.outputs[0],ng.inputs[0]);L(ng.outputs[0],ex.inputs[0]);L(ex.outputs[0],on.inputs[1]);L(on.outputs[0],m2.inputs[0]);L(lp.outputs['Is Camera Ray'],m2.inputs[1])
    L(m2.outputs[0],mix.inputs[0]);L(i.outputs[0],mix.inputs[1]);L(em.outputs[0],mix.inputs[2]);L(mix.outputs[0],o.inputs[0])
    FOG=g; return g
def fog(col,dens,start=8):
    g=foggroup(); g.nodes['col'].inputs[0].default_value=lin(col); g.nodes['dens'].outputs[0].default_value=dens; g.nodes['start'].outputs[0].default_value=start
_m={}
def mat(name,col='#888888',rough=.8,metal=0,bump=0,bscale=60,sheen=0,emit=0,ecol=None,col2=None,cscale=4,coat=0,detail=3,spec=.3):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; n=t.nodes; b=n['Principled BSDF']; out=n['Material Output']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Specular IOR Level'].default_value=spec
    if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.4
    if coat: b.inputs['Coat Weight'].default_value=coat
    tc=n.new('ShaderNodeTexCoord')
    if bump:
        nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=bscale; nz.inputs['Detail'].default_value=detail
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
        t.links.new(tc.outputs['Object'],nz.inputs['Vector']); t.links.new(nz.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    if col2:
        nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=cscale; nz.inputs['Detail'].default_value=4
        r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65
        r.color_ramp.elements[0].color=lin(col); r.color_ramp.elements[1].color=lin(col2)
        t.links.new(tc.outputs['Object'],nz.inputs['Vector']); t.links.new(nz.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Color'].default_value=lin(ecol or col); b.inputs['Emission Strength'].default_value=emit
    g=n.new('ShaderNodeGroup'); g.node_tree=foggroup()
    t.links.new(b.outputs[0],g.inputs[0]); t.links.new(g.outputs[0],out.inputs[0])
    try: m.cycles.emission_sampling='NONE'
    except Exception: pass
    _m[name]=m; return m
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def empty(name,parent=None): return link(bpy.data.objects.new(name,None),parent)
def mesh(name,v,f,m,parent=None,smooth=True,loc=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(int(i) for i in q) for q in f]); me.update()
    if smooth: me.shade_smooth()
    if m: me.materials.append(m)
    o=link(bpy.data.objects.new(name,me),parent)
    if loc: o.location=loc
    return o
def lathe(name,prof,m,parent=None,seg=32,fold=None,sy=1,cap=True,loc=None,smooth=True):
    v=[];f=[];n=len(prof)
    for i,(r,z) in enumerate(prof):
        for k in range(seg):
            a=2*math.pi*k/seg; rr=r*(1+(fold(a,i/(n-1)) if fold else 0)); v.append((rr*math.cos(a),rr*math.sin(a)*sy,z))
    for i in range(n-1):
        for k in range(seg):
            k2=(k+1)%seg; f.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
    if cap: f.append(tuple(range(seg))[::-1]); f.append(tuple((n-1)*seg+k for k in range(seg)))
    return mesh(name,v,f,m,parent,smooth,loc)
def ell(name,r,m,parent=None,loc=(0,0,0),rot=(0,0,0),seg=24,rings=14,fn=None):
    if not hasattr(r,'__len__'): r=(r,r,r)
    v=[];f=[]
    for i in range(rings+1):
        th=math.pi*i/rings
        for k in range(seg):
            a=2*math.pi*k/seg; p=np.array([math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),math.cos(th)])
            if fn: p=fn(p)
            v.append(p*np.array(r))
    for i in range(rings):
        for k in range(seg):
            k2=(k+1)%seg; f.append((i*seg+k,(i+1)*seg+k,(i+1)*seg+k2,i*seg+k2))
    o=mesh(name,v,f,m,parent); o.location=loc; o.rotation_euler=rot; return o
def box(name,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),bev=.02,seg=2):
    x,y,z=[s/2 for s in size]
    v=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,v,f,m,parent,smooth=False); o.location=loc; o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg
    return o
def tubeverts(pts,rad,seg=12):
    pts=np.asarray(pts,float); n=len(pts); rad=np.broadcast_to(rad,(n,)) if not hasattr(rad,'__len__') else np.asarray(rad)
    tan=np.gradient(pts,axis=0); tan/=np.linalg.norm(tan,axis=1)[:,None]+1e-9
    ref=np.array([0,1,0.]) if abs(tan[0][1])<.9 else np.array([1,0,0.])
    u=np.cross(tan[0],ref); u/=np.linalg.norm(u); out=[]
    a=np.arange(seg)*2*np.pi/seg
    for i in range(n):
        u=u-tan[i]*np.dot(u,tan[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(tan[i],u)
        out.append(pts[i]+rad[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    return np.concatenate(out)
def tubefaces(n,seg=12):
    f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]
    f.append(tuple(range(seg))[::-1]); f.append(tuple((n-1)*seg+k for k in range(seg))); return f
def tube(name,pts,rad,m,parent=None,seg=12): return mesh(name,tubeverts(pts,rad,seg),tubefaces(len(pts),seg),m,parent)
def setv(o,v): 
    o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def bez(a,b,c,n=12):
    t=np.linspace(0,1,n)[:,None]; a,b,c=map(lambda q:np.asarray(q,float),(a,b,c)); return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def text(s,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),f=FONT_G,ext=.004,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.font=font(f); c.extrude=ext; c.align_x=align; c.align_y='CENTER'; c.materials.append(m)
    o=link(bpy.data.objects.new('t',c),parent); o.location=loc; o.rotation_euler=rot; return o
def light(kind,loc,energy,col,size=.2,parent=None,rot=(0,0,0),**k):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=lin(col)[:3]
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    for a,b in k.items(): setattr(l,a,b)
    o=link(bpy.data.objects.new('l',l),parent); o.location=loc; o.rotation_euler=rot; return o
def vis(o,on):
    for q in [o]+list(o.children_recursive): q.hide_render=not on
def noise2(x,y,seed=0):
    r=np.random.RandomState(seed); z=0
    for k in range(6):
        fx,fy=r.uniform(-1,1,2)*(1.2+k*1.1); z=z+np.sin(x*fx+y*fy+r.uniform(0,6.28))/(1.5+k*.8)
    return z
def bake(objs,parent=None,name='baked'):
    """join evaluated meshes into one object, in parent space"""
    dg=bpy.context.evaluated_depsgraph_get(); inv=parent.matrix_world.inverted() if parent else Matrix()
    V=[];LV=[];LT=[];MI=[];SM=[];mats=[];off=0
    for o in objs:
        if o.type not in('MESH','FONT'): continue
        e=o.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices)
        if n==0: continue
        co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); T=np.array(inv@o.matrix_world); V.append(co@T[:3,:3].T+T[:3,3])
        li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); 
        lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi)
        if np.linalg.det(T[:3,:3])<0: print('neg',o.name)
        sm=np.empty(len(me.polygons),bool); me.polygons.foreach_get('use_smooth',sm)
        mp=[]
        for m in (me.materials or [None]):
            if m is not None: m=bpy.data.materials[m.name]
            if m not in mats: mats.append(m)
            mp.append(mats.index(m))
        LV.append(li+off); LT.append(lt); MI.append(np.array(mp)[np.minimum(mi,len(mp)-1)]); SM.append(sm); off+=n; e.to_mesh_clear()
    V=np.concatenate(V);LV=np.concatenate(LV);LT=np.concatenate(LT);MI=np.concatenate(MI);SM=np.concatenate(SM)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(LV)); me.loops.foreach_set('vertex_index',LV)
    me.polygons.add(len(LT)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(LT)[:-1]]).astype(np.int32)); 
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',MI.astype(np.int32)); me.polygons.foreach_set('use_smooth',SM); me.update(calc_edges=True); me.validate()
    q=link(bpy.data.objects.new(name,me),parent)
    for o in objs:
        if o.type in('MESH','FONT'): bpy.data.objects.remove(o)
    return q
def bakegroup(parent,skip=()):
    """bake everything under parent except subtrees in skip; nested empties flattened"""
    out=[]
    def rec(o):
        for c in o.children:
            if c in skip: continue
            if c.type in('MESH','FONT'): out.append(c)
            rec(c)
    rec(parent); bpy.context.view_layer.update(); return bake(out,parent,parent.name+'_b')
