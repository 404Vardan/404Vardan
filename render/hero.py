import sys, math, os; sys.path.insert(0,'render')
import numpy as np, bpy
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.measure import marching_cubes
from studio import *
from fields import RES, W, H
N=144; out,rw,rh,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); frames=eval(sys.argv[5])
f=np.load('fields.npz'); A,B,M=f['a'],f['b'],f['m']; ny,nx=A.shape
X=(np.arange(nx)-nx/2)*RES; Y=(np.arange(ny)-ny/2)*RES; XX,YY=np.meshgrid(X,Y)
ss=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip(t,0,1))
def phi(fr):
    t=fr/N
    # hold 404, melt left to right, hold name, melt back right to left
    lag=.055*(XX/W+.5)+.02*np.sin(YY*1.7+1)
    s=ss((t-.20-lag)/.20)-ss((t-.70-.055*(.5-XX/W)-.02*np.sin(YY*1.7))/.20)
    w=4*s*(1-s); k=.88*w
    p=(1-k)*((1-s)*A+s*B)+k*M
    for sg in (3,6): p=p*(1-w)+w*gaussian_filter(p,sg)
    rip=.045*np.sin(XX*1.3+2*math.pi*t*3)*np.cos(YY*2.4-2*math.pi*t*2)+.02*np.sin(XX*2.6-YY*2+2*math.pi*t*4)
    return p+w*rip
DS=2; ZN=64
def build(fr):
    p=phi(fr); q=p[::DS,::DS]; zmax=math.sqrt(max(p.max(),.01))+.06
    z=np.linspace(-zmax,zmax,ZN); vol=q[:,:,None]-z*z
    v,fc,_,_=marching_cubes(vol,0,spacing=(DS,DS,z[1]-z[0]))
    gy,gx=np.gradient(p,RES)
    c=[v[:,0],v[:,1]]; nxv=-map_coordinates(gx,c,order=1); nyv=-map_coordinates(gy,c,order=1); zz=v[:,2]-zmax
    n=np.stack([nxv,nyv,2*zz],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    co=np.stack([v[:,1]*RES-W/2,v[:,0]*RES-H/2,zz],1)
    tri=co[fc]; fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    if (fn*n[fc[:,0]]).sum()<0: fc=fc[:,::-1]
    me=bpy.data.meshes.new('m'); me.from_pydata(co.tolist(),[],fc.tolist()); me.shade_smooth()
    me.normals_split_custom_set_from_vertices(n.tolist()); return me
s=reset(rw,rh,sm,'#1238E8'); chrome=mat('chrome','#F2F3F6',1,.045)
ob=bpy.data.objects.new('o',bpy.data.meshes.new('e')); bpy.context.collection.objects.link(ob)
camera((0,-1.6,17),21 if rw/rh>3 else 11,(0,0,0))  # wide = slim strip
dot=chrome_world(STUDIO)
key=area((-5,6,9),(4,3),'#FFFFFF',1500); fill=area((7,-3,8),(5,5),'#C9D3FF',260)
key.visible_glossy=fill.visible_glossy=False
strip=card((7,2,7),(2.2,14),'#FFFFFF',1.8); pink=card((5,-7,5),(11,5),'#FF1F6B',1.3); org=card((-9,-4,4),(5,8),'#FF6A00',1.3)
for fr in frames:
    if os.path.exists(f'{out}/{fr:04d}.png'): continue
    a=2*math.pi*fr/N
    me=build(fr); old=ob.data; ob.data=me; bpy.data.meshes.remove(old); me.materials.append(chrome)
    ob.rotation_euler=(math.radians(-5+3*math.cos(a)),math.radians(11*math.sin(a)),math.radians(1.2*math.sin(a+1)))
    strip.location=(9*math.cos(a),2,7); pink.location=(6*math.sin(a),-7,5); dot.inputs[1].default_value=(.22*math.sin(a),.96,.12*math.cos(a))
    for o in (strip,pink): aim(o)
    s.render.filepath=os.path.abspath(f'{out}/{fr:04d}.png'); bpy.ops.render.render(write_still=True)
