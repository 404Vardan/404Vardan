import sys,math,os; sys.path.insert(0,'render')
import numpy as np, fields as Fd
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from studio import *
WORDS=['Python','TypeScript','JavaScript','React','Next.js','FastAPI','PostgreSQL','Docker','Git']
f=ImageFont.truetype('fonts/BagelFatOne.ttf',184); PAD=60; H=300
x=0; im=Image.new('L',(18000,H),0); d=ImageDraw.Draw(im)
for w in map(str.upper,WORDS):
    d.ellipse((x+PAD,132,x+PAD+52,184),fill=255); x+=PAD*2+52
    for c in w: d.text((x,28),c,font=f,fill=255); x+=int(f.getlength(c))+10
L=int(x); L-=L%2; im=im.crop((0,0,L,H)); print('len',L)
m=ndi.gaussian_filter(np.asarray(im,float)[::-1]/255,.8)>.5; m=ndi.binary_erosion(m,iterations=1)
Fd.RES=RES=1/150; m[[0,-1]]=False
lab,_=ndi.label(m); p=Fd.inflate(m,1.4)
W,Hh=L*RES,H*RES; z=np.linspace(-.5,.5,40); v,fc,_,_=marching_cubes(p[:,:,None]-z*z,0,spacing=(1,1,z[1]-z[0]))
p=p; gy,gx=np.gradient(p,RES); c=[v[:,0],v[:,1]]; zz=v[:,2]-.5
n=np.stack([-ndi.map_coordinates(gx,c,order=1),-ndi.map_coordinates(gy,c,order=1),2*zz],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
co=np.stack([v[:,1]*RES-W/2,v[:,0]*RES-Hh/2,zz],1); t=co[fc]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
if (fn*n[fc[:,0]]).sum()<0: fc=fc[:,::-1]
s=reset(L//2,H//2,32,None); s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
me=bpy.data.meshes.new('m'); me.from_pydata(co.tolist(),[],fc.tolist()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(n.tolist())
me.materials.append(mat('chrome','#F2F3F6',1,.05)); o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o)
cam=camera((0,0,20),W); cam.data.type='ORTHO'; cam.data.ortho_scale=W
chrome_world([(-1,'#0A0F2E'),(-.7,'#1238E8'),(-.5,'#FF1F6B'),(-.34,'#FF8A3A'),(-.22,'#F4F5F8'),(.02,'#C9CEDA'),(.14,'#5D6680'),(.24,'#B9C0D0'),(.45,'#FFFFFF'),(.72,'#8A93AD'),(1,'#1B2340')])
s.render.filepath=os.path.abspath('ribbon.png'); bpy.ops.render.render(write_still=True)
