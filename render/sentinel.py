import sys,math,os; sys.path.insert(0,'render')
from studio import *
import bmesh
N=88; out,rw,rh,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); frames=eval(sys.argv[5])
s=reset(rw,rh,sm,'#FF6FAE',wall_z=-1.5); Z=-1.49; MINI=rh/rw>.6  # the squarer grid version
D='fonts/DelaGothicOne.ttf'; F='fonts/FamiljenBold.ttf'
text('SENTINEL',D,(-4.45,1.85,Z) if MINI else (-5.72,-2.18,Z),2,'#D3120A',fit=8.9 if MINI else 11.4)
text('Reads your logs\nand explains\nwhat broke.' if MINI else 'Reads your production logs\nand explains what broke.\nWorks offline.',F,(-4.35,-2.0,Z) if MINI else (-5.6,1.78,Z),.62 if MINI else .56,'#D3120A')
camera((0,0,18),(10 if MINI else 12)*19.5/18*.985,(0,0,0))
chrome_world(STUDIO)
k=area((-5,7,9),(3,3),'#FFFFFF',1500); f=area((6,-3,9),(6,6),'#FFE3EE',900); k.visible_glossy=f.visible_glossy=False
card((-7,3,8),(3,12),'#FFFFFF',1.8); card((4,-8,4),(12,6),'#FF2A6D',1.2); card((9,2,3),(4,9),'#FF7A00',1.1)
chrome=mat('chrome','#F2F3F6',1,.05)
CX,CY=(2.35,-1.0) if MINI else (3.1,.5); root=empty((CX,CY,.35)); root.scale=(.98 if MINI else .87,)*3; R=1.62
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=R); ball=bpy.context.object; bpy.ops.object.shade_smooth(); ball.parent=root
m=mat('eye','#FFFFFF',0,.12); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1; ball.data.materials.append(m)
nt=m.node_tree;Nn=nt.nodes;L=nt.links
tc=Nn.new('ShaderNodeTexCoord'); no=Nn.new('ShaderNodeVectorMath'); no.operation='NORMALIZE'; L.new(tc.outputs['Object'],no.inputs[0])
sp=Nn.new('ShaderNodeSeparateXYZ'); L.new(no.outputs[0],sp.inputs[0]); ac=Nn.new('ShaderNodeMath'); ac.operation='ARCCOSINE'; L.new(sp.outputs['Z'],ac.inputs[0])
# iris fibres: noise sampled around the angle, stretched along the radius
at=Nn.new('ShaderNodeMath'); at.operation='ARCTAN2'; L.new(sp.outputs['Y'],at.inputs[0]); L.new(sp.outputs['X'],at.inputs[1])
sn=Nn.new('ShaderNodeVectorMath'); sn.operation='NORMALIZE'; cb=Nn.new('ShaderNodeCombineXYZ'); L.new(sp.outputs['X'],cb.inputs[0]); L.new(sp.outputs['Y'],cb.inputs[1]); L.new(cb.outputs[0],sn.inputs[0])
nz=Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=3; L.new(sn.outputs[0],nz.inputs['Vector'])
ir=Nn.new('ShaderNodeValToRGB'); ir.color_ramp.elements[0].position=.36; ir.color_ramp.elements[0].color=lin('#0A1FA8'); ir.color_ramp.elements[1].position=.64; ir.color_ramp.elements[1].color=lin('#3F7BFF'); L.new(nz.outputs[0],ir.inputs[0])
def step(edge,w=.012):
    r=Nn.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=edge-w; r.inputs[2].default_value=edge+w; L.new(ac.outputs[0],r.inputs[0]); return r.outputs[0]
def mix(fac,a,b):
    x=Nn.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(fac,x.inputs[0])
    for i,v in ((6,a),(7,b)):
        if isinstance(v,str): x.inputs[i].default_value=lin(v)
        else: L.new(v,x.inputs[i])
    return x.outputs[2]
c=mix(step(.25),'#020308',ir.outputs[0]); c=mix(step(.52,.03),c,'#050B3A'); c=mix(step(.585),c,'#FFF6F2'); L.new(c,m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def lid(sign):
    pv=empty(parent=root); bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=R*1.07); o=bpy.context.object
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.rotate(bm,verts=bm.verts,matrix=__import__('mathutils').Matrix.Rotation(math.pi/2,3,'X'))
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,sign,0),clear_inner=True); bm.to_mesh(o.data); bm.free()
    so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07; so.offset=1
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(chrome); o.parent=pv
    r=R*1.1; e=tube([(r*math.cos(t),0,r*math.sin(t)) for t in [2*math.pi*i/48 for i in range(48)]],.085,chrome,True); e.parent=pv
    if sign>0:
        for i in range(7):
            t=math.radians(90+(i-3)*19); x,z=math.cos(t),math.sin(t); Lh=.62+.14*math.cos((i-3)*.5)
            pts=[(x*(r+.02+Lh*q),.62*Lh*q*q*1.5,z*(r+.02+Lh*q*.75)) for q in (0,.25,.5,.75,1)]
            l=tube(pts,.085,chrome,taper=lambda q:1-.8*q); l.parent=pv
    return pv
up,lo=lid(1),lid(-1)
ease=lambda t:t*t*(3-2*t)
def keys(ks,t):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if a<=t<=b: return x+(y-x)*ease((t-a)/(b-a) if b>a else 1)
# darts and holds, the way eyes really move, with a blink hiding the biggest jump
YAW=[(0,-24),(.16,-24),(.21,8),(.36,8),(.40,30),(.56,30),(.63,-2),(.86,-2),(.92,-24),(1,-24)]
PIT=[(0,12),(.16,12),(.21,6),(.36,6),(.40,-6),(.56,-6),(.63,0),(.86,0),(.92,12),(1,12)]
LID=[(0,1),(.55,1),(.595,0),(.615,0),(.68,1),(.72,1),(.745,.45),(.80,.45),(.86,1),(1,1)]
for fr in frames:
    p=f'{out}/{fr:04d}.png'
    if os.path.exists(p): continue
    t=fr/N; y,pi,l=keys(YAW,t),keys(PIT,t),keys(LID,t); a=2*math.pi*t
    ball.rotation_euler=(math.radians(pi),math.radians(y),0)
    up.rotation_euler=(math.radians(-(4+(42+pi*-.5)*l)),0,0); lo.rotation_euler=(math.radians(-4+(34)*l),0,0)
    root.rotation_euler=(math.radians(3*math.sin(a)),math.radians(y*.3),math.radians(-7+2*math.sin(a))); root.location.y=CY+.05*math.sin(a)
    s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
