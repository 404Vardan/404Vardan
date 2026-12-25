import sys,math,os; sys.path.insert(0,'render')
from studio import *
N=88; out,rw,rh,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); frames=eval(sys.argv[5])
s=reset(rw,rh,sm,'#FFB414',wall_z=-1.5); Z=-1.49; MINI=rh/rw>.6  # the squarer grid version
D='fonts/DelaGothicOne.ttf'; F='fonts/FamiljenBold.ttf'; INK='#6B0F2E'
text('SAARTHI',D,(-4.45,1.75,Z) if MINI else (-5.72,.62,Z),2,INK,fit=8.9 if MINI else 11.4)
text('Finds welfare\nschemes you\nqualify for.' if MINI else 'Finds the welfare schemes\nyou qualify for, and shows\nthe rule behind each answer.',F,(-4.35,-2.0,Z) if MINI else (-.95,-.72,Z),.62 if MINI else .56,INK)
camera((0,0,18),(10 if MINI else 12)*19.5/18*.985,(0,0,0)); chrome_world(STUDIO)
k=area((-5,7,9),(3,3),'#FFFFFF',1500); f=area((6,-3,9),(6,6),'#FFF0D0',900); k.visible_glossy=f.visible_glossy=False
card((-7,3,8),(3,12),'#FFFFFF',1.8); card((4,-8,4),(12,6),'#FF7A00',1.2); card((9,2,3),(4,9),'#FF2A6D',1.2)
chrome=mat('chrome','#F2F3F6',1,.05); red=mat('lacquer','#E0142A',0,.15); red.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1
CX,CY=(2.3,-1.1) if MINI else (-3.45,-.86); root=empty((CX,CY,.2)); root.scale=(.9 if MINI else .83,)*3; wheel=empty(parent=root); R=1.75
def ring(r,th,sq=1):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=th,major_segments=160,minor_segments=40); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.scale.z=sq; o.data.materials.append(chrome); o.parent=wheel
ring(R,.25); ring(R*.70,.055)
for i in range(12):
    a=2*math.pi*i/12; u=(math.cos(a),math.sin(a)); prof=lambda q:.75+.9*math.exp(-((q-.42)/.13)**2)
    t=tube([(u[0]*r,u[1]*r,0) for r in [.3+(R-.35)*j/14 for j in range(15)]],.062,chrome,taper=prof); t.parent=wheel
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.13,location=(u[0]*(R+.27),u[1]*(R+.27),0)); b=bpy.context.object; bpy.ops.object.shade_smooth(); b.data.materials.append(chrome); b.parent=wheel
needle=empty((0,0,.42),root)
def blade(sgn,m):
    L,w,h=1.52,.27,.15; v=[(0,sgn*L,0),(w,0,0),(-w,0,0),(0,0,h),(0,0,-h)]
    fs=[(0,1,3),(0,3,2),(0,4,1),(0,2,4),(1,4,3),(2,3,4)]
    me=bpy.data.meshes.new('b'); me.from_pydata(v,[],fs); me.validate(); o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    bv=o.modifiers.new('b','BEVEL'); bv.width=.018; bv.segments=4; me.materials.append(m); o.parent=needle
blade(1,red); blade(-1,chrome)
for r,z in ((.36,0),(.2,.52)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=(0,0,z)); b=bpy.context.object; bpy.ops.object.shade_smooth(); b.scale.z=.6; b.data.materials.append(chrome); b.parent=root
def spring(t,t0): 
    t=(t-t0)*4.8
    return 0 if t<0 else 1-math.exp(-3.1*t)*math.cos(9.5*t)
for fr in frames:
    p=f'{out}/{fr:04d}.png'
    if os.path.exists(p): continue
    t=fr/N; a=2*math.pi*t
    wheel.rotation_euler=(0,0,-2*math.pi/12*2*t)
    needle.rotation_euler=(0,0,math.radians(38-88*spring(t,.06)+88*spring(t,.53)*1.0))
    root.rotation_euler=(math.radians(-17+5*math.sin(a)),math.radians(19+6*math.cos(a)),0); root.location.y=CY+.05*math.sin(a)
    s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
