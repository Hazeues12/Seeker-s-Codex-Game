import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path("visual_lab/output/clothing/rin_outfit.blend").resolve()))
out=Path("visual_lab/output/rig");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
# Preserve mesh world transforms, define deform bones in the same coordinate space.
arm=bpy.data.armatures.new("YoungBloodHumanoid")
rig=bpy.data.objects.new("Rin_Rig",arm);scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
rig.show_in_front=True
bpy.ops.object.mode_set(mode='EDIT')
spec={}
def bone(name,h,t,parent=None):
    e=arm.edit_bones.new(name);e.head=h;e.tail=t
    if parent:e.parent=arm.edit_bones[parent]
    spec[name]=(Vector(h),Vector(t))
bone("Hips",(0,0,.87),(0,0,1.0))
bone("Spine",(0,0,1),(0,0,1.19),"Hips")
bone("Chest",(0,0,1.19),(0,0,1.40),"Spine")
bone("Neck",(0,0,1.40),(0,0,1.51),"Chest")
bone("Head",(0,0,1.51),(0,0,1.76),"Neck")
for s,side in [(-1,"R"),(1,"L")]:
    bone("Shoulder."+side,(0,0,1.36),(s*.17,0,1.36),"Chest")
    bone("UpperArm."+side,(s*.17,0,1.36),(s*.42,0,1.18),"Shoulder."+side)
    bone("LowerArm."+side,(s*.42,0,1.18),(s*.59,0,1.06),"UpperArm."+side)
    bone("Hand."+side,(s*.59,0,1.06),(s*.70,0,.99),"LowerArm."+side)
    bone("UpperLeg."+side,(s*.095,0,.91),(s*.116,-.015,.47),"Hips")
    bone("LowerLeg."+side,(s*.116,-.015,.47),(s*.12,0,.08),"UpperLeg."+side)
    bone("Foot."+side,(s*.12,0,.08),(s*.12,-.12,.04),"LowerLeg."+side)
    bone("Tie."+side,(s*.05,.083,1.69),(s*.105,.233,1.51),"Head")
bpy.ops.object.mode_set(mode='OBJECT')
def dist(p,n):
    a,b=spec[n];d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));return (p-a-d*t).length
def assign(o,groups):
    groups=[n for n in groups if n in spec]
    vg={n:o.vertex_groups.new(name=n) for n in groups}
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        weights=sorted([(1/(dist(p,n)**2+.0008),n) for n in groups],reverse=True)[:2]
        total=sum(w for w,n in weights)
        for w,n in weights:vg[n].add([v.index],w/total,'REPLACE')
        assert abs(sum(g.weight for g in v.groups)-1)<1e-5
    mod=o.modifiers.new("Humanoid deform","ARMATURE");mod.object=rig;mod.use_deform_preserve_volume=True
    world=o.matrix_world.copy();o.parent=rig;o.matrix_world=world
for o in meshes:
    name=o.name;center=sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/max(1,len(o.data.vertices))
    side="L" if center.x>=0 else "R"
    if name.startswith("Headband tie"):groups=["Tie."+side]
    elif name.startswith(("Sword","Utility pouch","Sash buckle","Waist sash")):groups=["Chest"] if name.startswith("Sword") else ["Hips"]
    elif name.startswith("Forearm wrap"):groups=["LowerArm."+side]
    elif name.startswith("Arm"):groups=["UpperArm."+side,"LowerArm."+side]
    elif name.startswith("Hand"):groups=["Hand."+side]
    elif name.startswith("Leg"):groups=["UpperLeg."+side,"LowerLeg."+side]
    elif name.startswith("Boot"):groups=["Foot."+side]
    elif name.startswith("Neck"):groups=["Neck"]
    elif name.startswith(("Torso","Outer robe","Crossed lapel")):groups=["Hips","Spine","Chest"]
    elif name.startswith("Split robe"):groups=["Hips","UpperLeg.L","UpperLeg.R"]
    else:groups=["Head"]
    assign(o,groups)
scene.frame_start=1;scene.frame_end=49;scene.render.fps=24
# A small looping deformation stress test, not a finished walk cycle.
for f in range(1,50,4):
    phase=(f-1)/48*math.tau
    for p in rig.pose.bones:
        p.rotation_mode='XYZ';p.rotation_euler=(0,0,0)
        if p.name=="Chest":p.rotation_euler.z=.045*math.sin(phase)
        if p.name=="Head":p.rotation_euler.y=.07*math.sin(phase)
        if p.name.startswith("UpperArm"):p.rotation_euler.x=.30*math.sin(phase)*(1 if p.name.endswith(".L") else -1)
        if p.name.startswith("LowerArm"):p.rotation_euler.x=.16+.09*math.sin(phase)
        if p.name.startswith("UpperLeg"):p.rotation_euler.x=.12*math.sin(phase)*(1 if p.name.endswith(".L") else -1)
        if p.name.startswith("LowerLeg"):p.rotation_euler.x=.07*(1-math.cos(phase))
        if p.name.startswith("Tie"):p.rotation_euler.x=.15*math.sin(phase+.7)
        p.keyframe_insert(data_path="rotation_euler",frame=f,group=p.name)
if rig.animation_data and rig.animation_data.action:rig.animation_data.action.name="Deformation_Test"
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str((out/"rin_rig.blend").resolve()))
path=out/"rin_rig.glb"
bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_skins=True)
with path.open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));data=json.loads(f.read(size))
assert magic==b'glTF' and version==2
assert len(data.get('skins',[]))>0
assert any('JOINTS_0' in p['attributes'] and 'WEIGHTS_0' in p['attributes'] for m in data['meshes'] for p in m['primitives'])
assert any(c['target']['path']=='rotation' for a in data.get('animations',[]) for c in a['channels'])
report=dict(bones=len(arm.bones),weighted_meshes=len(meshes),skins=len(data['skins']),animations=len(data['animations']))
(out/"rig_validation.json").write_text(json.dumps(report,indent=2))
print("RIG_STUDY_PASS",report)
cam=scene.camera;cam.location=(3,-5,1.3);cam.rotation_euler=(Vector((0,0,.88))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.cycles.samples=16
for frame in [1,13,25,37]:
    scene.frame_set(frame);scene.render.filepath=str((out/("pose_%02d.png"%frame)).resolve());bpy.ops.render.render(write_still=True)
