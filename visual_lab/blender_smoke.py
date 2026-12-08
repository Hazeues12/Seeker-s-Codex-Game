import bpy
from pathlib import Path
from mathutils import Vector
out = Path("visual_lab/output")
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
obj = bpy.context.object
obj.name = "Shader benchmark sphere"
mat = bpy.data.materials.new("Ink blue")
mat.diffuse_color = (0.12, 0.22, 0.42, 1)
mat.use_nodes = True
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = mat.diffuse_color
obj.data.materials.append(mat)
for p in obj.data.polygons: p.use_smooth = True
bpy.ops.object.camera_add(location=(3,-5,2.5))
cam = bpy.context.object
cam.rotation_euler = (-cam.location).to_track_quat('-Z','Y').to_euler()
scene = bpy.context.scene
scene.camera = cam
bpy.ops.object.light_add(type='AREA', location=(2,-3,4))
bpy.context.object.data.energy = 600
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = False
for layer in scene.view_layers:
    layer.cycles.use_denoising = False
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.wm.save_as_mainfile(filepath=str((out/'benchmark.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str((out/'benchmark.glb').resolve()), export_format='GLB', use_selection=True)
scene.render.filepath = str((out/'benchmark.png').resolve())
bpy.ops.render.render(write_still=True)
for name in ('benchmark.blend','benchmark.glb','benchmark.png'):
    assert (out/name).stat().st_size > 0
print("BLENDER_SMOKE_PASS", bpy.app.version_string)
