import bpy, json, struct
from pathlib import Path
src=Path("visual_lab/output/rin_v08/rin_head_v08.blend")
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
out=Path("visual_lab/output/facial");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=120;scene.render.fps=24
count=0
for obj in scene.objects:
    if obj.type!='MESH':continue
    name=obj.name
    eye=any(name.startswith(x) for x in ("Angular lash silhouette","Eye aperture","Iris","Pupil","Catchlight"))
    brow=name.startswith("Angular brow")
    if not (eye or brow):continue
    obj.shape_key_add(name="Basis")
    key=obj.shape_key_add(name="Blink" if eye else "Focus")
    for p in key.data:
        if eye:p.co.z=.56+(p.co.z-.56)*.035
        else:p.co.z-=.025*(1-min(1,abs(p.co.x)/.35))
    for frame,value in ([(1,0),(24,0),(27,1),(30,0),(83,0),(86,1),(89,0),(120,0)] if eye else [(1,0),(40,0),(48,1),(72,1),(80,0),(120,0)]):
        key.value=value;key.keyframe_insert(data_path="value",frame=frame)
    if name.startswith(("Iris","Pupil","Catchlight")):
        gaze=obj.shape_key_add(name="Gaze")
        for p in gaze.data:p.co.x+=.012
        for frame,value in [(1,0),(34,0),(39,1),(68,1),(75,0),(120,0)]:
            gaze.value=value;gaze.keyframe_insert(data_path="value",frame=frame)
    count+=1
assert count>=12,count
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str((out/"rin_facial.blend").resolve()))
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type=='MESH':obj.select_set(True)
path=out/"rin_facial.glb"
bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_morph=True)
with path.open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));data=json.loads(f.read(size))
assert magic==b'glTF' and version==2
assert any(p.get('targets') for m in data['meshes'] for p in m['primitives'])
assert any(c['target']['path']=='weights' for a in data.get('animations',[]) for c in a['channels'])
print("FACIAL_MOTION_PASS",count,len(data['animations']))
