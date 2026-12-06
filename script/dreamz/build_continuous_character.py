"""Experimental continuous mannequin mesh, preserving the imported armature."""
import bpy
from pathlib import Path
from mathutils import Vector

out=Path("dreamz-continuous-prototype")
out.mkdir(exist_ok=True)
for path in sorted(Path("dreamz-motion-prototype").glob("*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    rigs=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
    assert meshes and len(rigs)==1, "Expected one imported skeleton"
    rig=rigs[0]
    rig.data.pose_position="REST"
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        for mod in list(obj.modifiers):
            obj.modifiers.remove(mod)
        matrix=obj.matrix_world.copy()
        obj.parent=None
        obj.matrix_world=matrix
        obj.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.object.join()
    body=bpy.context.object
    body.name="Dreamz continuous mannequin"
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for group in list(body.vertex_groups): body.vertex_groups.remove(group)
    body.data.remesh_voxel_size=.012
    bpy.ops.object.voxel_remesh()
    smooth=body.modifiers.new("Surface refinement","SMOOTH")
    smooth.factor=.65
    smooth.iterations=5
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    for poly in body.data.polygons: poly.use_smooth=True
    # Verify topology rather than assuming voxel remeshing joined every shell.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(body.data)
    remaining=set(bm.verts)
    components=[]
    while remaining:
        seed=remaining.pop()
        stack=[seed]
        count=1
        while stack:
            v=stack.pop()
            for edge in v.link_edges:
                other=edge.other_vert(v)
                if other in remaining:
                    remaining.remove(other)
                    stack.append(other)
                    count+=1
        components.append(count)
    nonmanifold=sum(not e.is_manifold for e in bm.edges)
    bm.free()
    print("Topology:",path.name,"components",sorted(components,reverse=True),"nonmanifold edges",nonmanifold)
    assert len(components)==1, "Body has disconnected mesh islands"
    assert nonmanifold==0, "Body is not a closed manifold"
    # Distance-based weighting is deterministic, but requires visual refinement.
    bones=list(rig.data.bones)
    groups=[body.vertex_groups.new(name=b.name) for b in bones]
    def distance(p,b):
        a=rig.matrix_world @ b.head_local
        z=rig.matrix_world @ b.tail_local
        d=z-a
        t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,1e-9)))
        return (p-a-t*d).length
    for v in body.data.vertices:
        p=body.matrix_world @ v.co
        near=sorted(range(len(bones)),key=lambda i:distance(p,bones[i]))[:4]
        weights=[1/max(.025,distance(p,bones[i]))**4 for i in near]
        total=sum(weights)
        for i,w in zip(near,weights): groups[i].add([v.index],w/total,"REPLACE")
    mod=body.modifiers.new("Dreamz skeletal deformation","ARMATURE")
    mod.object=rig
    rig.data.pose_position="POSE"
    bpy.ops.export_scene.gltf(filepath=str((out/path.name).resolve()),export_format="GLB")
    print(path.name,len(body.data.vertices),"vertices",len(bones),"bones")
