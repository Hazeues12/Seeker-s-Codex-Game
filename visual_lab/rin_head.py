import bpy, math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path("visual_lab/output/rin"); out.mkdir(parents=True,exist_ok=True)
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
for s in [-1,1]:
    ell("Ear", (s*.47,.015,.52),(.065,.065,.115),skin)
    ell("Eye socket", (s*.20,-.317,.57),(.151,.028,.054),black)
    ell("Eye white", (s*.20,-.337,.57),(.132,.020,.041),white)
    ell("Iris", (s*.20,-.355,.57),(.043,.010,.039),green)
    ell("Pupil", (s*.20,-.364,.57),(.019,.005,.028),black)
    ell("Catchlight", (s*.20-.015,-.369,.584),(.009,.003,.009),white)
    ell("Brow", (s*.20,-.34,.644),(.145,.016,.018),hair)
ell("Hair cap",(0,.08,.87),(.50,.37,.30),hair)
def lock(name,points,width):
    v=[]; n=12
    for j,(x,y,z) in enumerate(points):
        radius=width*(1-j/(len(points)-1))+.003
        for i in range(n):
            a=i*math.tau/n;v.append((x+radius*math.cos(a),y+radius*.65*math.sin(a),z))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(points)-1) for i in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range((len(points)-1)*n,len(points)*n))])
    return mesh(name,v,f,hair)
for i in range(12):
    a=i*math.tau/12
    lock("Crown lock %02d"%i,[(.27*math.cos(a),.08+.23*math.sin(a),.91),(.42*math.cos(a),.10+.32*math.sin(a),1.12),(.60*math.cos(a),.13+.45*math.sin(a),1.17+.08*math.sin(i*2))],.19)
for i in range(7):
    x=-.39+i*.13
    lock("Fringe %02d"%i,[(x*.7,-.19,1.02),(x,-.34,.89),(x-.05,-.40,.72+.04*(i%2))],.13)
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
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64;scene.cycles.use_denoising=False
for layer in scene.view_layers:layer.cycles.use_denoising=False
scene.render.resolution_x=768;scene.render.resolution_y=768;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_head_v02.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str((out/'rin_head_v02.glb').resolve()),export_format='GLB',use_selection=True)
for name,loc in [('front',(0,-4,.65)),('three_quarter',(2,-4,1.25)),('side',(4,0,.65))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.65))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
import sys
sys.path.insert(0,str(Path("visual_lab").resolve()))
from anime_shader import apply_all
apply_all()
scene.view_settings.view_transform='Standard'
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_toon_study.blend').resolve()))
for name,loc in [('front',(0,-4,.65)),('three_quarter',(2,-4,1.25)),('side',(4,0,.65))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.65))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/('toon_'+name+'.png')).resolve());bpy.ops.render.render(write_still=True)
from face_normals import apply_face_normals
apply_face_normals()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_custom_normals.blend').resolve()))
for name,loc in [('front',(0,-4,.65)),('three_quarter',(2,-4,1.25)),('side',(4,0,.65))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.65))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/('normals_'+name+'.png')).resolve());bpy.ops.render.render(write_still=True)
print("RIN_HEAD_PASS")
