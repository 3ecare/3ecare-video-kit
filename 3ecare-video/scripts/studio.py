"""Build a blank, local Cycles studio. Run in a new background Blender process."""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def main():
    if not bpy.app.background or bpy.data.filepath or "--" not in sys.argv:
        raise SystemExit("Use a fresh Blender background process with --factory-startup and -- OUTPUT.blend")
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".blend":
        raise SystemExit("Expected one new .blend filename")
    dest = Path(args[0]).expanduser().absolute()
    if dest.exists() or dest.is_symlink() or not dest.parent.is_dir():
        raise SystemExit("Choose an unused filename in an existing directory")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 2000
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.world = bpy.data.worlds.new("Neutral studio")
    scene.world.color = (0.24, 0.24, 0.24)
    studio = bpy.data.collections.new("Studio")
    product = bpy.data.collections.new("Product")
    for group in (studio, product):
        scene.collection.children.link(group)
    target = (0, 0, 0.10)
    for name, angle, height in (("Front", 0, 0), ("ThreeQuarter", 40, 12),
                                ("Side", 90, 0), ("Back", 180, 0)):
        data = bpy.data.cameras.new(name)
        data.lens = 85
        camera = bpy.data.objects.new(name, data)
        studio.objects.link(camera)
        a, h = math.radians(angle), math.radians(height)
        camera.location = (0.64 * math.sin(a) * math.cos(h), -0.64 * math.cos(a) * math.cos(h),
                           target[2] + 0.64 * math.sin(h))
        aim(camera, target)
        if name == "Front":
            scene.camera = camera
    for name, location, size, power in (("Key", (-0.34,-0.32,0.42), 0.4, 7),
                                         ("Fill", (0.4,-0.2,0.24), 0.32, 3),
                                         ("Rim", (0.12,0.3,0.36), 0.28, 6)):
        data = bpy.data.lights.new(name, type="AREA")
        data.energy, data.size = power, size
        light = bpy.data.objects.new(name, data)
        studio.objects.link(light)
        light.location = location
        aim(light, target)
    bpy.ops.mesh.primitive_plane_add(size=5)
    ground = bpy.context.object
    ground.name = "Ground"
    for group in list(ground.users_collection):
        group.objects.unlink(ground)
    studio.objects.link(ground)
    bpy.ops.object.select_all(action="DESELECT")
    scene.render.filepath = "//frames/"
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), check_existing=True)
    print("Created an empty studio. No product imported or frames rendered.")


if __name__ == "__main__":
    main()
