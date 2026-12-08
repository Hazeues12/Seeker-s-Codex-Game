import bpy, math, random
from pathlib import Path
from mathutils import Vector
random.seed(19)
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path("visual_lab/output/rain_alley");out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_denoising=False
for layer in s.view_layers:layer.cycles.use_denoising=False
s.render.resolution_x=720;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
def mat(name,color,rough=.65,metal=0,emit=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emit:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
    return m
stone=mat('Stone plaster',(.16,.19,.23));wood=mat('Dark cedar',(.13,.052,.026));roof=mat('Slate roof',(.055,.075,.10));paper=mat('Amber lantern paper',(1,.44,.12),.6,emit=3)
blue=mat('Cool window',(.12,.40,.85),emit=1.4);path=mat('Wet stone',(.12,.14,.17),.32);iron=mat('Dark iron',(.055,.06,.065),.3,.65);mortar=mat('Wall brick',(.20,.11,.085));clay=mat('Unglazed clay',(.28,.12,.06))
def box(name,loc,dim,m,bevel=.015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('Edge bevel','BEVEL');b.width=bevel;b.segments=2
    return o
def light(name,typ,loc,color,power,target=None,size=1):
    d=bpy.data.lights.new(name,typ);d.color=color;d.energy=power
    if typ=='AREA':d.shape='DISK';d.size=size
    if typ=='POINT':d.shadow_soft_size=size
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc
    if target:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
box('Street',(0,3,-.10),(7,28,.2),path)
for side in [-1,1]:
    for j in range(4):
        y=-5+j*5.3;h=4.6+.5*(j%2);x=side*3.65
        box('Building wall',(x,y,h/2),(1.1,5.18,h),mortar)
        for k in [-1,1]:
            box('Timber upright',(side*3.04,y+k*2.5,h/2),(.18,.17,h),wood)
        for z in [.25,2.6,h-.18]:
            box('Timber beam',(side*3.02,y,z),(.20,5.12,.16),wood)
        for z in [1.55,3.65]:
            for k in [-1,1]:
                yy=y+k*1.18
                box('Window frame',(side*3.00,yy,z),(.13,1.30,1.12),wood)
                box('Luminous paper window',(side*2.92,yy,z),(.035,1.10,.90),paper if (j+k+side)%3 else blue,.005)
                for dy in [-.35,0,.35]:box('Lattice',(side*2.89,yy+dy,z),(.06,.035,.93),wood,.003)
                box('Cross lattice',(side*2.88,yy,z),(.065,1.10,.045),wood,.003)
        for k in range(5):
            o=box('Overhanging eave',(side*(3.00-k*.12),y,h-.05-k*.055),(.22,5.3,.09),roof,.008)
            o.rotation_euler.y=side*.36
        box('Foundation',(side*3.03,y,.16),(.35,5.15,.32),stone)
        if j%2==0:
            lx=side*2.52;ly=y+.35
            box('Lantern hanger',(side*2.78,ly,2.84),(.68,.08,.08),wood)
            box('Lantern',(lx,ly,2.52),(.31,.34,.44),paper,.045)
            for z in [2.29,2.75]:box('Lantern cap',(lx,ly,z),(.39,.4,.065),wood)
            for dy in [-.16,.16]:box('Lantern ribs',(lx,ly+dy,2.52),(.34,.025,.43),wood,.004)
        if j<3:
            for k in range(2):
                bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.24+.04*k,depth=.50+.12*k,location=(side*(2.68-k*.30),y+1.8,.25+.06*k))
                o=bpy.context.object;o.name='Storage vessel';o.data.materials.append(clay)
            box('Crate',(side*2.63,y-1.4,.30),(.58,.65,.60),wood)
            for z in [.10,.49]:box('Crate brace',(side*2.31,y-1.4,z),(.08,.70,.075),iron)
for j in range(15):
    box('Drain bar',(-.1+j*.085,1.4,.015),(.035,.63,.032),iron,.003)
box('Drain frame',(.49,1.04,.015),(1.3,.06,.035),iron)
box('Drain frame',(.49,1.76,.015),(1.3,.06,.035),iron)
# Break the repetition with dark shutters, varied eaves and storefront props.
darkpaper=mat('Unlit window paper',(.16,.12,.09),.9)
for o in list(s.objects):
    if o.name.startswith('Luminous paper window'):
        if random.random()<.58:o.data.materials[0]=darkpaper
    elif o.name.startswith('Building wall'):
        pass
for side,y in [(-1,-3.1),(1,1.9),(-1,5.7)]:
    box('Shop awning beam',(side*2.72,y,2.0),(.68,2.3,.14),wood)
    for j in range(8):
        o=box('Awning tile',(side*2.64,y-.98+j*.28,2.12),(.83,.29,.07),roof,.006);o.rotation_euler.y=side*.16
    box('Shop counter',(side*2.66,y,.50),(.57,1.75,1),wood)
    for j in range(3):
        box('Counter drawer',(side*2.35,y-.56+j*.56,.62),(.05,.49,.34),stone,.008)
# Worn puddle patches with irregular outlines and low roughness.
puddle=mat('Standing rainwater',(.075,.095,.12),.055)
for k in range(9):
    x=random.uniform(-1.9,1.9);y=random.uniform(-8.5,10);rx=random.uniform(.28,.83);ry=random.uniform(.35,1.25)
    verts=[(x,y,.003)]+[(x+rx*math.cos(i*math.tau/36)*(1+.15*math.sin(i*2.1)),y+ry*math.sin(i*math.tau/36)*(1+.12*math.cos(i*1.7)),.003) for i in range(36)]
    m=bpy.data.meshes.new('Irregular puddle');m.from_pydata(verts,[],[(0,i+1,(i+1)%36+1) for i in range(36)]);m.update();o=bpy.data.objects.new('Puddle patch',m);s.collection.objects.link(o);m.materials.append(puddle)
# Framing gate at far end.
for x in [-2.55,2.55]:box('Gate column',(x,15,2.6),(.5,.65,5.2),wood)
box('Gate cross beam',(0,15,4.7),(6.2,.8,.38),wood)
box('Gate roof',(0,15,5.12),(6.7,1.5,.25),roof)
box('Far building',(0,19,3),(7,1,6),stone)
for x in [-1.6,0,1.6]:box('Distant window',(x,18.45,3.5),(1.1,.04,1.5),paper)
bpy.ops.object.camera_add(location=(-.68,-10.4,1.18))
cam=bpy.context.object;cam.rotation_euler=(Vector((.45,11,1.85))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=35;s.camera=cam
s.world=bpy.data.worlds.new('Night sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.18,.27,.48,1);bg.inputs[1].default_value=.075
key=light('Blockout light','AREA',(0,-4,7),(.8,.88,1),1600,(0,5,0),7)
# First still: geometry only.
gray=mat('Clay review',(.42,.42,.42))
s.view_layers[0].material_override=gray
s.render.resolution_percentage=50;s.cycles.samples=12;s.render.filepath=str((out/'01_blockout.png').resolve());bpy.ops.render.render(write_still=True)
s.view_layers[0].material_override=None
s.render.filepath=str((out/'02_palette.png').resolve());bpy.ops.render.render(write_still=True)
# Procedural wall brick and paving using local coordinates: wall Y/Z, paving X/Y.
def brick(m,wall):
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');comb=n.new('ShaderNodeCombineXYZ');l.new(tc.outputs['Object'],sep.inputs[0])
    l.new(sep.outputs['Y' if wall else 'X'],comb.inputs['X']);l.new(sep.outputs['Z' if wall else 'Y'],comb.inputs['Y'])
    b=n.new('ShaderNodeTexBrick');l.new(comb.outputs[0],b.inputs['Vector']);b.inputs['Scale'].default_value=1.0;b.inputs['Brick Width'].default_value=.34 if wall else .72;b.inputs['Row Height'].default_value=.14 if wall else .50;b.inputs['Mortar Size'].default_value=.013
    b.inputs['Color1'].default_value=(.17,.075,.046,1) if wall else (.13,.17,.20,1)
    b.inputs['Color2'].default_value=(.31,.16,.10,1) if wall else (.23,.26,.30,1);b.inputs['Mortar'].default_value=(.035,.035,.042,1)
    l.new(b.outputs['Color'],p.inputs['Base Color']);bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.55;bump.inputs['Distance'].default_value=.018;l.new(b.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    if not wall:
        noise=n.new('ShaderNodeTexNoise');l.new(tc.outputs['Object'],noise.inputs['Vector']);noise.inputs['Scale'].default_value=1.7
        ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.28;ramp.color_ramp.elements[0].color=(.045,.045,.045,1);ramp.color_ramp.elements[1].position=.62;ramp.color_ramp.elements[1].color=(.56,.56,.56,1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Roughness'])
brick(mortar,True);brick(path,False)
s.render.filepath=str((out/'03_materials.png').resolve());bpy.ops.render.render(write_still=True)
key.data.energy=0
for side in [-1,1]:
    for j in [0,2]:
        y=-5+j*5.3+.35;light('Lantern pool','POINT',(side*2.30,y,2.5),(1,.52,.20),105,size=.16)
light('Blue moon wash','AREA',(1.2,7,8),(.25,.50,1),420,(0,1,1),5)
light('Entrance bounce','AREA',(0,-9,3),(.27,.40,.75),70,(0,5,1),3)
light('Far gate warm','AREA',(0,14,3),(1,.44,.18),130,(0,8,1),2)
s.render.filepath=str((out/'04_lighting.png').resolve());bpy.ops.render.render(write_still=True)
# Mild volumetric haze.
fog=bpy.data.materials.new('Blue grey haze');fog.use_nodes=True;n=fog.node_tree.nodes;n.clear();v=n.new('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(.55,.62,.75,1);v.inputs['Density'].default_value=.007;v.inputs['Anisotropy'].default_value=.3;o=n.new('ShaderNodeOutputMaterial');fog.node_tree.links.new(v.outputs[0],o.inputs['Volume'])
box('Fog volume',(0,4,3),(7,28,7),fog,0)
# Rain ribbons: varied lengths, thin widths, transparent fading at both ends.
rain=bpy.data.materials.new('Rain faded streaks');rain.use_nodes=True;n=rain.node_tree.nodes;n.clear();l=rain.node_tree.links
tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['UV'],sep.inputs[0]);ramp=n.new('ShaderNodeValToRGB');cr=ramp.color_ramp;cr.elements[0].color=(0,0,0,1);cr.elements[1].color=(0,0,0,1);cr.elements.new(.5).color=(.18,.18,.18,1);l.new(sep.outputs['Y'],ramp.inputs[0])
tr=n.new('ShaderNodeBsdfTransparent');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.46,.65,.85,1);em.inputs[1].default_value=.4;mix=n.new('ShaderNodeMixShader');l.new(ramp.outputs[0],mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);o=n.new('ShaderNodeOutputMaterial');l.new(mix.outputs[0],o.inputs[0])
vs=[];fs=[]
for i in range(2100):
    x=random.uniform(-2.95,2.95);y=random.uniform(-9.6,17);z=random.uniform(.15,5.5);ln=random.uniform(.045,.16);w=random.uniform(.001,.003);b=len(vs)
    vs.extend([(x-w,y,z),(x+w,y,z),(x+.035+w,y,z+ln),(x+.035-w,y,z+ln)]);fs.append((b,b+1,b+2,b+3))
mesh=bpy.data.meshes.new('Rain ribbons');mesh.from_pydata(vs,[],fs);mesh.update();uv=mesh.uv_layers.new()
for f in mesh.polygons:
    for i,loop in enumerate(f.loop_indices):uv.data[loop].uv=[(0,0),(1,0),(1,1),(0,1)][i]
o=bpy.data.objects.new('Rain ribbons',mesh);s.collection.objects.link(o);mesh.materials.append(rain)
# Film finish, still only.
s.use_nodes=True;n=s.node_tree.nodes;n.clear();l=s.node_tree.links;rl=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.threshold=2.0;g.quality='MEDIUM';l.new(rl.outputs['Image'],g.inputs[0]);o=n.new('CompositorNodeComposite');l.new(g.outputs[0],o.inputs[0])
s.render.resolution_percentage=100;s.cycles.samples=160;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025
s.render.filepath=str((out/'05_rain_still.png').resolve())
bpy.ops.wm.save_as_mainfile(filepath=str((out/'rain_alley.blend').resolve()))
bpy.ops.render.render(write_still=True)
for name in ['01_blockout.png','02_palette.png','03_materials.png','04_lighting.png','05_rain_still.png','rain_alley.blend']:assert (out/name).stat().st_size>0
print('RAIN_ALLEY_STILL_PASS',len(s.objects),'no video rendered')
