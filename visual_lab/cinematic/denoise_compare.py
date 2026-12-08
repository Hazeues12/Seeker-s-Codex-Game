import bpy, json, time
from pathlib import Path
out=Path("visual_lab/output/rain_alley");scene=bpy.context.scene
# Use the same saved scene, camera, geometry, lights and seed for both passes.
assert scene.camera
assert getattr(bpy.app.build_options,"cycles",False)
scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.render.resolution_percentage=100
scene.cycles.samples=64
scene.cycles.use_adaptive_sampling=False
scene.cycles.seed=19
scene.render.image_settings.file_format='PNG'
report={"blender":bpy.app.version_string,"samples":64,"seed":19,"passes":[]}
for mode in [False,True]:
    scene.cycles.use_denoising=mode
    if mode:scene.cycles.denoiser='OPENIMAGEDENOISE'
    for layer in scene.view_layers:layer.cycles.use_denoising=mode
    name="07_oidn.png" if mode else "06_raw_64.png"
    scene.render.filepath=str((out/name).resolve())
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    assert (out/name).stat().st_size>0
    report["passes"].append({"file":name,"denoised":mode,"seconds":round(time.monotonic()-start,2)})
(out/'denoise_validation.json').write_text(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rain_alley_oidn.blend').resolve()))
print("DENOISE_COMPARISON_PASS",json.dumps(report))
