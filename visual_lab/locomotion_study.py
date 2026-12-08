import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector, Quaternion
bpy.ops.wm.open_mainfile(filepath=str(Path("visual_lab/output/rig/rin_rig.blend").resolve()))
out=Path("visual_lab/output/locomotion");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;rig=bpy.data.objects["Rin_Rig"];scene.render.fps=24
rig.animation_data_clear()
# Each half-cycle has explicit contact, compression, passing and lift poses.
# Angles are authored in the rest armature's axes, then mapped to bone-local space.
# All motion is in place; foot locking is a future IK experiment.
WALK=[(0,25,0,-22,26,-18,18,0),(3,15,15,-28,48,-12,24,-.025),(6,-5,8,12,62,5,-12,0),(9,-20,0,30,32,15,-20,.025)]
RUN=[(0,48,15,-35,70,-38,38,0),(2,25,35,-45,100,-20,45,-.045),(4,-15,12,38,98,20,-38,.025),(6,-45,10,60,45,42,-42,.065)]
def rotation(p,x=0,y=0,z=0):
    q=p.bone.matrix_local.to_quaternion()
    world=Quaternion((0,0,1),math.radians(z))@Quaternion((0,1,0),math.radians(y))@Quaternion((1,0,0),math.radians(x))
    p.rotation_mode='QUATERNION';p.rotation_quaternion=q.inverted()@world@q
def clear_pose():
    for p in rig.pose.bones:
        p.location=(0,0,0);p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.scale=(1,1,1)
def apply_pose(row,mirror=False,run=False):
    _,a,k,b,l,arm_a,arm_b,bob=row
    clear_pose()
    hip=rig.pose.bones["Hips"];hip.location=hip.bone.matrix_local.to_3x3().inverted()@Vector((0,0,bob))
    rotation(hip,z=(-1 if mirror else 1)*(7 if run else 4))
    rotation(rig.pose.bones["Chest"],x=(-12 if run else -3),z=(1 if mirror else -1)*(9 if run else 5))
    rotation(rig.pose.bones["Head"],x=(8 if run else 2))
    for i,side in enumerate(("L","R")):
        s=1 if side=="L" else -1
        lead=(i==0)!=mirror
        thigh,knee,swing=(a,k,arm_a) if lead else (b,l,arm_b)
        rotation(rig.pose.bones["UpperLeg."+side],x=thigh)
        rotation(rig.pose.bones["LowerLeg."+side],x=-knee)
        rotation(rig.pose.bones["Foot."+side],x=-thigh+knee)
        rotation(rig.pose.bones["UpperArm."+side],x=swing,y=s*38)
        rotation(rig.pose.bones["LowerArm."+side],x=-(75 if run else 18))
        rotation(rig.pose.bones["Tie."+side],x=-swing*.3,z=s*4)
def key(frame):
    for p in rig.pose.bones:
        p.keyframe_insert(data_path="rotation_quaternion",frame=frame,group=p.name)
        p.keyframe_insert(data_path="location",frame=frame,group=p.name)
def action(name,rows=None,half=12,run=False,stepped=False):
    rig.animation_data_create();rig.animation_data.action=None
    a=bpy.data.actions.new(name);rig.animation_data.action=a
    if rows:
        for mirror in (False,True):
            for row in rows:
                apply_pose(row,mirror,run);key(1+row[0]+(half if mirror else 0))
        apply_pose(rows[0],False,run);key(1+2*half)
        end=1+2*half
    else:
        end=49
        for f in (1,13,25,37,49):
            clear_pose();phase=(f-1)/48*math.tau
            rotation(rig.pose.bones["Chest"],x=2*math.sin(phase))
            for side,s in (("L",1),("R",-1)):
                rotation(rig.pose.bones["UpperArm."+side],y=s*(38+math.sin(phase)))
                rotation(rig.pose.bones["LowerArm."+side],x=-10)
                rotation(rig.pose.bones["Tie."+side],x=4*math.sin(phase+s*.5))
            key(f)
    for curve in a.fcurves:
        for kf in curve.keyframe_points:kf.interpolation='CONSTANT' if stepped else 'LINEAR'
    a.use_fake_user=True
    scene.frame_start=1;scene.frame_end=end
    scene.frame_set(1)
    return a,end
def inspect(path):
    with path.open('rb') as f:
        magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));g=json.loads(f.read(size))
    assert magic==b'glTF' and version==2 and g.get('skins')
    assert any(c['target']['path']=='rotation' for a in g.get('animations',[]) for c in a['channels'])
    return [{"name":a.get("name"),"channels":len(a['channels']),"interpolation":sorted({s.get('interpolation','LINEAR') for s in a['samplers']})} for a in g['animations']]
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','ARMATURE'):o.select_set(True)
bpy.context.view_layer.objects.active=rig
report={}
# Separate GLBs keep the exporter from accidentally merging unrelated clips.
for name,rows,half,run,stepped in [('Idle',None,24,False,False),('Walk',WALK,12,False,False),('Run',RUN,8,True,False),('Run_Held',RUN,8,True,True)]:
    a,end=action(name,rows,half,run,stepped)
    path=out/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_nla_strips=False,export_force_sampling=False)
    report[name]={"frames":end,"duration_seconds":(end-1)/24,"animations":inspect(path)}
    # Render representative key poses from walk and run for silhouette review.
    if name in ("Walk","Run"):
        cam=scene.camera;cam.location=(3,-5,1.3);cam.rotation_euler=(Vector((0,0,.88))-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x=480;scene.render.resolution_y=640;scene.cycles.samples=12
        for frame in [1,1+half//2]:
            scene.frame_set(frame);scene.render.filepath=str((out/(name+'_%02d.png'%frame)).resolve());bpy.ops.render.render(write_still=True)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_locomotion.blend').resolve()))
(out/'locomotion_validation.json').write_text(json.dumps(report,indent=2))
print("LOCOMOTION_STUDY_PASS",json.dumps(report))
