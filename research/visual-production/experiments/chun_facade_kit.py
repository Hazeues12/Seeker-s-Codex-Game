import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path("visual_lab/output/facade_kit");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
def mat(name,c,rough=.7,emit=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
    if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
    return m
wood=mat('Cedar',(.18,.075,.035));trim=mat('Dark carved timber',(.065,.035,.025));plaster=mat('Warm plaster',(.50,.34,.22));cool=mat('Blue grey plaster',(.25,.32,.35));roof=mat('Blue slate',(.055,.09,.14));ridge=mat('Roof ridge',(.10,.16,.20));paper=mat('Window paper',(.74,.50,.23));lantern=mat('Lantern amber',(1,.35,.055),emit=1.8);cloth=mat('Muted vermilion cloth',(.45,.085,.06));stone=mat('Foundation stone',(.23,.26,.27));iron=mat('Iron fittings',(.07,.08,.09),.35)
parts=[]
def box(name,loc,dim,m,bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Edge bevel','BEVEL');mod.width=bevel;mod.segments=2
    parts.append(o);return o
def mesh(name,v,f,m):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);d.materials.append(m);parts.append(o);return o
def cylinder(name,loc,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=h,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(m);parts.append(o);return o
def window(x,z,w,h,lit=False):
    box('Window recess',(x,-1.015,z),(w+.15,.08,h+.15),trim)
    box('Paper panel',(x,-1.066,z),(w,.035,h),lantern if lit else paper,.004)
    for a in [-.5,-.25,0,.25,.5]:box('Lattice upright',(x+a*w,-1.09,z),(.035,.05,h+.05),wood,.003)
    for a in [-.5,0,.5]:box('Lattice rail',(x,-1.095,z+a*h),(w+.05,.05,.04),wood,.003)
def curved_roof(z,width,depth,center_y=0,rise=.65):
    # curved cross-section, tiled ribs on both slopes; front is negative Y.
    n=8;v=[];f=[]
    for i in range(n+1):
        t=-1+2*i/n;y=center_y+t*depth/2
        zz=z+rise*(1-abs(t))**1.6+.10*abs(t)**6
        v.extend([(-width/2,y,zz),(width/2,y,zz)])
    for i in range(n):f.append((2*i,2*i+1,2*i+3,2*i+2))
    o=mesh('Swept roof surface',v,f,roof);o.modifiers.new('Roof thickness','SOLIDIFY').thickness=.07
    for i in range(1,18):
        x=-width/2+i*width/18
        for j in range(n):
            a=Vector((x,v[2*j][1],v[2*j][2]+.035));b=Vector((x,v[2*j+2][1],v[2*j+2][2]+.035))
            ob=box('Roof tile rib',(a+b)/2,(.052,.045,(b-a).length+.018),ridge,.006);ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    box('Ridge beam',(0,center_y,z+rise+.08),(width+.15,.15,.16),ridge,.025)
def frame(height,fill):
    box('Foundation',(0,0,.15),(4.4,2.3,.30),stone,.035)
    box('Facade core',(0,0,height/2+.15),(4.10,2,height),fill)
    for x in [-2.05,2.05]:box('Corner post',(x,-1.025,height/2+.15),(.19,.23,height),trim)
    for z in [.36,height+.10]:box('Facade beam',(0,-1.055,z),(4.3,.23,.18),wood)
def lamp(x,z):
    box('Lantern bracket',(x,-1.32,z+.33),(.10,.68,.08),wood)
    cylinder('Lantern body',(x,-1.62,z),.18,.43,lantern)
    for zz in [z-.23,z+.23]:cylinder('Lantern cap',(x,-1.62,zz),.205,.07,trim)
def shop():
    frame(4.15,plaster)
    box('Storefront header',(0,-1.12,2.0),(3.8,.22,.25),wood)
    box('Recessed shop opening',(0,-1.04,1.12),(2.95,.12,1.52),trim)
    box('Counter',(0,-1.45,.80),(2.75,.72,.50),wood)
    for x in [-.90,0,.9]:box('Counter inset',(x,-1.83,.80),(.76,.035,.31),cool)
    for x in [-1.32,1.32]:box('Shop jamb',(x,-1.20,1.27),(.15,.24,1.50),wood)
    curved_roof(2.15,4.55,1.42,-1.20,.20)
    for x in [-1.22,0,1.22]:window(x,3.15,.86,1.05,x==0)
    curved_roof(4.40,4.75,2.85,0,.70)
    lamp(-1.75,1.65);lamp(1.75,1.65)
    for x in [-1.2,-.4,.4,1.2]:box('Hanging shop cloth',(x,-1.91,1.91),(.70,.035,.34),cloth,.004)
def residence():
    frame(4.75,cool)
    box('Entry door',(0,-1.09,1.16),(1.17,.12,1.79),trim)
    for x in [-.28,.28]:box('Door inset',(x,-1.17,1.18),(.47,.04,1.53),wood)
    for x in [-1.35,1.35]:window(x,1.42,.82,1.04)
    box('Upper balcony floor',(0,-1.45,2.65),(3.86,1.10,.19),wood)
    for x in [-1.8,-1.2,-.6,0,.6,1.2,1.8]:box('Balcony baluster',(x,-1.96,3.02),(.07,.08,.61),trim)
    for z in [2.73,3.36]:box('Balcony rail',(0,-1.96,z),(3.78,.10,.10),wood)
    for x in [-1.1,1.1]:window(x,3.70,1.45,1.22,x<0)
    curved_roof(5.00,4.8,3.0,0,.85)
    lamp(1.65,1.99)
def workshop():
    frame(3.25,plaster)
    for x in [-1.00,1.0]:
        box('Wide shutter',(x,-1.09,1.28),(1.83,.13,1.90),wood)
        for i in range(7):box('Shutter plank',(x-.78+i*.26,-1.17,1.28),(.025,.05,1.78),trim,.003)
        for z in [.57,1.99]:box('Shutter brace',(x,-1.22,z),(1.75,.10,.11),trim)
    window(0,2.67,2.5,.48)
    curved_roof(3.50,4.8,3.2,0,.75)
    box('Vent tower',(1.14,.35,4.25),(.72,.80,1.15),stone)
    box('Vent cap',(1.14,.35,4.84),(.95,1.03,.14),roof)
    for x in [-1.7,-1.0]:cylinder('Storage barrel',(x,-1.50,.40),.25,.80,wood)
    lamp(1.74,2.32)
report={"module_width":4.4,"variants":[]}
for i,(name,fn) in enumerate([('shop',shop),('residence',residence),('workshop',workshop)]):
    parts.clear();fn()
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    path=out/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',use_selection=True)
    with path.open('rb') as f:
        magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));g=json.loads(f.read(size))
    assert magic==b'glTF' and version==2 and len(g['meshes'])>0
    report['variants'].append({"name":name,"objects":len(parts),"glb_bytes":path.stat().st_size,"meshes":len(g['meshes'])})
    for o in parts:o.location.x+=(i-1)*5.1
parts.clear()
box('Display ground',(0,0,-.16),(17,8,.30),stone,.03)
bpy.ops.object.camera_add(location=(2.6,-19,8.8));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,2.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=17.2;scene.camera=cam
for name,loc,color,power,size in [('Key',(-6,-8,9),(1,.79,.56),2600,7),('Fill',(8,-4,7),(.48,.67,1),1800,8),('Rim',(0,5,8),(1,.8,.6),2200,6)]:
    d=bpy.data.lights.new(name,'AREA');d.color=color;d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.20,.28,.40,1)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=48;scene.cycles.use_denoising=False
for layer in scene.view_layers:layer.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.render.filepath=str((out/'facade_comparison.png').resolve())
bpy.ops.wm.save_as_mainfile(filepath=str((out/'facade_kit.blend').resolve()))
bpy.ops.render.render(write_still=True)
assert (out/'facade_comparison.png').stat().st_size>0
(out/'validation.json').write_text(json.dumps(report,indent=2))
print('FACADE_KIT_PASS',json.dumps(report))
