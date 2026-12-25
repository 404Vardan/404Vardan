"""Four small posters. Usage: minis.py break|twin|arch|valley out width height samples frames"""
import sys,math,os; sys.path.insert(0,'render')
from studio import *
import bmesh
N=72; which,out,rw,rh,sm=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); frames=eval(sys.argv[6])
CFG=dict(
 twin=('#B49BFF','#3A1187','FASHION\nTWIN',"Screenshot a fit.\nSee what you\nalready own."),
 arch=('#22C982','#06432C','ARCH\nVIZ',"See how a\ncomputer works,\nin 3D."),
 valley=('#62C6F7','#0C3F73','VALLEY\nPORTFOLIO',"My resume, as a\nfarm you walk\nthrough."))
CFG['break']=('#FF5A2B','#5A0C00','BREAK\nMY APP',"Paste a link.\nIt proves\nwhat's broken.")
wall,ink,title,line=CFG[which]
s=reset(rw,rh,sm,wall,wall_z=-1.6); bpy.context.object.visible_glossy=which not in('arch','valley'); Z=-1.59
D='fonts/DelaGothicOne.ttf'; F='fonts/FamiljenBold.ttf'
ti=text(title,D,(-4.45,1.75,Z),2,ink,fit=dict(twin=8.9,arch=7.2,valley=8.9).get(which,8.9))
text(line,F,(-4.35,-2.0,Z),.62,ink)
camera((0,0,18),10*19.6/18*.98); chrome_world(STUDIO)
k=area((-5,7,9),(3,3),'#FFFFFF',1450); f=area((5,-3,9),(6,6),'#FFFFFF',850); k.visible_glossy=f.visible_glossy=False
card((-7,3,8),(3,12),'#FFFFFF',1.8); card((4,-8,4),(12,6),'#FF2A6D',1.2); card((9,2,3),(4,9),'#FF7A00',1.1)
chrome=mat('chrome','#F2F3F6',1,.05)
def gloss(c):
    m=mat('g'+c,c,0,.14); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1; return m
def slab(w,h,d,r,m,parent=None,loc=(0,0,0)):
    """Rounded box: a rounded rectangle, extruded, with a soft edge."""
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; b=min(d*.3,.09); c.extrude=d/2-b; c.bevel_depth=b; c.bevel_resolution=5
    sp=c.splines.new('POLY'); pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(9): a=math.radians(a0+90*i/8); pts.append((cx+(r-b)*math.cos(a),cy+(r-b)*math.sin(a)))
    sp.points.add(len(pts)-1)
    for q,(x,y) in zip(sp.points,pts): q.co=(x,y,0,1)
    sp.use_cyclic_u=True; c.materials.append(m); o=bpy.data.objects.new('s',c); o.location=loc; o.parent=parent; bpy.context.collection.objects.link(o); return o
def ball(r,loc,m,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=loc); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=parent; return o
ease=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,t)))
rad=math.radians
if which=='break':
    win=empty((1.35,-2.05,-.1)); win.scale=(.9,)*3; slab(3.3,2.5,.34,.24,gloss('#FFF7F0'),win); slab(3.3,.52,.36,.2,gloss('#1238E8'),win,(0,1.0,.02))
    for i,c in enumerate(('#FF2A6D','#FFC21A','#FFFFFF')): ball(.1,(-1.35+i*.3,1.0,.2),gloss(c),win)
    slab(2.4,.2,.08,.09,gloss('#D9CFCB'),win,(-.2,.35,.19)); slab(1.7,.2,.08,.09,gloss('#D9CFCB'),win,(-.55,-.02,.19)); slab(1.2,.44,.14,.2,gloss('#FF2A6D'),win,(-.8,-.65,.2))
    P=empty((4.0,6.0,.45)); Lh=7.7; ball(1.02,(0,-Lh,0),chrome,P)
    bpy.ops.mesh.primitive_cylinder_add(radius=.26,depth=.4,location=(0,-Lh+1.08,0),rotation=(rad(90),0,0)); o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(); o.data.materials.append(chrome); o.parent=P
    for i in range(18):
        bpy.ops.mesh.primitive_torus_add(major_radius=.2,minor_radius=.062,major_segments=40,minor_segments=16,location=(0,-Lh+1.42+i*.36,0),rotation=(0,rad(90)*(i%2),0)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.scale.y=1.25; o.data.materials.append(chrome); o.parent=P
    def pose(t):
        P.rotation_euler=(0,0,rad(-1+12*math.sin(math.pi*t)))
        q=t*4; k=math.exp(-2.6*q)*math.sin(9*q)
        win.rotation_euler=(rad(3),rad(9-34*k),rad(5+13*k)); win.location=(1.35-.35*k,-2.05,-.1)
elif which=='twin':
    def hanger(m,loc):
        p=empty(loc); p.scale=(.86,)*3; r=.115
        hook=[(.40*math.cos(a)+0,.40*math.sin(a)-.36+.36,0) for a in [rad(200-i*250/16) for i in range(17)]]
        neck=[hook[-1],(.0,-.62,0),(0,-.95,0)]
        tube(hook+neck[1:],r*.8,m).parent=p
        body=[(0,-.9,0),(.35,-1.02,0),(1.2,-1.55,0),(1.95,-2.05,0),(2.1,-2.3,0),(1.8,-2.42,0),(1,-2.42,0),(0,-2.42,0),(-1,-2.42,0),(-1.8,-2.42,0),(-2.1,-2.3,0),(-1.95,-2.05,0),(-1.2,-1.55,0),(-.35,-1.02,0)]
        tube(body,r*1.35,m,True).parent=p; return p
    a,b=hanger(chrome,(2.9,-.35,-.35)),hanger(gloss('#FF2A6D'),(2.25,-.75,.55))
    for x,y in ((2.9,-.32),(2.25,-.72)): ball(.24,(x,y+.12,.0 if x>2.5 else .5),chrome)
    def pose(t):
        w=2*math.pi*t; a.rotation_euler=(0,rad(14*math.cos(w)),rad(11*math.sin(w))); b.rotation_euler=(0,rad(-14*math.cos(w)),rad(-11*math.sin(w)))
elif which=='arch':
    tilt=empty((2.35,-1.75,-.2)); tilt.scale=(.86,)*3; tilt.rotation_euler=(rad(-56),0,0); sp=empty(parent=tilt); lay=[empty(parent=sp) for _ in range(4)]
    slab(3.1,3.1,.3,.22,gloss('#0B2A22'),lay[0])
    for side in range(4):
        for i in range(6):
            u=(i-2.5)*.46; pts=[(1.45,u,0),(1.72,u,0),(1.86,u,-.06),(1.9,u,-.3),(1.98,u,-.36),(2.2,u,-.36)]; a=side*math.pi/2
            tube([(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z) for x,y,z in pts],.1,chrome).parent=lay[0]
    slab(2.5,2.5,.18,.16,gloss('#FFC21A'),lay[1])
    for i in range(3):
        for j in range(3): slab(.62,.62,.2,.1,gloss(('#FF2A6D','#1238E8','#FFFFFF')[(i+2*j)%3]),lay[2],((i-1)*.74,(j-1)*.74,0))
    slab(2.6,2.6,.24,.3,chrome,lay[3])
    def pose(t):
        o=ease(t/.3)-ease((t-.62)/.3); sp.rotation_euler=(0,0,rad(30)+math.pi/2*t)
        for i,(c,e) in enumerate(((0,-.35),(.24,.55),(.42,1.15),(.66,2.05))): lay[i].location.z=c+(e-c)*o
else:
    root=empty((2.55,-2.95,.1)); u=.40; green=gloss('#12A150'); red=gloss('#FF2A6D'); soil=gloss('#6B3418'); yel=gloss('#FFC21A'); cubes=[]
    def vox(x,y,z,m,order):
        bpy.ops.mesh.primitive_cube_add(size=u*.97); o=bpy.context.object; bv=o.modifiers.new('b','BEVEL'); bv.width=.05; bv.segments=4; o.data.materials.append(m); o.parent=root; o.location=(x*u,y*u,z*u); cubes.append((o,order))
    for x in range(-2,3):
        for z in range(-1,2): vox(x,-1,z,soil,None)
    for y in range(0,5): vox(0,y,0,green,y)
    for x,y,o in ((-1,1,2.4),(-2,2,3.2),(1,1,2.9),(2,2,3.7)): vox(x,y,0,green,o)
    for x in (-1,0,1):
        for z in (-1,0,1): vox(x,5,z,red,5+abs(x)*.4+abs(z)*.3)
    for x in (-1,0,1):
        for z in (-1,0,1): vox(x,6,z,yel if x==z==0 else red,6.2+abs(x)*.4+abs(z)*.3)
    for x,z in ((-1,-1),(1,-1),(-1,1),(1,1),(0,-1)): vox(x,7,z,red,7.6+.2*abs(x))
    def pop(t): 
        return 0 if t<=0 else 1 if t>=1 else 1-math.exp(-5*t)*math.cos(9*t)*(1-t)
    def pose(t):
        w=2*math.pi*t; root.rotation_euler=(rad(16),rad(-28+16*math.sin(w)),rad(-3+2*math.sin(w)))
        for o,k in cubes:
            if k is None: continue
            g=pop((t-.03-k*.032)/.14)*(1-ease((t-.84-(8-k)*.007)/.09)); o.scale=(max(g,.001),)*3; o.hide_render=g<.02
for fr in frames:
    p=f'{out}/{fr:04d}.png'
    if os.path.exists(p): continue
    pose(fr/N); s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
