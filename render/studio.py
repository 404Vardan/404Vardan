import bpy, math, os
from mathutils import Vector
def reset(w, h, samples, wall, wall_z=-1.25, floor=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; r = s.render
    r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100
    c=s.cycles; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.seed=1
    c.caustics_reflective=False; c.caustics_refractive=False
    r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=int(os.environ.get('T','4'))
    s.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'
    world=bpy.data.worlds.new('w'); s.world=world; world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.014,.03,1)
    if wall:
        bpy.ops.mesh.primitive_plane_add(size=80, location=(0,0,wall_z))
        bpy.context.object.data.materials.append(mat('wall', wall, 0, .85, spec=.15))
    return s
def lin(hexs):
    h=hexs.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1,)
def mat(name, col, metal, rough, spec=.5, **kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
def aim(o, target=(0,0,0)):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc, size, col, power, target=(0,0,0)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size, l.size_y=size
    l.color=lin(col)[:3]; l.energy=power; o=bpy.data.objects.new('a',l); o.location=loc
    bpy.context.collection.objects.link(o); aim(o,target); return o
def camera(loc, width_at_target, target=(0,0,0), lens=70):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc
    bpy.context.collection.objects.link(o); aim(o,target); bpy.context.scene.camera=o
    d=(Vector(loc)-Vector(target)).length; c.angle=2*math.atan(width_at_target/2/d); return o
def chrome_world(stops, axis_mix=(0,1,0), rot=0.0):
    """Gradient room that only mirrors can see; it never lights the paper."""
    nt=bpy.context.scene.world.node_tree; N=nt.nodes; L=nt.links; out=N['World Output']; base=N['Background']
    tc=N.new('ShaderNodeTexCoord'); dot=N.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; dot.inputs[1].default_value=axis_mix
    mp=N.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1
    cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements
    while len(e)>1: e.remove(e[0])
    e[0].position=(stops[0][0]+1)/2; e[0].color=lin(stops[0][1])
    for p,c in stops[1:]: x=e.new((p+1)/2); x.color=lin(c)
    bg=N.new('ShaderNodeBackground'); lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader')
    L.new(tc.outputs['Generated'],dot.inputs[0]); L.new(dot.outputs['Value'],mp.inputs[0]); L.new(mp.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],bg.inputs[0])
    L.new(lp.outputs['Is Glossy Ray'],mx.inputs[0]); L.new(base.outputs[0],mx.inputs[1]); L.new(bg.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    return dot
def card(loc,size,col,strength=1.0,target=(0,0,0)):
    """Coloured bounce card seen only in reflections."""
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc); o=bpy.context.object; o.scale=(size[0],size[1],1)
    m=bpy.data.materials.new('card'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=lin(col); em.inputs[1].default_value=strength
    ou=nt.nodes.new('ShaderNodeOutputMaterial'); soft_edge(nt,em,ou); o.data.materials.append(m)
    o.visible_camera=o.visible_diffuse=o.visible_shadow=False; aim(o,target); return o
STUDIO=[(-1,'#0A0F2E'),(-.62,'#1B2A78'),(-.40,'#7F8DB8'),(-.24,'#F4F5F8'),(.02,'#C9CEDA'),(.14,'#5D6680'),(.22,'#B9C0D0'),(.45,'#FFFFFF'),(.72,'#A8B0C6'),(1,'#39435F')]
def soft_edge(nt,em,ou):
    N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'],sep.inputs[0]); f=[]
    for ax in 'XY':
        a=N.new('ShaderNodeMath'); a.operation='PINGPONG'; a.inputs[1].default_value=.5; L.new(sep.outputs[ax],a.inputs[0])
        m=N.new('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; m.inputs[2].default_value=.34; L.new(a.outputs[0],m.inputs[0]); f.append(m)
    k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(f[0].outputs[0],k.inputs[0]); L.new(f[1].outputs[0],k.inputs[1])
    t=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(k.outputs[0],mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],ou.inputs[0])
def text(body,font,loc,size,col,align='LEFT',fit=None,weight=None):
    c=bpy.data.curves.new('t','FONT'); c.body=body; c.font=bpy.data.fonts.load(os.path.abspath(font)); c.size=size; c.align_x=align
    o=bpy.data.objects.new('t',c); o.location=loc; bpy.context.collection.objects.link(o)
    if weight: c.offset=weight
    c.space_line=.92
    if fit:
        bpy.context.view_layer.update(); k=fit/o.dimensions.x; c.size*=k; bpy.context.view_layer.update()
    m=mat('ink',col,0,.8,spec=.1); c.materials.append(m); return o
def tube(points,r,material,cyclic=False,taper=None):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.resolution_u=16; c.use_fill_caps=True
    sp=c.splines.new('NURBS' if len(points)>3 else 'POLY'); sp.points.add(len(points)-1)
    for i,p in enumerate(points):
        sp.points[i].co=(*p,1)
        if taper: sp.points[i].radius=taper(i/(len(points)-1))
    sp.use_endpoint_u=True; sp.use_cyclic_u=cyclic; c.materials.append(material)
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); return o
def empty(loc=(0,0,0),parent=None):
    o=bpy.data.objects.new('e',None); o.location=loc; o.parent=parent; bpy.context.collection.objects.link(o); return o
