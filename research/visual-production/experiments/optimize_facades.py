import bpy, json, struct, math
from collections import defaultdict
from pathlib import Path
from mathutils import Vector
out=Path("visual_lab/output/facade_kit")
def glb(path):
    with path.open('rb') as f:
        magic,version,total=struct.unpack('<4sII',f.read(12))
        size,kind=struct.unpack('<I4s',f.read(8))
        assert magic==b'glTF' and version==2 and kind==b'JSON'
        data=json.loads(f.read(size))
    prim=[p for m in data['meshes'] for p in m['primitives']]
    assert all(p.get('mode',4)==4 for p in prim)
    tris=sum(data['accessors'][p['indices']]['count']//3 if 'indices' in p else data['accessors'][p['attributes']['POSITION']]['count']//3 for p in prim)
    # Primitive count estimates render submissions for a single visible static copy.
    return dict(meshes=len(data['meshes']),primitives=len(prim),triangles=tris,bytes=path.stat().st_size)
def bounds(objects):
    pts=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    assert pts and all(math.isfinite(c) for p in pts for c in p)
    return [min(p[i] for p in pts) for i in range(3)]+[max(p[i] for p in pts) for i in range(3)]
report=[]
for name in ['shop','residence','workshop']:
    src=out/(name+'.glb')
    before=glb(src)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(src.resolve()))
    bpy.context.view_layer.update()
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    original_bounds=bounds(meshes)
    groups=defaultdict(list)
    for o in meshes:
        # Imported glTF already contains the evaluated (bevel/solidify) geometry.
        # Do not batch multi-material, transparent, animated or skinned objects.
        assert not o.modifiers and not o.animation_data and len(o.data.materials)==1
        m=o.data.materials[0]
        assert m and m.blend_method=='OPAQUE'
        transform=o.matrix_world.copy()
        o.parent=None
        o.matrix_world=transform
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        groups[m.name].append(o)
    batches=[]
    for material,objects in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objects:o.select_set(True)
        bpy.context.view_layer.objects.active=objects[0]
        if len(objects)>1:bpy.ops.object.join()
        o=bpy.context.object;o.name=name+'_'+material
        batches.append(o)
    bpy.context.view_layer.update()
    new_bounds=bounds(batches)
    assert max(abs(a-b) for a,b in zip(original_bounds,new_bounds))<.0001
    bpy.ops.object.select_all(action='DESELECT')
    for o in batches:o.select_set(True)
    bpy.context.view_layer.objects.active=batches[0]
    target=out/(name+'_batched.glb')
    bpy.ops.export_scene.gltf(filepath=str(target.resolve()),export_format='GLB',use_selection=True,export_animations=False)
    after=glb(target)
    assert before['triangles']==after['triangles'],(name,before,after)
    assert after['primitives']<before['primitives']
    report.append(dict(name=name,before=before,after=after,bounds=original_bounds,materials=len(groups),primitive_reduction_percent=round(100*(1-after['primitives']/before['primitives']),2)))
(out/'batch_validation.json').write_text(json.dumps(report,indent=2))
print('FACADE_BATCH_PASS',json.dumps(report))
