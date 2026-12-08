import bpy
from mathutils import Vector
def apply_face_normals():
    obj=bpy.data.objects["Head continuous contour"]
    mesh=obj.data
    mesh.use_auto_smooth=True
    mesh.calc_normals_split()
    result=[]
    for loop in mesh.loops:
        p=mesh.vertices[loop.vertex_index].co
        original=loop.normal.copy()
        target=Vector((p.x*.65,-1.0,(p.z-.58)*.45)).normalized()
        weight=max(0,min(1,(-p.y-.06)/.20))*max(0,min(1,(p.z-.18)/.18))*max(0,min(1,(1.02-p.z)/.18))
        result.append(original.lerp(target,weight*.8).normalized())
    mesh.normals_split_custom_set(result)
    mesh.update()
    assert mesh.has_custom_normals
    print("FACE_NORMALS_PASS",len(result))
