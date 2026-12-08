import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector
src=Path('/tmp/planted-source/rin_planted.blend')
out=Path('/tmp/hair-output');out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
scene=bpy.context.scene;rig=bpy.data.objects['Rin_Rig'];cam=scene.camera
scene.frame_set(1);scene.cycles.samples=32;scene.cycles.use_denoising=False
for layer in scene.view_layers:layer.cycles.use_denoising=False
scene.render.resolution_x=768;scene.render.resolution_y=768;scene.render.resolution_percentage=100
cam.data.type='ORTHO';cam.data.ortho_scale=.56
# Exact same angles, lighting and model pose for baseline and revised close-ups.
views={'front':(0,-3,1.75),'three_quarter':(1.6,-3,1.85),'side':(3,0,1.75),'back':(0,3,1.75)}
def render_set(prefix):
    for name,loc in views.items():
        cam.location=loc;cam.rotation_euler=(Vector((0,0,1.71))-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(prefix+'_'+name+'.png'));bpy.ops.render.render(write_still=True)
render_set('before')
old=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(('Swept crown','Curved fringe'))]
assert len(old)==16,len(old)
old_verts=sum(len(o.data.vertices) for o in old)
for o in old:bpy.data.objects.remove(o,do_unlink=True)
hair=bpy.data.materials['Ink black hair']
ridge=hair.copy();ridge.name='Hair ridge ink'
ridge.diffuse_color=(.032,.043,.067,1)
ridge.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=ridge.diffuse_color
# Existing head was scaled uniformly .22 and translated upward 1.51m.
def headspace(v):return tuple(Vector(v)*.22+Vector((0,0,1.51)))
# Swept tapered polygonal locks with deliberate ridge normals and pointed tips.
# Cross-section: flat underside, beveled shoulders and raised central ridge.
created=[]
def lock(name,control,width,depth,normal):
    a,b,c,d=map(Vector,control);n=6;steps=13;v=[];faces=[]
    cross=[(-1,0),(-.64,.50),(0,1),(.64,.50),(1,0),(0,-.28)]
    for j in range(steps+1):
        t=j/steps;u=1-t
        p=u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d
        tangent=(3*u*u*(b-a)+6*u*t*t*(c-b)+3*t*t*(d-c)) if False else (3*u*u*(b-a)+6*u*t*(c-b)+3*t*t*(d-c))
        tangent.normalize()
        outward=Vector(normal);outward=(outward-tangent*outward.dot(tangent))
        if outward.length<.01:outward=Vector((1,0,0))-tangent*tangent.x
        outward.normalize();side=tangent.cross(outward).normalized()
        # broad root and sculpted mid-lock, shrinking to one true apex
        w=width*(.72+.43*math.sin(math.pi*t))*(1-t)**.78
        h=depth*(.75+.35*math.sin(math.pi*t))*(1-t)**.9
        if j==steps:v.append(headspace(p));break
        for x,y in cross:v.append(headspace(p+side*x*w+outward*y*h))
    for j in range(steps-1):
        for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    apex=len(v)-1
    for i in range(n):faces.append(((steps-1)*n+i,(steps-1)*n+(i+1)%n,apex))
    faces.append(tuple(reversed(range(n))))
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],faces);m.update()
    o=bpy.data.objects.new(name,m);scene.collection.objects.link(o);m.materials.append(hair);m.materials.append(ridge)
    for p in m.polygons:
        p.use_smooth=True
        # restrained broad ridge accent, not a high-contrast painted stripe
        if p.index<(steps-1)*n and p.index%n==1:p.material_index=1
    # Separate longitudinal ridge normals while maintaining shared closed geometry.
    if hasattr(m,'use_auto_smooth'):m.use_auto_smooth=True
    for e in m.edges:
        i,j=e.vertices
        if i<apex and j<apex and i%n==j%n and i%n in (0,2,4,5):e.use_edge_sharp=True
    group=o.vertex_groups.new(name='Head');group.add(list(range(len(v))),1,'REPLACE')
    mod=o.modifiers.new('Head attachment','ARMATURE');mod.object=rig;o.parent=rig
    created.append(o)
# Hand-directed asymmetrical crown: varied length and angle, no evenly spaced radial fan.
crown=[
([(-.18,.09,.98),(-.38,.06,1.14),(-.53,.13,1.32),(-.69,.25,1.43)],.17,.105,(-.7,-.6,.4)),
([(-.10,.10,1.02),(-.21,.12,1.25),(-.31,.28,1.47),(-.43,.42,1.56)],.17,.11,(-.4,-.5,.7)),
([(.00,.08,1.02),(.03,.16,1.29),(-.02,.35,1.48),(.03,.53,1.63)],.18,.12,(0,-.6,.8)),
([(.15,.08,1.02),(.23,.14,1.22),(.39,.33,1.43),(.47,.51,1.53)],.17,.105,(.5,-.5,.7)),
([(.28,.09,.99),(.44,.16,1.12),(.56,.29,1.24),(.69,.39,1.29)],.15,.105,(.8,-.3,.5)),
([(-.25,.20,.97),(-.43,.29,1.06),(-.55,.43,1.13),(-.59,.62,1.09)],.16,.105,(-.9,.2,.4)),
([(-.12,.27,1.00),(-.24,.42,1.17),(-.34,.56,1.25),(-.34,.77,1.26)],.18,.12,(-.5,.8,.4)),
([(.09,.26,1.02),(.11,.44,1.20),(.15,.60,1.30),(.14,.79,1.35)],.18,.12,(.2,.8,.5)),
([(.26,.24,.99),(.43,.37,1.11),(.52,.50,1.17),(.64,.66,1.15)],.17,.105,(.8,.5,.4)),
([(-.14,.34,.85),(-.25,.45,.87),(-.30,.59,.79),(-.33,.66,.67)],.15,.085,(-.5,.8,.1)),
([(.16,.34,.85),(.29,.45,.88),(.34,.56,.78),(.38,.64,.69)],.15,.085,(.5,.8,.1))]
for i,(p,w,h,n) in enumerate(crown):lock('Angular crown %02d'%i,p,w,h,n)
fringe=[
([(-.32,-.10,1.04),(-.43,-.28,1.00),(-.48,-.39,.91),(-.50,-.36,.73)],.115,.07),
([(-.23,-.15,1.10),(-.32,-.33,1.08),(-.37,-.43,.93),(-.27,-.43,.76)],.13,.07),
([(-.08,-.20,1.10),(-.18,-.34,1.04),(-.20,-.45,.92),(-.10,-.46,.73)],.13,.085),
([(.08,-.19,1.11),(.01,-.33,1.05),(.03,-.43,.92),(.10,-.44,.77)],.125,.075),
([(.22,-.15,1.08),(.18,-.32,1.04),(.24,-.41,.95),(.32,-.39,.80)],.125,.075),
([(.34,-.07,1.02),(.40,-.26,1.00),(.46,-.36,.91),(.48,-.34,.70)],.10,.07)]
for i,(p,w,h) in enumerate(fringe):lock('Angular fringe %02d'%i,p,w,h,(0,-1,.2))
assert len(created)==17
# Check topology, finite vertices and exact one-bone weighting.
for o in created:
    assert all(math.isfinite(x) for v in o.data.vertices for x in v.co)
    assert all(len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-6 for v in o.data.vertices)
    assert all(p.area>1e-10 for p in o.data.polygons)
    assert not o.data.validate(verbose=False)
scene.frame_set(1);render_set('after')
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','ARMATURE'):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(out/'rin_hair_study.blend'))
path=out/'Rin_Hair_Study.glb'
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_nla_strips=False,export_force_sampling=True)
with path.open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));g=json.loads(f.read(size))
assert magic==b'glTF' and version==2 and g.get('skins') and len(g.get('animations',[]))==1
assert sum(1 for n in g['nodes'] if n.get('name','').startswith(('Angular crown','Angular fringe')) and 'skin' in n)==17
report={'old_locks':len(old),'old_vertices':old_verts,'new_locks':len(created),'new_vertices':sum(len(o.data.vertices) for o in created),'animation':g['animations'][0]['name'],'views':list(views),'scope':'Hair only; original scalp, face, mask, rig, clothing and animation retained. Experimental silhouette, not approved canon redesign.'}
(out/'validation.json').write_text(json.dumps(report,indent=2))
print('HAIR_SILHOUETTE_PASS',json.dumps(report))
