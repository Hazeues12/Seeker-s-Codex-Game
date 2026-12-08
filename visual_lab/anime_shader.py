import bpy
from mathutils import Vector
def apply_anime_material(mat, light=(.4,-.8,.65), threshold=.15):
    base=tuple(mat.diffuse_color)
    tint=(.55,.40,.43) if mat.name=="Skin" else (.42,.48,.65)
    mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    n=tree.nodes;l=tree.links
    geo=n.new('ShaderNodeNewGeometry')
    dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=Vector(light).normalized()
    l.new(geo.outputs['Normal'],dot.inputs[0])
    step=n.new('ShaderNodeMath');step.operation='GREATER_THAN';step.inputs[1].default_value=threshold
    l.new(dot.outputs['Value'],step.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=tuple(base[i]*tint[i] for i in range(3))+(1,);mix.inputs[2].default_value=base
    l.new(step.outputs[0],mix.inputs[0])
    emission=n.new('ShaderNodeEmission');l.new(mix.outputs[0],emission.inputs[0])
    output=n.new('ShaderNodeOutputMaterial');l.new(emission.outputs[0],output.inputs['Surface'])
def apply_all():
    for mat in bpy.data.materials:
        if mat.name not in ('Eye white','Pupil','Jade iris'):apply_anime_material(mat)
