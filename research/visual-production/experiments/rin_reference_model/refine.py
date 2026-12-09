import bpy, math, json, struct
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
import random
out=Path('/tmp/rin-reference');out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/tmp/hair-source/rin_hair_study.blend')
scene=bpy.context.scene;rig=bpy.data.objects['Rin_Rig']
action=rig.animation_data.action
assert action and len(rig.data.bones)==21
# All new surfaces use the original rest skeleton, not posed coordinates.
rig.data.pose_position='REST';bpy.context.view_layer.update()
def material(name,c):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.88
    return m
ink=material('Reference ink cloth',(.018,.019,.024))
fold=material('Reference charcoal folds',(.042,.043,.049))
edge=material('Reference seam',(.065,.065,.073))
mask=material('Reference fitted mask',(.012,.014,.018))
skin=bpy.data.materials['Skin']
hair=bpy.data.materials['Ink black hair']
jade=material('Reference jade',(.12,.34,.16))
black=material('Reference lash',(.006,.007,.009))
white=material('Reference sclera',(.73,.71,.63))
metal=material('Reference dark silver',(.24,.25,.27))
glass=material('Reference blue vial',(.07,.22,.26))
created=[]
def remove(prefixes):
    for o in list(scene.objects):
        if o.type=='MESH' and o.name.startswith(prefixes):bpy.data.objects.remove(o,do_unlink=True)
def mesh(name,v,f,mat,bones):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);d.materials.append(mat)
    # Normals are recalculated on closed and open surfaces, no negative mirror transforms.
    for p in d.polygons:p.use_smooth=True
    groups={n:o.vertex_groups.new(name=n) for n in bones}
    for p in d.vertices:
        w=[]
        for n in bones:
            b=rig.data.bones[n];a=b.head_local;t=b.tail_local-a
            q=a+t*max(0,min(1,(p.co-a).dot(t)/t.length_squared))
            w.append((1/((p.co-q).length_squared+.0003),n))
        w=sorted(w,reverse=True)[:2];s=sum(x for x,n in w)
        for x,n in w:groups[n].add([p.index],x/s,'REPLACE')
    mod=o.modifiers.new('Original humanoid rig','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
    o.parent=rig;created.append(o);return o
def tube(name,rows,mat,bones,n=32,folds=0):
    v=[]
    if folds:
        dense=[]
        for a,b in zip(rows,rows[1:]):
            for k in range(3):
                t=k/3;dense.append((Vector(a[0]).lerp(Vector(b[0]),t),a[1]*(1-t)+b[1]*t,a[2]*(1-t)+b[2]*t))
        rows=dense+[rows[-1]]
    for j,(p,rx,ry) in enumerate(rows):
        p=Vector(p);t=Vector(rows[min(j+1,len(rows)-1)][0])-Vector(rows[max(j-1,0)][0]);t.normalize()
        side=t.cross(Vector((0,1,0)))
        if side.length<.001:side=t.cross(Vector((1,0,0)))
        side.normalize();depth=side.cross(t).normalized()
        for i in range(n):
            a=i*2*pi/n;k=folds*(sin(5*a+j*.48)+.35*sin(9*a-j*.29))
            v.append(tuple(p+side*(rx+k)*cos(a)+depth*(ry+k)*sin(a)))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    f += [tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))]
    return mesh(name,v,[tuple(reversed(q)) for q in f],mat,bones)
def strip(name,centers,widths,mat,bones,side=(1,0,0)):
    v=[]
    for p,w in zip(centers,widths):
        a=Vector(p);s=Vector(side)*w*.5;v.extend([a-s,a+s])
    o=mesh(name,v,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(centers)-1)],mat,bones)
    solid=o.modifiers.new('Cloth thickness','SOLIDIFY');solid.thickness=.0025
    return o
# Remove cylindrical facial graphics and replace with a nose-bridge-to-chin shaped cloth panel.
remove(('Mask fitted shell','Angular lash silhouette','Eye aperture','Iris','Pupil','Catchlight','Angular brow','Headband plate','Outer robe torso','Split robe skirt','Crossed lapel','Waist sash','Sash buckle','Utility pouch','Forearm wrap','Headband tie','Leg','Arm','Hand'))
# Headspace matches original .22 scale at z=1.51. Face patch follows original ring contour.
def hs(x,y,z):return (x*.22,y*.22,1.51+z*.22)
def face_y(x):return .02-.36*math.sqrt(max(.05,1-(x/.46)**2))
# Surface-following cloth mask: wrap the lower head rather than crossing the chin with a flat patch.
head_profile=[(.0,.12,.13,0),(.12,.29,.24,-.015),(.32,.39,.32,0),(.57,.46,.36,.02),(.80,.46,.35,.03),(1.,.32,.27,.04),(1.08,.04,.04,.04)]
def head_section(z):
    for A,B in zip(head_profile,head_profile[1:]):
        if A[0]<=z<=B[0]:
            k=(z-A[0])/(B[0]-A[0]);return tuple(A[q]*(1-k)+B[q]*k for q in (1,2,3))
    raise ValueError(z)
v=[];n=64
for j in range(13):
    t=j/12
    for i in range(n):
        a=2*pi*i/n;front=max(0,-sin(a));nose=front**12
        top=.31+.18*front+.055*nose
        z=.018+(top-.018)*t
        rx,ry,cy=head_section(z)
        x=(rx+.024)*cos(a)
        y=cy+(ry+.028)*sin(a)-.065*nose*sin(pi*t*.85)
        v.append(hs(x,y,z))
faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(12) for i in range(n)]
faces.append(tuple(reversed(range(n))))
o=mesh('Reference sculpted mask',v,faces,mask,['Head'])
o.modifiers.new('Mask cloth thickness','SOLIDIFY').thickness=.0015
# Subtle center stitching on the nose and chin, not a bright graphic stripe.
seam=[]
for i in range(12):
    t=i/11;z=.025+.50*t;rx,ry,cy=head_section(z)
    seam.append(hs(0,cy-ry-.030-.065*sin(pi*t*.85),z))
strip('Reference mask center stitch',seam,[.0015]*len(seam),fold,['Head'])
# Follow actual facial ring depth; subdivide convex eye patches to avoid planar decals.
def face_surface(x,z):
    rx,ry,cy=head_section(z)
    return cy-ry*math.sqrt(max(.015,1-(x/rx)**2))
def patch(name,pts,m,offset,s):
    pts=[(s*x,z) for x,z in pts]
    if s<0:pts.reverse()
    cx=sum(x for x,z in pts)/len(pts);cz=sum(z for x,z in pts)/len(pts)
    n=len(pts);verts=[hs(cx,face_surface(cx,cz)-offset,cz)]
    for t in (.5,1):
        for x,z in pts:
            X=cx+(x-cx)*t;Z=cz+(z-cz)*t
            verts.append(hs(X,face_surface(X,Z)-offset,Z))
    fs=[(0,1+i,1+(i+1)%n) for i in range(n)]
    fs += [(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)]
    return mesh(name,verts,fs,m,['Head'])
iris_outer=material('Reference deep jade limbal ring',(.025,.10,.057))
iris_light=material('Reference jade lower reflection',(.21,.48,.25))
lid_shadow=material('Reference eyelid shadow',(.35,.19,.13))
for s in [-1,1]:
    patch('Reference eyelid socket',[(.043,.563),(.13,.644),(.26,.653),(.39,.611),(.33,.548),(.17,.52)],lid_shadow,.010,s)
    patch('Reference tapered lash',[(.055,.572),(.135,.625),(.25,.64),(.38,.609),(.30,.55),(.17,.54)],black,.020,s)
    patch('Reference eye aperture',[(.091,.574),(.15,.606),(.25,.617),(.345,.599),(.28,.563),(.17,.558)],white,.028,s)
    for name,rx,rz,m,off in [('Iris rim',.047,.030,iris_outer,.036),('Jade iris',.039,.026,jade,.039),('Narrow pupil',.016,.024,black,.043)]:
        patch('Reference '+name,[(.222+rx*cos(i*2*pi/32),.588+rz*sin(i*2*pi/32)) for i in range(32)],m,off,s)
    patch('Reference iris lower reflection',[(.222+.026*cos(pi+i*pi/16),.585+.016*sin(pi+i*pi/16)) for i in range(17)],iris_light,.046,s)
    patch('Reference eye glint',[(.209+.008*cos(i*2*pi/16),.599+.007*sin(i*2*pi/16)) for i in range(16)],white,.049,s)
    patch('Reference sharp brow',[(.067,.652),(.158,.677),(.31,.699),(.365,.687),(.17,.653)],hair,.018,s)
# Cloth headband rather than bright metal block; sculpted collar and cross-wrap robe.
# Textured dark fabric patch; actual glyphs generated from Noto CJK in CI.
bandmat=material('Reference embroidered headband',(.65,.65,.65))
tex=bandmat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load('/tmp/rin-headband.png');tex.image.pack()
bandmat.node_tree.links.new(tex.outputs['Color'],bandmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
bv=[];bf=[]
for j in range(5):
    for i in range(17):
        x=-.275+.55*i/16;z=.715+.145*j/4
        bv.append(hs(x,face_y(x)-.085,z))
for j in range(4):
    for i in range(16):
        k=j*17+i;bf.append((k,k+1,k+18,k+17))
band=mesh('Reference embroidered forehead panel',bv,bf,bandmat,['Head'])
uv=band.data.uv_layers.new(name='Embroidery UV')
for loop in band.data.loops:
    j,i=divmod(loop.vertex_index,17);uv.data[loop.index].uv=(i/16,j/4)
tube('Reference high collar',[((0,0,1.36),.19,.13),((0,.018,1.43),.135,.105),((0,.014,1.49),.09,.085),((0,.002,1.545),.065,.071)],ink,['Chest','Neck'],folds=.008)
tube('Reference layered torso',[((0,0,z),a,b) for z,a,b in [(.88,.172,.11),(.99,.165,.11),(1.08,.153,.103),(1.22,.195,.12),(1.33,.226,.125),(1.39,.20,.103)]],ink,['Hips','Spine','Chest'],folds=.009)
for s in [-1,1]:
    # Asymmetric overlap: one long diagonal seam, one short inner collar.
    if s==1:
        strip('Reference wrap lapel',[(.153,-.115,1.395),(.107,-.139,1.31),(.028,-.141,1.23),(-.07,-.123,1.13),(-.151,-.096,1.02)],[.052,.056,.061,.063,.046],ink,['Chest','Spine','Hips'])
        strip('Reference fine seam',[(.179,-.118,1.395),(.135,-.142,1.31),(.059,-.144,1.23),(-.038,-.126,1.13),(-.128,-.099,1.02)],[.003]*5,edge,['Chest','Spine','Hips'])
    else:
        strip('Reference inner collar',[(-.145,-.116,1.395),(-.085,-.135,1.32),(-.028,-.146,1.245)],[.052,.052,.043],ink,['Chest','Spine'])
    side='L' if s>0 else 'R'
    arm=['UpperArm.'+side,'LowerArm.'+side]
    tube('Reference gathered sleeve '+side,[((s*x,0,z),r,d) for x,z,r,d in [(.17,1.36,.086,.083),(.21,1.34,.087,.082),(.25,1.31,.083,.080),(.30,1.28,.081,.076),(.34,1.24,.074,.071),(.38,1.215,.071,.065),(.40,1.20,.064,.064),(.43,1.17,.058,.054),(.445,1.16,.054,.051),(.46,1.15,.051,.049)]] ,ink,arm,folds=.0075)
    tube('Reference wrapped forearm '+side,[((s*x,0,z),r,r*.92) for x,z,r in [(.43,1.17,.052),(.49,1.13,.047),(.55,1.09,.038),(.59,1.06,.031)]],fold,['LowerArm.'+side],folds=.003)
    # Overlapping slanted wrist wraps following forearm direction.
    axis=Vector((s*.17,0,-.12)).normalized();sidevec=axis.cross(Vector((0,1,0))).normalized();depth=sidevec.cross(axis).normalized()
    for k in range(6):
        t=k/6;center=Vector((s*(.435+.15*t),0,1.17-.105*t));radius=.054-.019*t
        vv=[]
        for j in range(33):
            a=j*2*pi/32;p=center+sidevec*radius*cos(a)+depth*radius*.94*sin(a)+axis*(.012*cos(a))
            vv.extend([p-axis*.012,p+axis*.012])
        mesh('Reference diagonal wrist band '+side+str(k),vv,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(32)],ink,['LowerArm.'+side])
    tube('Reference fingerless glove '+side,[((s*x,0,z),r,d) for x,z,r,d in [(.59,1.06,.031,.027),(.63,1.03,.039,.024),(.67,1.01,.028,.019)]],ink,['Hand.'+side])
    for k in range(4):
        a=Vector((s*.655,(k-1.5)*.014,1.018));b=a+Vector((s*(.036-.003*abs(k-1.5)),0,-.024))
        tube('Reference exposed fingertip '+side+str(k),[(a,.009,.007),(b,.007,.006)],skin,['Hand.'+side],n=10)
    leg=['UpperLeg.'+side,'LowerLeg.'+side]
    tube('Reference baggy trousers '+side,[((s*x,y,z),r,d) for x,y,z,r,d in [(.095,0,.89,.10,.107),(.10,0,.77,.112,.105),(.11,0,.66,.105,.10),(.116,-.015,.54,.096,.09),(.117,-.015,.49,.095,.083),(.119,-.012,.46,.081,.075),(.12,-.005,.435,.073,.068),(.12,0,.415,.063,.061),(.12,0,.395,.059,.057)]] ,ink,leg,folds=.0065)
    tube('Reference gathered trouser cuff '+side,[((s*.12,0,z),r,r*.96) for z,r in [(.432,.067),(.413,.069),(.39,.063),(.378,.056)]],ink,['LowerLeg.'+side],folds=.002)
    tube('Reference shin cloth '+side,[((s*.12,0,z),r,r*.96) for z,r in [(.41,.054),(.32,.052),(.20,.043),(.12,.044),(.08,.043)]],fold,['LowerLeg.'+side,'Foot.'+side],folds=.003)
    # diagonal wrap strips conform to limb rather than circular torus bands.
    for k in range(8):
        z=.12+k*.036
        pts=[(s*.12+.046*cos(a),.048*sin(a),z+.015*cos(a)) for a in [j*2*pi/32 for j in range(33)]]
        strip('Reference shin wrap '+side+str(k),pts,[.023]*len(pts),ink,['LowerLeg.'+side],side=(0,0,1))
    strip('Reference skirt panel '+side,[(s*.10,-.11,.94),(s*.15,-.125,.82),(s*.18,-.11,.66)],[.19,.18,.13],ink,['Hips','UpperLeg.'+side])
    strip('Reference long headband ribbon '+side,[(s*.045,.087,1.69),(s*.065,.16,1.675),(s*.12,.25,1.635),(s*.16,.34,1.60)],[.032,.034,.031,.012],ink,['Tie.'+side],side=(0,0,1))
# Raised folded cowl across the back and shoulder line.
v=[]
for j,(z,rx,ry,cy) in enumerate([(1.32,.205,.11,.025),(1.39,.18,.13,.035),(1.47,.105,.108,.040),(1.49,.082,.085,.026)]):
    for i in range(33):
        a=-.05+pi*1.1*i/32
        v.append((rx*cos(a),cy+ry*sin(a),z+.008*sin(a*4+j)))
o=mesh('Reference folded rear hood',v,[(j*33+i,j*33+i+1,(j+1)*33+i+1,(j+1)*33+i) for j in range(3) for i in range(32)],fold,['Chest','Neck'])
o.modifiers.new('Hood cloth thickness','SOLIDIFY').thickness=.004
strip('Reference rear robe flap',[(0,.115,.96),(0,.15,.83),(0,.14,.69)],[.33,.36,.32],ink,['Hips','UpperLeg.L','UpperLeg.R'])
tube('Reference wrapped waist sash',[((0,0,z),r,d) for z,r,d in [(.91,.193,.13),(.945,.198,.136),(.985,.184,.125),(1.015,.172,.115)]],ink,['Hips'],folds=.004)
# Three overlapping fabric belts with diagonal creases, matching the reference's tied sash.
for k in range(3):
    v=[];n=48
    for j in range(3):
        for i in range(n):
            a=i*2*pi/n;z=.922+k*.029+(j-1)*.018+.011*sin(a+k*.55)
            rx=.202-k*.006+(.002 if j==1 else 0);ry=.140-k*.006+(.002 if j==1 else 0)
            v.append((rx*cos(a),ry*sin(a),z))
    ob=mesh('Reference layered sash %d'%k,v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)],fold if k==1 else ink,['Hips'])
    ob.modifiers.new('Sash edge thickness','SOLIDIFY').thickness=.0025
# Raised cloth folds follow the wrap neckline and compress towards the belt.
for s in (-1,1):
    strip('Reference cowl folded rim',[(s*.175,-.088,1.385),(s*.133,-.143,1.344),(s*.07,-.154,1.28),(0,-.147,1.255)],[.045,.052,.050,.034],fold,['Chest','Neck'])
    strip('Reference waist compression fold',[(s*.155,-.08,1.07),(s*.115,-.118,1.033),(s*.055,-.127,1.018)],[.014,.019,.010],fold,['Spine','Hips'])
strip('Reference hanging sash',[(.10,-.14,.99),(.12,-.16,.84),(.15,-.17,.63),(.16,-.15,.53)],[.065,.073,.074,.055],ink,['Hips','UpperLeg.L'])
for i in range(2):
    x=.19+i*.034
    tube('Reference utility vial '+str(i),[((x,-.075,z),r,r) for z,r in [(.84,.014),(.855,.017),(.925,.017),(.94,.014)]],glass,['Hips'],n=16)
    tube('Reference vial cap '+str(i),[((x,-.075,z),.018,.018) for z in [.937,.953]],metal,['Hips'],n=16)
# Replace the radial crown with overlapping asymmetric swept locks.
remove(('Angular crown','Angular fringe','Hair main mass'))
# Fit a continuous dark scalp cap around the occiput, temple and nape.
# Separate mesh below pointed locks prevents exposed skin in rear/side views.
n=64;rows=16;v=[]
for j in range(rows+1):
    t=j/rows
    for i in range(n):
        a=2*pi*i/n;front=max(0,-sin(a))
        low=.28+.53*front**2+.035*cos(7*a)
        z=low+(1.13-low)*t
        # Head ring interpolation: envelop original head radius at every covered level.
        profile=[(.0,.12,.13,0),(.12,.29,.24,-.015),(.32,.39,.32,0),(.57,.46,.36,.02),(.80,.46,.35,.03),(1.,.32,.27,.04),(1.08,.04,.04,.04),(1.14,.015,.015,.04)]
        for A,B in zip(profile,profile[1:]):
            if A[0]<=z<=B[0]:
                k=(z-A[0])/(B[0]-A[0]);rx,ry,cy=[A[q]*(1-k)+B[q]*k for q in (1,2,3)];break
        v.append(hs((rx+.027)*cos(a),cy+(ry+.031)*sin(a),z))
mesh('Reference continuous scalp cap',v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rows) for i in range(n)],hair,['Head'])
# Original sculpted lock surfaces: tapered blade cross-section with an offset ridge.
# Directional layers follow the scalp rather than radiating from a single crown.
rng=random.Random(61)
ridge=material('Hair restrained satin ridge',(.027,.028,.032))
def swept_lock(name,points,width):
    a,b,c,d=map(Vector,points);verts=[];steps=12
    for j in range(steps+1):
        t=j/steps;u=1-t
        p=u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d
        tangent=(3*u*u*(b-a)+6*u*t*(c-b)+3*t*t*(d-c)).normalized()
        normal=Vector((p.x,p.y-.035,(p.z-.65)*.7)).normalized()
        side=tangent.cross(normal)
        if side.length<.01:side=tangent.cross(Vector((0,1,0)))
        side.normalize();normal=side.cross(tangent).normalized()
        w=width*(.82+.30*sin(pi*t))*(1-t)**.65+.002
        # A flattened six-point cross section, not a round cylinder.
        for x,y in [(-1,0),(-.40,.22),(.12,.36),(1,0),(.32,-.17),(-.46,-.13)]:
            q=p+side*x*w+normal*y*w;verts.append(hs(*q))
    faces=[(j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i) for j in range(steps) for i in range(6)]
    faces.extend([tuple(reversed(range(6))),tuple(range(steps*6,(steps+1)*6))])
    ob=mesh(name,verts,faces,hair,['Head'])
    ob.data.materials.append(ridge)
    for poly in ob.data.polygons:
        if poly.index<steps*6 and poly.index%6==1:poly.material_index=1
    # Recalculate closed-mesh normals consistently.
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    return ob
# Rear and side locks arranged in descending, overlapping layers.
for layer,(base,n) in enumerate([(.99,9),(.83,11),(.65,10)]):
    for i in range(n):
        a=.06+(pi-.12)*(i+.5)/n+rng.uniform(-.045,.045)
        end=a+rng.uniform(.10,.36)
        z=base+rng.uniform(-.035,.035);r=.48 if layer<2 else .44
        p=[(.20*cos(a),.045+.20*sin(a),z+.16),(.39*cos(a),.045+.35*sin(a),z+.12),
           (r*cos(end),.045+(r-.05)*sin(end),z-.04),
           ((r+.09)*cos(end),.045+(r+.025)*sin(end),z-.21-rng.random()*.09)]
        swept_lock('Rin layered rear %d %02d'%(layer,i),p,.095+rng.random()*.032)
# Crown: irregular low swept silhouette, no identical radial spikes.
for i in range(11):
    a=2*pi*i/11+rng.uniform(-.14,.14);b=a+.38+rng.uniform(-.17,.12)
    endz=1.10+rng.uniform(-.13,.12)
    swept_lock('Rin swept crown %02d'%i,[(.075*cos(a),.055+.07*sin(a),1.045),(.23*cos(a),.05+.23*sin(a),1.20),(.40*cos(b),.05+.35*sin(b),1.20),(.57*cos(b),.05+.43*sin(b),endz)],.10+rng.random()*.045)
# Hand-directed bangs: split around the forehead inscription with unequal lengths.
# Central glyph field stays clear; side strands drop beside rather than over both eyes.
fringe=[
([(-.18,-.12,1.07),(-.31,-.31,1.04),(-.40,-.39,.83),(-.46,-.30,.48)],.112),
([(-.09,-.20,1.10),(-.22,-.38,1.07),(-.30,-.42,.89),(-.35,-.40,.68)],.100),
([(.01,-.15,1.13),(-.09,-.34,1.09),(-.23,-.40,1.00),(-.27,-.40,.82)],.105),
([(.13,-.16,1.12),(.22,-.33,1.08),(.32,-.38,.92),(.38,-.35,.63)],.108),
([(.23,-.07,1.06),(.40,-.23,1.02),(.47,-.30,.82),(.48,-.29,.46)],.105),
([(-.33,-.06,.99),(-.45,-.16,.97),(-.50,-.23,.70),(-.48,-.21,.39)],.085),
([(.34,-.02,.96),(.46,-.13,.91),(.51,-.20,.69),(.47,-.17,.36)],.083)]
for i,(p,w) in enumerate(fringe):swept_lock('Rin directed fringe %02d'%i,p,w)
# Add a few lifted irregular top locks, rather than a symmetric spiked crown.
for i,(pts,w) in enumerate([
    ([(-.13,.015,1.09),(-.20,.035,1.22),(-.27,.03,1.27),(-.37,-.02,1.31)],.095),
    ([(.02,.08,1.07),(.03,.07,1.25),(.13,.02,1.31),(.20,-.03,1.37)],.097),
    ([(.18,.09,1.06),(.29,.10,1.21),(.37,.10,1.23),(.48,.08,1.24)],.082),
    ([(-.15,.16,1.04),(-.27,.22,1.18),(-.39,.24,1.22),(-.48,.23,1.18)],.083)
]):
    swept_lock('Rin lifted crown %02d'%i,pts,w)
# Merge only Head-weighted hair surfaces with identical deform modifier semantics.
# Joining retains materials and exact geometry; verify counts and all Head weights.
hair_parts=[o for o in created if o.name.startswith(('Rin layered rear','Rin swept crown','Rin directed fringe','Rin lifted crown','Reference continuous scalp cap'))]
hair_before={'objects':len(hair_parts),'vertices':sum(len(o.data.vertices) for o in hair_parts),'faces':sum(len(o.data.polygons) for o in hair_parts)}
assert all(len(o.vertex_groups)==1 and o.vertex_groups[0].name=='Head' and len(o.modifiers)==1 and o.modifiers[0].object==rig for o in hair_parts)
bpy.ops.object.select_all(action='DESELECT')
for o in hair_parts:o.select_set(True)
merged=hair_parts[0];bpy.context.view_layer.objects.active=merged
created=[o for o in created if o not in hair_parts]
bpy.ops.object.join()
merged.name='Rin merged layered hair';created.append(merged)
assert len(merged.data.vertices)==hair_before['vertices'] and len(merged.data.polygons)==hair_before['faces']
assert all(len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-6 for v in merged.data.vertices)
hair_after={'objects':1,'vertices':len(merged.data.vertices),'faces':len(merged.data.polygons),'materials':len(merged.data.materials)}
print('RIN_HAIR_BATCH',json.dumps({'before':hair_before,'after':hair_after}))
# Reference-driven crossed sword fittings. Preserve the animated drawn weapon.
remove(('Sword scabbard','Sword grip','Sword guard'))
lacquer=material('Reference dark lacquer',(.023,.024,.031))
fitting=material('Reference aged steel fitting',(.14,.145,.153))
braid=material('Reference black hilt braid',(.012,.013,.017))
inlay=material('Reference subdued hilt diamonds',(.26,.24,.21))
# Each assembly uses four material buckets. Geometry is joined at construction,
# with one chest weight throughout to avoid stretching a rigid scabbard.
def sword_equipment(side):
    a=Vector((side*.24,.173 if side>0 else .211,1.46))
    b=Vector((-side*.24,a.y+.015,.65))
    axis=(a-b).normalized();right=axis.cross(Vector((0,1,0))).normalized();back=right.cross(axis).normalized()
    buckets={}
    def add(m,verts,faces):
        if m.name not in buckets:buckets[m.name]=[m,[],[]]
        m,vs,fs=buckets[m.name];offset=len(vs);vs.extend(verts);fs.extend(tuple(offset+i for i in face) for face in faces)
    def ring(rows,m,shape):
        vs=[]
        for t,w,d in rows:
            center=a+axis*t
            for x,y in shape:vs.append(tuple(center+right*x*w+back*y*d))
        n=len(shape);fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
        fs.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))]);add(m,vs,fs)
    octagon=[(-.72,-1),(.72,-1),(1,-.65),(1,.65),(.72,1),(-.72,1),(-1,.65),(-1,-.65)]
    length=(a-b).length
    ring([(-length,.020,.014),(-length+.015,.025,.017),(-.06,.025,.017),(0,.026,.018)],lacquer,octagon)
    for t,w,d in [(-length+.01,.027,.019),(-.022,.029,.020),(-.075,.027,.019)]:
        ring([(t-.007,w*.94,d*.94),(t,w,d),(t+.007,w*.94,d*.94)],fitting,octagon)
    def finish(label):
        for m,vs,fs in buckets.values():
            ob=mesh(label+' '+m.name,vs,fs,m,['Chest'])
            import bmesh
            bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
            for poly in ob.data.polygons:poly.use_smooth=False
        buckets.clear()
    finish('Reference scabbard assembly '+str(side))
    # Long black wrapped grip, small round guard and dark metal pommel.
    oval=[(cos(i*2*pi/12),sin(i*2*pi/12)) for i in range(12)]
    ring([(.007,.034,.026),(.015,.041,.032),(.023,.036,.028)],fitting,oval)
    ring([(.023,.014,.013),(.042,.016,.014),(.175,.015,.013),(.19,.013,.012)],braid,octagon)
    ring([(.177,.016,.015),(.191,.016,.015),(.196,.013,.012)],fitting,octagon)
    for k in range(6):
        t=.045+k*.021
        # Recess-like diamond inlays on the two broad faces, tightly spaced like wrap openings.
        for sign in (-1,1):
            center=a+axis*t+back*sign*.0145
            verts=[tuple(center+right*x+axis*y) for x,y in [(0,-.007),(.006,0),(0,.007),(-.006,0)]]
            add(inlay,verts,[(0,1,2,3)] if sign>0 else [(3,2,1,0)])
    finish('Reference stowed inspection assembly' if side<0 else 'Reference permanent hilt')
for side in (-1,1):sword_equipment(side)
# Keep original animation keys.
rig.data.pose_position='POSE';scene.frame_set(1);bpy.context.view_layer.update()
for o in created:
    assert all(math.isfinite(x) for v in o.data.vertices for x in v.co)
    assert all(abs(sum(g.weight for g in v.groups)-1)<1e-5 for v in o.data.vertices)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','ARMATURE'):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Rin_Reference.blend'))
p=out/'Rin_Reference.glb'
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_nla_strips=False,export_force_sampling=True)
with p.open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12));size,kind=struct.unpack('<I4s',f.read(8));g=json.loads(f.read(size))
assert magic==b'glTF' and version==2 and g.get('skins') and len(g.get('animations',[]))==1
assert g['animations'][0]['name']==action.name
cam=scene.camera;scene.render.resolution_x=768;scene.render.resolution_y=896;scene.cycles.samples=16
cam.data.type='ORTHO';cam.data.ortho_scale=2.2
for name,loc,frame in [('front',(0,-5,.95),1),('three_quarter',(3,-5,1.4),1),('back',(0,5,.95),1),('combat',(3,-5,1.4),14)]:
    scene.frame_set(frame);cam.location=loc;cam.rotation_euler=(Vector((0,0,.91))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
report={'new_meshes':len(created),'bones':len(rig.data.bones),'animation':action.name,'bytes':p.stat().st_size,'hair_batch':{'before':hair_before,'after':hair_after},'scope':'Reference-driven rigged prototype; not final art or production replacement.'}
(out/'validation.json').write_text(json.dumps(report,indent=2));print('RIN_REFERENCE_PASS',json.dumps(report))
