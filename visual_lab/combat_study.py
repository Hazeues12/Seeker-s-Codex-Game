import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector, Quaternion
bpy.ops.wm.open_mainfile(filepath=str(Path("visual_lab/output/rig/rin_rig.blend").resolve()))
out=Path("visual_lab/output/combat");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;rig=bpy.data.objects["Rin_Rig"]
rig.animation_data_clear()
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
scene.render.fps=24;scene.frame_start=1;scene.frame_end=41
def material(name,c):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);return m
steel=material("Study blade",(.48,.56,.65));edge=material("Blade edge",(.76,.84,.92));grip=material("Grip",(.045,.045,.065))
hand=rig.data.bones["Hand.R"]
origin=hand.head_local.lerp(hand.tail_local,.48)
# The weapon's entire mesh is weighted to the right hand, so it follows every pose.
def weapon(name,rows,mat):
    v=[]
    for d,w,t in rows:
        for x,z in [(-w,0),(0,t),(w,0),(0,-t)]:
            v.append(tuple(origin+Vector((x,d,z))))
    f=[(j*4+i,j*4+(i+1)%4,(j+1)*4+(i+1)%4,(j+1)*4+i) for j in range(len(rows)-1) for i in range(4)]
    f.extend([(3,2,1,0),tuple(range((len(rows)-1)*4,len(rows)*4))])
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    o=bpy.data.objects.new(name,m);scene.collection.objects.link(o);m.materials.append(mat)
    vg=o.vertex_groups.new(name="Hand.R");vg.add(list(range(len(v))),1,'REPLACE')
    mod=o.modifiers.new("Hand attachment",'ARMATURE');mod.object=rig
    o.parent=rig
    return o
blade=weapon("Drawn blade",[(.09,.022,.006),(.40,.019,.005),(.72,.013,.003),(.80,.001,.001)],steel)
weapon("Drawn grip",[(-.10,.014,.012),(.085,.014,.012)],grip)
weapon("Drawn guard",[(.075,.052,.008),(.095,.052,.008)],edge)
# Remove one matching sheathed grip/guard; scabbards remain on back.
for prefix in ("Sword grip","Sword guard"):
    candidates=[o for o in scene.objects if o.name.startswith(prefix)]
    if candidates:bpy.data.objects.remove(sorted(candidates,key=lambda o:o.name)[0],do_unlink=True)
def rot(name,x=0,y=0,z=0):
    p=rig.pose.bones[name];q=p.bone.matrix_local.to_quaternion()
    world=Quaternion((0,0,1),math.radians(z))@Quaternion((0,1,0),math.radians(y))@Quaternion((1,0,0),math.radians(x))
    p.rotation_mode='QUATERNION';p.rotation_quaternion=q.inverted()@world@q
def pose(row):
    frame,twist,lean,armx,army,armz,elbow,wrist,knee,drop,tie=row
    for p in rig.pose.bones:
        p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
    hip=rig.pose.bones["Hips"];hip.location=hip.bone.matrix_local.to_3x3().inverted()@Vector((0,0,drop))
    rot("Hips",x=lean*.35,z=twist*.35);rot("Chest",x=lean,z=twist*.65)
    rot("Head",x=-lean*.5,z=-twist*.30)
    rot("UpperArm.R",armx,army,armz);rot("LowerArm.R",elbow);rot("Hand.R",z=wrist)
    rot("UpperArm.L",15,40,-twist*.35);rot("LowerArm.L",-35)
    for side,s in (("L",1),("R",-1)):
        rot("UpperLeg."+side,x=-knee*.35+s*8,y=s*7)
        rot("LowerLeg."+side,x=knee);rot("Foot."+side,x=-knee*.65-s*8)
        rot("Tie."+side,x=tie,z=s*tie*.35)
    for p in rig.pose.bones:
        p.keyframe_insert(data_path="rotation_quaternion",frame=frame,group=p.name)
        p.keyframe_insert(data_path="location",frame=frame,group=p.name)
# Guard, anticipation, compressed load, release, follow-through, settle.
poses=[
(1,0,-3,15,-40,0,-35,10,12,-.025,0),
(7,-24,-7,-35,-18,-25,-55,-25,22,-.05,-8),
(10,-39,-11,-55,-5,-45,-70,-35,30,-.075,-12),
(12,16,8,30,-12,30,-15,12,18,-.045,0),
(14,43,12,62,-28,58,-5,35,13,-.03,32),
(17,48,15,68,-38,70,-14,42,18,-.045,42),
(23,20,7,35,-48,30,-32,20,20,-.04,-18),
(32,3,-2,17,-42,4,-36,10,14,-.03,9),
(41,0,-3,15,-40,0,-35,10,12,-.025,0)]
for row in poses:pose(row)
action=rig.animation_data.action;action.name="Sword_Slash_Study"
for c in action.fcurves:
    for k in c.keyframe_points:k.interpolation='LINEAR'
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','ARMATURE'):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_combat.blend').resolve()))
path=out/'Sword_Slash.glb'
bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_nla_strips=False,export_force_sampling=False)
with path.open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));data=json.loads(f.read(size))
assert magic==b'glTF' and version==2 and data.get('skins')
assert len(data.get('animations',[]))==1
assert any(c['target']['path']=='rotation' for c in data['animations'][0]['channels'])
assert any(n.get('name')=='Drawn blade' and 'skin' in n for n in data['nodes'])
# Sample the deformed weapon's actual endpoints, in world coordinates.
samples=[]
for frame in range(10,18):
    scene.frame_set(frame);bpy.context.view_layer.update()
    e=blade.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
    pts=[e.matrix_world@v.co for v in m.vertices]
    samples.append({"frame":frame,"base":list(sum(pts[:4],Vector())/4),"tip":list(sum(pts[-4:],Vector())/4)})
    e.to_mesh_clear()
assert all(math.isfinite(x) for s in samples for k in ('base','tip') for x in s[k])
assert (Vector(samples[0]['tip'])-Vector(samples[-1]['tip'])).length>.05
report={"fps":24,"frames":41,"impact_frame":14,"suggested_hit_stop_frames":2,"trail_samples":samples,"animation":data['animations'][0]['name']}
(out/'combat_timing.json').write_text(json.dumps(report,indent=2))
# Render-only ribbon: actual sampled blade path, excluded from GLB.
trail=bpy.data.meshes.new("Blade arc");v=[p for s in samples[:5] for p in (s['base'],s['tip'])]
trail.from_pydata(v,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)]);trail.update()
o=bpy.data.objects.new("Preview arc",trail);scene.collection.objects.link(o)
m=material("Arc cyan",(.12,.55,.85));p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.12,.55,.85,1);p.inputs['Emission Strength'].default_value=1.5
trail.materials.append(m)
cam=scene.camera;cam.data.ortho_scale=2.7;cam.location=(3,-5,1.5);cam.rotation_euler=(Vector((0,0,.92))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=720;scene.render.resolution_y=640;scene.cycles.samples=16
for frame in (1,10,14,23,41):
    scene.frame_set(frame);o.hide_render=frame!=14
    scene.render.filepath=str((out/('pose_%02d.png'%frame)).resolve());bpy.ops.render.render(write_still=True)
print("COMBAT_STUDY_PASS",len(samples),report['animation'])
