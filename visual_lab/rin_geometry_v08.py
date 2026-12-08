import bpy, math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path("visual_lab/output/rin_v08"); out.mkdir(parents=True,exist_ok=True)
def material(name,c):
    m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
    return m
skin=material("Skin",(.62,.38,.25))
hair=material("Ink black hair",(.018,.024,.038))
mask=material("Black woven mask",(.035,.041,.052))
green=material("Jade iris",(.08,.39,.17))
white=material("Eye white",(.86,.83,.73))
black=material("Pupil",(.008,.009,.012))
metal=material("Headband plate",(.35,.40,.44))
def mesh(name,v,f,m):
    data=bpy.data.meshes.new(name); data.from_pydata(v,[],f); data.update()
    o=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(o); data.materials.append(m)
    for p in data.polygons: p.use_smooth=True
    return o
def rings(name,rows,m,n=48):
    v=[(rx*math.cos(i*math.tau/n),cy+ry*math.sin(i*math.tau/n),z) for z,rx,ry,cy in rows for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    return mesh(name,v,f,m)
def ell(name,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
rings("Head continuous contour",[(0,.12,.13,0),(.12,.29,.24,-.015),(.32,.39,.32,0),(.57,.46,.36,.02),(.80,.46,.35,.03),(1.0,.32,.27,.04),(1.08,.04,.04,.04)],skin)
rings("Mask fitted shell",[(.03,.15,.15,-.015),(.14,.31,.26,-.025),(.32,.445,.34,-.015),(.43,.474,.36,-.015)],mask)
# Surface-conforming graphic eyes and swept hair ribbons.
def face_y(x,z):
    return .02-.36*math.sqrt(max(.05,1-(x/.46)**2))
def patch(name,coords,mat,offset):
    v=[(x,face_y(x,z)-offset,z) for x,z in coords]
    return mesh(name,v,[tuple(range(len(v)))],mat)
for s in [-1,1]:
    ell("Ear",(s*.445,.025,.52),(.055,.06,.105),skin)
    def eye(name,pts,mat,offset):
        return patch(name,[(s*x,z) for x,z in pts],mat,offset)
    eye("Angular lash silhouette",[(.055,.56),(.11,.605),(.23,.625),(.35,.59),(.28,.535),(.15,.528)],black,.018)
    eye("Eye aperture",[(.075,.56),(.12,.589),(.23,.606),(.326,.585),(.27,.547),(.15,.54)],white,.023)
    for name,rx,rz,mat,off in [("Iris",.039,.029,green,.028),("Pupil",.016,.024,black,.032),("Catchlight",.008,.008,white,.036)]:
        eye(name,[(.20+rx*math.cos(i*math.tau/32),.574+rz*math.sin(i*math.tau/32)) for i in range(32)],mat,off)
    eye("Angular brow",[(.065,.638),(.16,.674),(.30,.681),(.35,.66),(.17,.65)],hair,.021)
ell("Hair main mass",(0,.09,.91),(.47,.36,.27),hair)
def lock(name,points,width):
    a,b,c,d=map(Vector,points);v=[];n=12;steps=20
    for j in range(steps+1):
        t=j/steps;u=1-t
        p=u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d
        tangent=(3*u*u*(b-a)+6*u*t*(c-b)+3*t*t*(d-c)).normalized()
        side=tangent.cross(Vector((0,1,0)))
        if side.length<.01:side=tangent.cross(Vector((1,0,0)))
        side.normalize();up=tangent.cross(side).normalized()
        w=width*(.72+.55*math.sin(math.pi*t))*(1-t)**.7+.001
        for i in range(n):
            q=i*math.tau/n
            v.append(tuple(p+side*w*math.cos(q)+up*w*.38*math.sin(q)))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(steps) for i in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range(steps*n,(steps+1)*n))])
    return mesh(name,v,f,hair)
for i in range(10):
    a=i*math.tau/10
    x,y=math.cos(a),math.sin(a)
    lock("Swept crown %02d"%i,[(.18*x,.08+.18*y,1.01),(.36*x,.10+.29*y,1.21),(.48*x,.20+.38*y,1.23),(.58*x,.29+.42*y,1.14+.08*math.sin(i))],.16)
for i in range(6):
    x=-.32+i*.13
    lock("Curved fringe %02d"%i,[(x*.6,-.17,1.08),(x-.07,-.36,1.03),(x+.02,-.42,.88),(x+.07,-.39,.70+.035*(i%3))],.105)
rings("Headband cloth",[(.72,.48,.365,.02),(.84,.48,.365,.02)],mask)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.36,.78))
o=bpy.context.object;o.name="Headband plate";o.scale=(.48,.045,.105);o.data.materials.append(metal)
be=o.modifiers.new("Rounded metal edges",'BEVEL');be.width=.035;be.segments=3
bpy.ops.object.camera_add(location=(1.7,-4,1.55))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.63))-cam.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene;scene.camera=cam
for loc,power,size in [((-3,-4,4),450,3),((3,-2,2),220,2),((0,3,3),500,2)]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,.6))-o.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Studio background');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.13,.16,.21,1)
cam.data.type='ORTHO';cam.data.ortho_scale=1.8
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False
for layer in scene.view_layers:layer.cycles.use_denoising=False
scene.render.resolution_x=768;scene.render.resolution_y=768;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_head_v08.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str((out/'rin_head_v08.glb').resolve()),export_format='GLB',use_selection=True)
for name,loc in [('front',(0,-4,.65)),('three_quarter',(2,-4,1.25)),('side',(4,0,.65))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.65))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)

import sys
sys.path.insert(0,str(Path("visual_lab").resolve()))
from anime_shader import apply_all
apply_all()
scene.view_settings.view_transform='Standard'
for name,loc in [('front',(0,-4,.65)),('three_quarter',(2,-4,1.25)),('side',(4,0,.65))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.65))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/('toon_'+name+'.png')).resolve());bpy.ops.render.render(write_still=True)
print("RIN_V08_PASS")
