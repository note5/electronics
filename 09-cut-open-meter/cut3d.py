# Building blocks for "cut it open" videos in Blender: glossy rounded shapes, bold flat walls, soft light, moving camera. Imported by make-meter.py.
import bpy,math,json,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
def lin(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))
_M={}
def mat(n,h='#ffffff',r=.35,m=0.,e=0.,eh=None,a=1.):
    if n in _M: return _M[n]
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(h),1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Emission Color'].default_value=(*lin(eh or h),1); b.inputs['Emission Strength'].default_value=e; b.inputs['Coat Weight'].default_value=.25 if m==0 and r<.5 else 0; b.inputs['Alpha'].default_value=a
    if a<1: x.surface_render_method='BLENDED'
    _M[n]=x; return x
def glow(n,s): _M[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=s
def fin(o,m,par=None,smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    if par: o.parent=par
    return o
def empty(n,loc=(0,0,0),par=None): o=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(o); o.location=loc; o.parent=par; return o
def rbox(loc,size,m,bev=.12,par=None,rot=(0,0,0),seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.49); b.segments=seg; b.limit_method='ANGLE'; w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True; return fin(o,m,par)
def cut(o,loc,size,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); c=bpy.context.object; c.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); c.hide_render=True; c.hide_viewport=True; c.parent=par; k=o.modifiers.new('c','BOOLEAN'); k.operation='DIFFERENCE'; k.object=c; k.solver='EXACT'
    i=o.modifiers.find('c') if False else len(o.modifiers)-1; o.modifiers.move(i,0); return o
def cyl(loc,r,h,m,axis='Z',par=None,bev=.05,v=48,r2=None):
    rot={'Z':(0,0,0),'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0)}[axis]
    (bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=v,location=loc,rotation=rot) if r2 is None else bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,vertices=v,location=loc,rotation=rot)); o=bpy.context.object
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True
    return fin(o,m,par)
def ball(loc,r,m,par=None): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=24,ring_count=12); return fin(bpy.context.object,m,par)
def tube(pts,r,m,par=None,smooth=True,res=12):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=res; c.use_fill_caps=True
    if smooth: s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); [(setattr(q,'co',p),setattr(q,'handle_left_type','AUTO'),setattr(q,'handle_right_type','AUTO')) for q,p in zip(s.bezier_points,pts)]
    else: s=c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(q,'co',(*p,1)) for q,p in zip(s.points,pts)]
    o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); o.parent=par; return o
def helix(a,b,r,n,wire,m,par=None):   # winding from x=a to x=b around the X axis, or a spring; centred on the empty it hangs from
    return tube([(a+(b-a)*k/(n*12),r*math.cos(k*math.pi/6),r*math.sin(k*math.pi/6)) for k in range(n*12+1)],wire,m,par,False)
def lathe(prof,m,loc=(0,0,0),par=None,v=64):   # prof: (radius, height) points, spun around Z
    me=bpy.data.meshes.new('l'); V=[(r*math.cos(2*math.pi*k/v),r*math.sin(2*math.pi*k/v),z) for r,z in prof for k in range(v)]; F=[(i*v+k,i*v+(k+1)%v,(i+1)*v+(k+1)%v,(i+1)*v+k) for i in range(len(prof)-1) for k in range(v)]; me.from_pydata(V,[],F); o=bpy.data.objects.new('l',me); bpy.context.scene.collection.objects.link(o); o.location=loc; return fin(o,m,par)
def screw(loc,r,m,dark,par=None,ang=.6):   # flat head facing the camera (-Y)
    cyl(loc,r,.22,m,'Y',par,.05); rbox((loc[0],loc[1]-.1,loc[2]),(r*1.55,.06,r*.3),dark,.01,par,(0,ang,0))
def text(t,loc,size,m,par=None,font='/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',align='CENTER',ext=.01):
    c=bpy.data.curves.new('x','FONT'); c.body=t; c.size=size; c.align_x=align; c.align_y='CENTER'; c.extrude=ext; c.font=bpy.data.fonts.load(font,check_existing=True); o=bpy.data.objects.new('x',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0); c.materials.append(m); o.parent=par; return o
def stage(res=(1080,1920),samples=24,amb=.75):
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100; sc.eevee.taa_render_samples=samples; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.compression=15
    try: sc.eevee.use_shadows=True; sc.eevee.use_raytracing=True; sc.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
    except Exception as e: print('eevee',e)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.8,.86,1,1); b.inputs[1].default_value=amb
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.lens=50; return sc,cam
def light(loc,tgt,e,s,col=(1,1,1)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def look(cam,p,t,lens=50): cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
def proj(sc,cam,p): v=world_to_camera_view(sc,cam,Vector(p)); return [round(v.x,4),round(1-v.y,4)]
sm=lambda a,b,t: (lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/max(1e-6,b-a))))
mixv=lambda a,b,q: tuple(x+(y-x)*q for x,y in zip(a,b))

class Flow:   # yellow current dots that run along a path; pos(t, speed, stop) with stop = part of the path (0..1) after which dots are hidden
    def __init__(f,pts,n,r,m,par=None): f.P=pts; f.L=[math.dist(a,b) for a,b in zip(pts,pts[1:])]; f.T=sum(f.L); f.d=[ball((0,0,0),r,m,par) for _ in range(n)]
    def at(f,s):
        for a,b,l in zip(f.P,f.P[1:],f.L):
            if s<=l: return mixv(a,b,s/l)
            s-=l
        return f.P[-1]
    def pos(f,t,v,show=True,stop=1.):
        for i,o in enumerate(f.d): q=(i/len(f.d)*f.T+t*v)%f.T; o.location=f.at(q); o.hide_render=not show or q>stop*f.T
def torus(loc,R,r,m,axis='Z',par=None): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=64,minor_segments=20,location=loc,rotation={'Z':(0,0,0),'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0)}[axis]); return fin(bpy.context.object,m,par)
def prism(loc,w,d,h,m,par=None): me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-d/2,0),(w/2,-d/2,0),(0,-d/2,h),(-w/2,d/2,0),(w/2,d/2,0),(0,d/2,h)],[],[(0,1,2),(5,4,3),(0,2,5,3),(2,1,4,5),(1,0,3,4)]); o=bpy.data.objects.new('p',me); bpy.context.scene.collection.objects.link(o); o.location=loc; b=o.modifiers.new('b','BEVEL'); b.width=.06; b.segments=3; return fin(o,m,par,False)
class Set:   # everything made inside "with Set(...)" is its own small stage at x; only the stage in use is rendered
    all=[]
    def __init__(s,x,col,floor=None,z=-5): s.x,s.col,s.floor,s.z=x,col,floor,z; Set.all.append(s)
    def __enter__(s):
        s.old=set(bpy.data.objects); s.root=empty('root',(s.x,0,0)); k=f'{s.x}'; rbox((0,8,0),(70,1,110),mat('w'+k,s.col,.7),.01,s.root)
        if s.floor: rbox((0,-4,s.z-.5),(70,25,1),mat('f'+k,s.floor,.55),.01,s.root)
        for l in (light((-14,-22,16),(0,0,0),4300,8,(1,.96,.9)),light((16,-18,3),(0,0,-1),1500,12,(.85,.9,1))): l.parent=s.root
        return s
    def __exit__(s,*a):
        s.c=bpy.data.collections.new(f'set{s.x}'); bpy.context.scene.collection.children.link(s.c)
        for o in set(bpy.data.objects)-s.old:
            for c in list(o.users_collection): c.objects.unlink(o)
            s.c.objects.link(o)
    def use(s):
        for q in Set.all: q.c.hide_render=q is not s
