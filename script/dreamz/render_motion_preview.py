import bpy
from pathlib import Path
from mathutils import Vector
for path in sorted(Path("dreamz-motion-prototype").glob("*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    scene=bpy.context.scene
    scene.render.engine="BLENDER_WORKBENCH"
    scene.render.resolution_x=480
    scene.render.resolution_y=480
    scene.render.resolution_percentage=100
    scene.display.shading.color_type="MATERIAL"
    scene.display.shading.light="STUDIO"
    scene.display.shading.show_shadows=True
    bpy.ops.object.camera_add(location=(3,-5,2.7))
    cam=bpy.context.object
    cam.rotation_euler=(Vector((0,0,.85))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO"
    cam.data.ortho_scale=3.2
    scene.camera=cam
    scene.render.fps=24
    for frame in (1,13,25,37):
        scene.frame_set(frame)
        scene.render.filepath=str(Path("dreamz-motion-preview",f"{path.stem}-{frame}.png").resolve())
        bpy.ops.render.render(write_still=True)
