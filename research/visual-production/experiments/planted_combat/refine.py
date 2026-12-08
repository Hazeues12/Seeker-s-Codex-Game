import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
# Uses the exact original combat asset; separate output, no original action overwritten.
src=Path("/tmp/character-source/combat/rin_combat.blend")
out=Path("/tmp/planted-output");out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
scene=bpy.context.scene;rig=bpy.data.objects["Rin_Rig"];bones=rig.pose.bones
assert (rig.matrix_world-Matrix.Identity(4)).magnitude < 1e-5 if hasattr(rig.matrix_world,'magnitude') else all(abs(rig.matrix_world[i][j]-(1 if i==j else 0))<1e-5 for i in range(4) for j in range(4))
frames=range(1,42);sides=("L","R")
boots={s:bpy.data.objects["Boot"+("1" if s=="L" else "-1")] for s in sides}
blade=bpy.data.objects["Drawn blade"]
def update():bpy.context.view_layer.update()
def points(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
    v=[e.matrix_world@p.co for p in m.vertices];e.to_mesh_clear();return v
def foot_metrics():
    return {s:{"ankle":list(bones["Foot."+s].head),"sole":min(v.z for v in points(boots[s]))} for s in sides}
# Capture unmodified animation and measurements before clearing its action.
baseline=[];poses={}
for f in frames:
    scene.frame_set(f);update()
    poses[f]={p.name:p.matrix_basis.copy() for p in bones}
    baseline.append({"frame":f,**foot_metrics()})
rig.animation_data_clear()
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
# Foot meshes are exclusively weighted to their foot bone in the original rig.
rig.data.pose_position='REST';update()
rest_min={s:min(v.z for v in points(boots[s])) for s in sides}
rig.data.pose_position='POSE';update()
targets={
"L":Vector((.24,-.16,rig.data.bones["Foot.L"].head_local.z-rest_min["L"]+.004)),
"R":Vector((-.24,.19,rig.data.bones["Foot.R"].head_local.z-rest_min["R"]+.004))}
def place_bone(p,head,direction):
    rest=p.bone.matrix_local.to_quaternion()
    axis=rest@Vector((0,1,0))
    q=axis.rotation_difference(direction.normalized())@rest
    p.matrix=Matrix.Translation(head)@q.to_matrix().to_4x4()
    update()
def solve_leg(s):
    upper=bones["UpperLeg."+s];lower=bones["LowerLeg."+s];foot=bones["Foot."+s]
    h=upper.head.copy();a=targets[s];ray=a-h;d=ray.length
    l1=upper.bone.length;l2=lower.bone.length
    if not abs(l1-l2)+.0001<d<l1+l2-.0001:raise RuntimeError(f"Unreachable {s} {d} lengths {l1} {l2}")
    axis=ray.normalized()
    # Prefer the knee bending toward the character's front, not sideways.
    pole=Vector((0,-1,0));bend=(pole-axis*pole.dot(axis)).normalized()
    along=(l1*l1-l2*l2+d*d)/(2*d);height=math.sqrt(max(0,l1*l1-along*along))
    k=h+axis*along+bend*height
    place_bone(upper,h,k-h);place_bone(lower,k,a-k)
    yaw=math.radians(12 if s=="L" else -12)
    q=Quaternion((0,0,1),yaw)@foot.bone.matrix_local.to_quaternion()
    foot.matrix=Matrix.Translation(a)@q.to_matrix().to_4x4();update()
    assert (foot.head-a).length<.0002,(s,list(foot.head),list(a))
# Keep original torso and weapon action. Replace leg motion and add weight shift.
refined=[];trail=[]
for f in frames:
    scene.frame_set(f)
    for p in bones:p.matrix_basis=poses[f][p.name]
    update()
    # Shift through anticipation, release, follow-through, then back to guard.
    x=-.035-.035*math.exp(-((f-9)/4)**2)+.095*math.exp(-((f-16)/6)**2)
    y=-.012-.035*math.exp(-((f-15)/5)**2)
    hip=bones["Hips"]
    hip.location+=hip.bone.matrix_local.to_3x3().inverted()@Vector((x,y,-.065))
    update()
    for s in sides:solve_leg(s)
    refined.append({"frame":f,**foot_metrics()})
    if 10<=f<=17:
        v=points(blade)
        trail.append({"frame":f,"base":list(sum(v[:4],Vector())/4),"tip":list(sum(v[-4:],Vector())/4)})
    for p in bones:
        p.rotation_mode='QUATERNION'
        p.keyframe_insert(data_path="rotation_quaternion",frame=f,group=p.name)
        p.keyframe_insert(data_path="location",frame=f,group=p.name)
        p.keyframe_insert(data_path="scale",frame=f,group=p.name)
action=rig.animation_data.action;action.name="Sword_Slash_Planted"
for c in action.fcurves:
    for k in c.keyframe_points:k.interpolation='LINEAR'
# Measure actual baked action at all integer frames, not just pre-key poses.
baked=[]
for f in frames:
    scene.frame_set(f);update();baked.append({"frame":f,**foot_metrics()})
def summarize(rows):
    return {s:{"ankle_drift_m":max((Vector(q[s]["ankle"])-Vector(rows[0][s]["ankle"])).length for q in rows),
               "min_sole_m":min(q[s]["sole"] for q in rows),"max_sole_m":max(q[s]["sole"] for q in rows)} for s in sides}
before,after=summarize(baseline),summarize(baked)
assert all(after[s]["ankle_drift_m"]<.002 and abs(after[s]["min_sole_m"]-.004)<.005 and abs(after[s]["max_sole_m"]-.004)<.005 for s in sides),(before,after)
assert all(math.isfinite(v) for q in trail for k in ("base","tip") for v in q[k])
scene.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','ARMATURE'):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(out/"rin_planted.blend"))
path=out/"Sword_Slash_Planted.glb"
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_nla_strips=False,export_force_sampling=True)
with path.open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));gltf=json.loads(f.read(size))
assert magic==b'glTF' and version==2 and gltf.get('skins') and len(gltf.get('animations',[]))==1
report={"before":before,"after":after,"samples":len(baked),"fps":24,"frames":41,"impact_frame":14,"suggested_hit_stop_frames":2,"trail_samples":trail,"animation":gltf["animations"][0]["name"],"limitations":"Planted stance study, no stepping, no collision or physical center-of-mass balance model. Integer frame metrics in Blender only."}
(out/"combat_timing.json").write_text(json.dumps(report,indent=2))
# Same camera and lighting as original pose review. No effect geometry to obscure feet.
cam=scene.camera;cam.data.ortho_scale=2.7;cam.location=(3,-5,1.5);cam.rotation_euler=(Vector((0,0,.92))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=720;scene.render.resolution_y=640;scene.cycles.samples=24
scene.cycles.use_denoising=False
for layer in scene.view_layers:layer.cycles.use_denoising=False
for f in (1,10,14,23,41):
    scene.frame_set(f);scene.render.filepath=str(out/("pose_%02d.png"%f));bpy.ops.render.render(write_still=True)
print("PLANTED_COMBAT_PASS",json.dumps(report))
