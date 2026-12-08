import bpy, math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path("visual_lab/output/rin_v08/rin_head_v08.blend").resolve()))
out=Path("visual_lab/output/body");out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
for o in list(scene.objects):
    if o.type=='MESH':
        o.location*=.22;o.scale*=.22;o.location.z+=1.51
cloth=bpy.data.materials["Black woven mask"]
skin=bpy.data.materials["Skin"]
def tube(name,rows,mat):
    n=24;v=[]
    for j,(center,rx,ry) in enumerate(rows):
        p=Vector(center)
        tangent=Vector(rows[min(j+1,len(rows)-1)][0])-Vector(rows[max(0,j-1)][0])
        tangent.normalize();side=tangent.cross(Vector((0,1,0))).normalized();depth=side.cross(tangent).normalized()
        for i in range(n):
            a=i*math.tau/n;v.append(tuple(p+side*rx*math.cos(a)+depth*ry*math.sin(a)))
    f=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(rows)-1) for i in range(n)]
    f.extend([tuple(range(n)),tuple(reversed(range((len(rows)-1)*n,len(rows)*n)))])
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    o=bpy.data.objects.new(name,m);scene.collection.objects.link(o);m.materials.append(mat)
    for p in m.polygons:p.use_smooth=True
    return o
tube("Torso",[((0,0,z),x,y) for z,x,y in [(.83,.15,.09),(.94,.17,.10),(1.06,.13,.085),(1.19,.16,.10),(1.32,.21,.11),(1.40,.19,.09),(1.45,.08,.065)]],cloth)
tube("Neck",[((0,0,1.40),.063,.06),((0,0,1.51),.055,.055),((0,0,1.56),.065,.06)],skin)
for s in [-1,1]:
    tube("Arm"+str(s),[((s*x,0,z),a,d) for x,z,a,d in [(.17,1.36,.075,.075),(.25,1.31,.067,.065),(.34,1.24,.054,.052),(.39,1.20,.046,.047),(.42,1.18,.045,.045),(.45,1.16,.049,.047),(.55,1.09,.037,.037),(.59,1.06,.028,.029)]],cloth)
    tube("Hand"+str(s),[((s*x,0,z),a,d) for x,z,a,d in [(.59,1.06,.029,.025),(.63,1.03,.039,.023),(.68,1.00,.026,.017),(.70,.99,.012,.012)]],skin)
    tube("Leg"+str(s),[((s*x,y,z),a,d) for x,y,z,a,d in [(.095,0,.91,.085,.09),(.10,0,.80,.085,.085),(.11,0,.61,.067,.066),(.115,-.015,.50,.055,.056),(.116,-.015,.47,.054,.054),(.117,0,.44,.055,.055),(.12,.01,.31,.064,.062),(.12,0,.15,.038,.04),(.12,0,.08,.042,.045)]],cloth)
    tube("Boot"+str(s),[((s*.12,y,z),a,d) for y,z,a,d in [(0,.15,.047,.045),(0,.075,.05,.052),(-.055,.045,.055,.035),(-.12,.04,.045,.025)]],cloth)
cam=scene.camera;cam.data.ortho_scale=2.05
scene.render.resolution_x=768;scene.render.resolution_y=1024
scene.cycles.samples=32
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH':o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rin_body_study.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str((out/'rin_body_study.glb').resolve()),export_format='GLB',use_selection=True)
for name,loc in [('front',(0,-5,.88)),('three_quarter',(3,-5,1.3)),('side',(5,0,.88))]:
    cam.location=loc;cam.rotation_euler=(Vector((0,0,.88))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
print("BODY_STUDY_PASS")
