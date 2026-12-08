import bpy, math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path("visual_lab/output/body/rin_body_study.blend").resolve()))
out=Path("visual_lab/output/clothing");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
def mat(name,c):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);return m
fabric=mat("Outer robe ink",(.025,.032,.046))
edge=mat("Robe piping",(.10,.12,.15))
wrap=mat("Charcoal linen",(.13,.14,.16))
leather=mat("Dark leather",(.055,.037,.028))
steel=mat("Muted steel",(.29,.32,.36))
def mesh(name,v,f,m):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);d.materials.append(m)
    for p in d.polygons:p.use_smooth=True
    return o
def shell(name,rows,m,start=-math.pi,end=math.pi,n=64,fold=.008):
    v=[]
    for j,(z,rx,ry) in enumerate(rows):
        for i in range(n+1):
            a=start+(end-start)*i/n;w=fold*(math.sin(7*a+j*.5)+.35*math.sin(13*a-j*.6))
            v.append(((rx+w)*math.cos(a),(ry+w)*math.sin(a),z))
    f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(len(rows)-1) for i in range(n)]
    o=mesh(name,v,f,m);s=o.modifiers.new("Fabric thickness","SOLIDIFY");s.thickness=.005;return o
shell("Outer robe torso",[(.91,.18,.116),(1.06,.155,.106),(1.22,.20,.126),(1.34,.23,.128),(1.40,.20,.11)],fabric,fold=.009)
shell("Split robe skirt",[(.63,.23,.14),(.74,.21,.13),(.85,.18,.12),(.95,.18,.12)],fabric,start=-1.26,end=math.tau-1.88,fold=.012)
shell("Waist sash",[(.91,.19,.13),(.95,.193,.132),(1.00,.173,.12)],leather,fold=.003)
def box(name,loc,scale,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);be=o.modifiers.new("Edge softening","BEVEL");be.width=.004;be.segments=2;return o
def bar(name,a,b,width,depth,m):
    a,b=Vector(a),Vector(b);o=box(name,(a+b)/2,(width,depth,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
for s in [-1,1]:
    bar("Crossed lapel", (s*.15,-.12,1.38),(-s*.025,-.125,1.03),.055,.012,edge)
    box("Utility pouch",(s*.17,-.025,.89),(.09,.10,.13),leather)
    for i in range(7):
        t=i/6;x=s*(.45+.13*t);z=1.16-.09*t
        bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(x,0,z),major_radius=.045-.013*t,minor_radius=.0045)
        o=bpy.context.object;o.name="Forearm wrap";o.rotation_euler=Vector((s*.13,0,-.09)).to_track_quat('Z','Y').to_euler();o.data.materials.append(wrap)
    a=(s*.24,.15,1.46);b=(-s*.24,.17,.65)
    bar("Sword scabbard",a,b,.055,.045,leather)
    tip=Vector(a)+(Vector(a)-Vector(b)).normalized()*.17
    bar("Sword grip",a,tip,.028,.028,wrap)
    bar("Sword guard",(a[0]-.055,a[1],a[2]),(a[0]+.055,a[1],a[2]),.026,.026,steel)
    # Two cloth strips, fixed pose pending secondary-motion rig.
    v=[]
    for j in range(12):
        t=j/11;cx=s*(.05+.055*t);y=.083+.15*t;z=1.69-.18*t+.02*math.sin(t*5)
        v.extend([(cx-.014,y,z),(cx+.014,y,z)])
    o=mesh("Headband tie",v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(11)],fabric)
    o.modifiers.new("Ribbon thickness","SOLIDIFY").thickness=.002
box("Sash buckle",(0,-.139,.95),(.065,.015,.045),steel)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_outfit.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str((out/'rin_outfit.glb').resolve()),export_format='GLB',use_selection=True)
cam=scene.camera
for name,loc in [('front',(0,-5,.88)),('three_quarter',(3,-5,1.3)),('back',(0,5,.88))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.88))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
print("CLOTHING_STUDY_PASS")
