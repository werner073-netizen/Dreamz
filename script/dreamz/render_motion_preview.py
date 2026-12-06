import bpy
from pathlib import Path
from mathutils import Vector

out=Path("dreamz-motion-preview")
out.mkdir(exist_ok=True)
for path in sorted(Path("dreamz-motion-prototype").glob("*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.render.resolution_x=720
    scene.render.resolution_y=720
    scene.render.resolution_percentage=100
    def material(name,color):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*color,1)
        p.inputs["Roughness"].default_value=.48
        return m
    clay=material("Dreamz porcelain",(.62,.57,.50))
    floor=material("Studio floor",(.22,.25,.29))
    for obj in list(scene.objects):
        if obj.type=="MESH":
            obj.data.materials.clear()
            obj.data.materials.append(clay)
            for poly in obj.data.polygons: poly.use_smooth=True
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.025))
    bpy.context.object.data.materials.append(floor)
    scene.world=bpy.data.worlds.new("Studio ambient")
    scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.45,.48,.55,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.35
    def area(name,location,power,size):
        d=bpy.data.lights.new(name,"AREA")
        d.energy=power
        d.shape="DISK"
        d.size=size
        o=bpy.data.objects.new(name,d)
        scene.collection.objects.link(o)
        o.location=location
        o.rotation_euler=(Vector((0,0,.9))-o.location).to_track_quat("-Z","Y").to_euler()
    area("Key",(3,-4,5),650,4)
    area("Fill",(-3,-2,3),350,3)
    area("Rim",(1,3,4),750,3)
    bpy.ops.object.camera_add(location=(3,-5,2.4))
    cam=bpy.context.object
    cam.data.type="ORTHO"
    cam.data.ortho_scale=2.5
    scene.camera=cam
    scene.render.fps=24
    for frame,location in [(1,(0,-6,1.3)),(13,(6,0,1.3)),(25,(3,-5,2.4)),(37,(3,-5,2.4))]:
        cam.location=location
        cam.rotation_euler=(Vector((0,0,.95))-cam.location).to_track_quat("-Z","Y").to_euler()
        scene.frame_set(frame)
        scene.render.filepath=str((out/f"{path.stem}-{frame}.png").resolve())
        bpy.ops.render.render(write_still=True)
