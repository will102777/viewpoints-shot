"""Build an editable viewpoints-shot rehearsal in Blender 4.5 LTS. See docs/blender.md."""

import argparse
import shutil
import sys
from functools import lru_cache
from math import cos, log10, pi, sin, tau
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from shotplan import closest_target, load_plan


def collection(scene, name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def link(group, name, data):
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    return obj


def rgb(code):
    return tuple((b / 255) ** 2.2 for b in bytes.fromhex(code))


@lru_cache(None)
def paint(code):
    material = bpy.data.materials.new("Swatch " + code)
    material.diffuse_color = (*rgb(code), 1)
    return material


INK, JADE, MINT, IVORY = "203344", "208384", "85CDC1", "FFF4D7"
SLATE, STEEL, STONE = "4D677C", "8EA8B9", "D1DCDD"
GOLD, RED, PINE = "FFB334", "E24A3E", "387866"


class Model:
    """Batch related primitives into one editable mesh with flat material slots."""

    def __init__(self):
        self.verts = []
        self.faces = []
        self.colors = []

    def loft(self, lower, upper, color):
        n = len(lower)
        start = len(self.verts)
        self.verts.extend(lower)
        self.verts.extend(upper)
        self.faces.append(tuple(reversed(range(start, start + n))))
        self.faces.append(tuple(range(start + n, start + 2 * n)))
        for j in range(n):
            a, b = start + j, start + (j + 1) % n
            self.faces.append((a, b, b + n, a + n))
        self.colors.extend([color] * (n + 2))

    def box(self, x, y, bottom, w, d, height, color, taper=1):
        def section(z, scale):
            return [(x + i * w * scale / 2, y + j * d * scale / 2, z)
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

        self.loft(section(bottom, 1), section(bottom + height, taper), color)

    def tube(self, a, b, radius, color, sides=10, end_radius=None):
        a, b = Vector(a), Vector(b)
        rotation = (b - a).to_track_quat("Z", "Y")
        rim = [rotation @ Vector((cos(tau * k / sides), sin(tau * k / sides), 0))
               for k in range(sides)]
        self.loft([a + v * radius for v in rim],
                  [b + v * (end_radius or radius) for v in rim], color)

    def ring(self, center, normal, radius, thickness, color, steps=24):
        rotation = Vector(normal).to_track_quat("Z", "Y")
        points = [Vector(center) + rotation @ Vector((cos(a), sin(a), 0)) * radius
                  for a in (tau * i / steps for i in range(steps))]
        for i, point in enumerate(points):
            self.tube(points[i - 1], point, thickness, color, 6)

    def finish(self, group, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        palette = list(dict.fromkeys(self.colors))
        for code in palette:
            mesh.materials.append(paint(code))
        mesh.polygons.foreach_set("material_index", [palette.index(c) for c in self.colors])
        mesh.update()
        return link(group, name, mesh)


def tower(group):
    # The shell has no intermediate slabs, so the gallery camera can see the damper.
    levels = [("Podium", 0, 117.6, 32.6, 23.6, 24)]
    levels += [(f"Tier {i + 1:02d}", 117.6 + 33.6 * i, 33.6, 23.6, 27.73, 8)
               for i in range(8)]
    levels += [("Observatory", 386.4, 33.6, 14.6, 18.72, 8),
               ("Lantern", 420, 18, 10.8, 10.8, 4), ("Beacon", 438, 10, 8.4, 8.4, 2)]
    for name, z, height, r, top, floors in levels:
        model = Model()
        model.box(0, 0, z, 2*r, 2*r, height, JADE, top / r)
        for i in range(1, floors + 1):
            t = i / floors
            width = 2 * (r + (top - r) * t) + .35
            # Narrow perimeter ledges keep the interior clear.
            for sign in (-1, 1):
                h = z + height * t - .45
                model.box(0, sign * width/2, h, width, .6, .42, INK)
                model.box(sign * width/2, 0, h, .6, width, .42, INK)
        for i in range(-4, 5):
            for sign in (-1, 1):
                ribs = [(sign, i/4)]
                if abs(i) < 4:
                    ribs.append((i/4, sign))
                for x, y in ribs:
                    model.tube((x*r, y*r, z), (x*top, y*top, z + height),
                               .48 if abs(i) == 4 else .22, MINT, 6)
        model.box(0, 0, z + height - 1, 2*top + 1, 2*top + 1, .95, MINT)
        model.finish(group, name)
    mast = Model()
    for z, end, radius in [(448, 456, 7.8), (456, 462, 6.8), (462, 479, 3.45),
                           (479, 496, 2.66), (496, 506, 1.65), (506, 508, .55)]:
        mast.tube((0, 0, z), (0, 0, end), radius, STEEL, 20)
        mast.tube((0, 0, z), (0, 0, z + .5), radius + .18, IVORY, 20)
    mast.finish(group, "Spire")


def gallery(group):
    room = Model()
    room.box(0, 0, 371, 22, 22, .4, SLATE)
    for x in range(-11, 12):
        room.box(x, 10, 371, .45, 1, 15, INK)
    for z in (372, 375, 383, 385):
        room.box(0, 9.45, z, 23, .25, .18, IVORY)
    for i in range(8):
        a = tau * i / 8
        x, y = cos(a), sin(a)
        room.tube((2*x, 2*y, 381), (3.1*x, 3.1*y, 386), .057, STEEL)
        room.tube((1.2*x, 1.2*y, 375), (6*x, 6*y, 373), .13, STEEL)
        room.tube((3.6*x, 3.6*y, 374), (6*x, 6*y, 373), .28, GOLD)
    room.tube((0, 0, 374.7), (0, 0, 376.6), 1.3, SLATE, 32)
    room.finish(group, "Gallery | Suspension and pistons")
    ball = Model()
    for i in range(32):
        a, b = pi * i / 32, pi * (i + 1) / 32
        ball.tube((0, 0, 379 - 2.75*cos(a)), (0, 0, 379 - 2.75*cos(b)),
                  max(.01, 2.75*sin(a)), GOLD, 64, max(.01, 2.75*sin(b)))
        if i and i % 2 == 0:
            ball.ring((0, 0, 379 - 2.75*cos(a)), (0, 0, 1), 2.75*sin(a), .018, "925319", 48)
    ball.finish(group, "Damper | Plate courses")


def city(group):
    town = Model()
    town.box(0, 0, -1, 6000, 6000, .995, STONE)
    town.box(0, -92, -.05, 1800, 19, .05, SLATE)
    town.box(96, 0, -.05, 18, 1800, .06, SLATE)
    for i in range(-100, 101):
        town.box(6*i, -93, .01, 3, .16, .01, IVORY)
        town.box(96, 6*i, .02, .16, 3, .01, IVORY)
    for i in range(-6, 7):
        town.box(-24 + i*.86, -92, .03, .45, 15, .01, IVORY)
    town.finish(group, "Xinyi and Songzhi | Crossing")

    blocks = Model()
    for i in range(-10, 11):
        for j in range(-10, 11):
            # Leave the southwest ascent and the central plaza clear.
            if abs(i) < 2 and abs(j) < 2 or (i, j) == (-2, -2):
                continue
            k = (i * 17 + j * 29 + i*j * 11) % 41
            x, y = i * 105 + 49, j * 102 + 51
            height = 12 + (k * 3 if (i + j) % 3 else k)
            blocks.box(x, y, 0, 40 + k/2, 37 + k/3, height, [STONE, STEEL, "B0C4CC"][k % 3])
            blocks.box(x, y, height, 18, 14, 4, SLATE)
    blocks.finish(group, "District | Illustrative massing")
    hills = Model()
    for radius, color in ((1800, "86ABAD"), (2400, "A5C2CB")):
        for i in range(64):
            a = tau * i / 64
            x, y = radius * cos(a), radius * sin(a)
            height = radius * (.086 + .033*sin(4*a) + .022*cos(7*a) + .015*sin(15*a))
            hills.tube((x, y, -5), (x, y, height), radius * .16, color, 8, radius * .025)
    hills.finish(group, "Horizon | Foothills")


def street(group):
    stop = Model()
    stop.box(-98, -76, 0, 14, 6, 3.5, JADE)
    stop.box(-98, -78, 3.5, 15, 6, .45, STEEL)
    stop.box(-98, -79.1, 2.5, 14.2, .35, .84, INK)
    stop.box(-98, -79.3, 2.45, 14, .08, .09, RED)
    for x in range(-105, -90, 3):
        stop.box(x, -79.2, 0, .16, .26, 2.43, MINT)
    stop.finish(group, "Station | Red line")
    sign = bpy.data.curves.new("Station name", "FONT")
    sign.body, sign.size, sign.align_x = "R03    /    TAIPEI 101", .72, "CENTER"
    sign.materials.append(paint(IVORY))
    text = link(group, "R03", sign)
    text.location, text.rotation_euler.x = (-98, -79.38, 2.7), pi/2

    cab = Model()
    for x in (-33, -15, -3, 10):
        cab.box(x, -86, .25, 4.6, 1.78, .68, GOLD)
        cab.box(x, -86, .93, 2.9, 1.72, .62, INK, .68)
        cab.box(x, -86, 1.55, .6, .34, .16, IVORY)
        cab.box(x, -86.9, .82, 3.7, .02, .06, IVORY)
        cab.box(x - 2.31, -86, .39, .05, .6, .17, IVORY)
        for dy in (-.62, .62):
            cab.box(x - 2.3, -86 + dy, .61, .06, .38, .22, IVORY)
        for dx in (-1.45, 1.45):
            cab.tube((x + dx, -87, .36), (x + dx, -85, .36), .35, INK, 18)
            cab.tube((x + dx, -87.01, .36), (x + dx, -85, .36), .22, STEEL, 18)
    cab.finish(group, "Traffic | Cabs")

    bikes = Model()
    for i in range(9):
        x, y = -11 + i*2.35, -79
        rear, front = (x - .58, y, .34), (x + .58, y, .34)
        crank, seat, head = (x, y, .32), (x - .21, y, .95), (x + .45, y, .87)
        for wheel in (rear, front):
            bikes.ring(wheel, (0, 1, 0), .32, .033, INK)
            for a in range(6):
                bikes.tube(wheel, (wheel[0] + .3*cos(a*pi/3), y, .34 + .3*sin(a*pi/3)), .009, STEEL)
        for p, q in ((rear, seat), (rear, crank), (seat, crank), (crank, head), (head, front)):
            bikes.tube(p, q, .045, GOLD)
        bikes.tube(head, (x + .4, y, 1.15), .032, SLATE)
        bikes.tube((x + .4, y - .3, 1.15), (x + .4, y + .3, 1.15), .035, INK)
        bikes.box(x - .21, y, .95, .28, .18, .08, INK)
        bikes.box(x + .68, y, .79, .23, .34, .24, STEEL, 1.3)
        bikes.box(x + .98, y, 0, .2, .29, 1.1, IVORY)
        bikes.box(x + .98, y, 1.1, .22, .3, .18, GOLD)
    bikes.finish(group, "Bike share | Docks")

    cafe = Model()
    cafe.box(21, -54, 0, 28, 5, 5, INK)
    for x in range(8, 35, 3):
        cafe.box(x, -56.6, .4, 2.76, .2, 3.4, JADE)
        cafe.box(x, -57, 3.34, 3, 3, .22, RED if x % 2 else IVORY)
    for x in range(11, 33, 4):
        cafe.tube((x, -60, 0), (x, -60, .82), .08, INK)
        cafe.tube((x, -60, .82), (x, -60, .91), .78, IVORY, 32)
        cafe.tube((x, -60, .91), (x, -60, 2.94), .04, INK)
        cafe.tube((x, -60, 2.5), (x, -60, 3.08), 1.63, GOLD, 8, .06)
        for dx in (-1, 1):
            cafe.box(x + dx, -60, .43, .48, .48, .09, RED)
            cafe.box(x + 1.2*dx, -60, 0, .07, .48, 1.04, RED)
            for dy in (-.2, .2):
                cafe.box(x + .8*dx, -60 + dy, 0, .06, .06, .43, RED)
            cafe.tube((x + .36*dx, -60, .91), (x + .36*dx, -60, 1.1), .08, IVORY, 12, .1)
    cafe.finish(group, "Plaza | Tables and parasols")

    avenue = Model()
    avenue.box(53, 43, 0, 37, 154, 29, JADE)
    for y in range(-34, 121, 5):
        avenue.box(71.6, y, 0, .8, .4, 29, MINT)
    for y in range(-42, 199, 13):
        avenue.tube((80, y, 0), (80, y, 6), .29, INK)
        avenue.tube((80, y, 3), (80, y, 7), 1.4, PINE, 8, 3.5)
        avenue.tube((80, y, 7), (80, y, 10), 3.5, PINE, 8, 1.4)
    avenue.finish(group, "Songzhi | Arcade and trees")


def reference_stage(group, shots):
    """A generic coordinate floor and an open aperture at each mid-shot target."""
    coords = list(zip(*(s[k] for s in shots for k in ("from", "to", "aim_from", "aim_to"))))
    x, y = [(max(v) + min(v)) / 2 for v in coords[:2]]
    span = max(max(v) - min(v) for v in coords)
    step = 10 ** round(log10(span / 12))
    radius = max(15, int(span / step) * 2)
    z = min(coords[2]) - step
    floor = Model()
    floor.box(x, y, z - step, 2*step*radius, 2*step*radius, step, STONE)
    for i in range(-radius, radius + 1):
        color = SLATE if i % 5 == 0 else STEEL
        floor.box(x + step*i, y, z, .02*step, 2*step*radius, .01*step, color)
        floor.box(x, y + step*i, z, 2*step*radius, .02*step, .01*step, color)
    floor.finish(group, f"Grid | {step:g} m")
    for index, shot in enumerate(shots, 1):
        pos = Vector(shot["from"]).lerp(Vector(shot["to"]), .5)
        aim = Vector(shot["aim_from"]).lerp(Vector(shot["aim_to"]), .5)
        size = (aim - pos).length * 2.5 / shot["lens"]
        marker = Model()
        marker.ring(aim, aim - pos, size, size * .07, JADE)
        marker.finish(group, f"Reference {index:02d} | Midpoint")


def animate(obj, path, values, start):
    """Write dense, linear F-curves in one pass per channel in Blender 4.5."""
    if not obj.animation_data:
        obj.animation_data_create()
        action = bpy.data.actions.new(obj.name + " | Bake")
        slot = action.slots.new(id_type="OBJECT", name=obj.name)
        action.layers.new("Bake").strips.new(type="KEYFRAME")
        obj.animation_data.action = action
        obj.animation_data.action_slot = slot
    action = obj.animation_data.action
    channels = action.layers[0].strips[0].channelbag(obj.animation_data.action_slot, ensure=True)
    for axis in range(len(values[0])):
        curve = channels.fcurves.new(path, index=axis)
        points = curve.keyframe_points
        points.add(len(values))
        points.foreach_set("co", [v for i, vec in enumerate(values) for v in (i+start, vec[axis])])
        for point in points:
            point.interpolation = "LINEAR"
        curve.update()


def add_camera(scene, cameras, guides, index, shot):
    name = f"{index:02d} | {shot['name']}"
    first = shot["start"] * scene.render.fps + 1
    count = shot["end"] * scene.render.fps - first + 1
    a, b, c, d = [Vector(shot[k]) for k in ("from", "to", "aim_from", "aim_to")]
    lens = bpy.data.cameras.new(name)
    lens.sensor_fit, lens.sensor_width, lens.lens = "HORIZONTAL", 36, shot["lens"]
    distance = closest_target(shot)
    lens.clip_start = min(.12, distance / 12)
    lens.clip_end = max(18000, 4 * (c-a).length, 4 * (d-b).length)
    lens.display_size = min(8, .055 * distance)
    lens.passepartout_alpha = 1
    camera = link(cameras, name, lens)
    camera.rotation_mode = "QUATERNION"
    for key in ("name", "name_zh", "note", "note_zh"):
        if key in shot:
            camera[key] = shot[key]
    marker = scene.timeline_markers.new(name, frame=first)
    marker.camera = camera
    if index == 1:
        scene.camera = camera

    aim = link(guides, "Aim " + name, None)
    aim.empty_display_type = "SPHERE"
    aim.empty_display_size = min(5, .02 * distance)
    aim.show_in_front = aim.hide_render = True
    lens.dof.focus_object = aim
    # Edges only. Toggle viewport overlays to see the paths in any workspace.
    route = bpy.data.meshes.new("Path " + name)
    route.from_pydata([a, b, c, d], [(0, 1), (2, 3), (0, 2), (1, 3)], [])
    path = link(guides, route.name, route)
    path.show_in_front = path.hide_render = True
    path.display_type = "WIRE"

    positions, targets, rotations = [], [], []
    for i in range(count):
        t = i / (count - 1)
        t = .64*t + .36*t*t*(3 - 2*t)
        pos, target = a.lerp(b, t), c.lerp(d, t)
        rotation = (target - pos).to_track_quat("-Z", "Y")
        if rotations and rotation.dot(rotations[-1]) < 0:
            rotation.negate()
        positions.append(pos)
        targets.append(target)
        rotations.append(rotation)
    animate(camera, "location", positions, first)
    animate(camera, "rotation_quaternion", rotations, first)
    animate(aim, "location", targets, first)


def style(shading):
    shading.light = "STUDIO"
    shading.studio_light = "paint.sl"
    shading.color_type = "MATERIAL"
    shading.show_cavity = True
    shading.cavity_type = "BOTH"
    shading.show_specular_highlight = False
    shading.background_type = "WORLD"


def build(plan):
    scene = bpy.data.scenes.new("viewpoints-shot | " + plan["title"])
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.frame_start, scene.frame_end = 1, plan["seconds"] * plan["fps"]
    scene.render.fps = plan["fps"]
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.world = bpy.data.worlds.new("Daylight")
    scene.world.color = rgb("B8D9F3")
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = "//frames/viewpoints-shot_"
    scene.render.use_overwrite = False
    style(scene.display.shading)

    cameras = collection(scene, "01 | Cameras")
    guides = collection(scene, "02 | Paths and focus")
    guides.hide_render = True
    for index, shot in enumerate(plan["shots"], 1):
        add_camera(scene, cameras, guides, index, shot)

    if plan["title"] == "Taipei 101":
        tower(collection(scene, "03 | Taipei 101"))
        gallery(collection(scene, "04 | Damper gallery"))
        city(collection(scene, "05 | District"))
        street(collection(scene, "06 | Street"))
    else:
        reference_stage(collection(scene, "03 | Generic reference stage"), plan["shots"])

    scene.frame_set(1)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.clip_end = 500000
            view.camera = scene.camera
            view.region_3d.view_perspective = "CAMERA"
            view.overlay.show_overlays = False
            style(view.shading)
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    output = args.out.absolute()
    if output.suffix.lower() != ".blend":
        raise ValueError("--out must name a new .blend file")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Choose a new file. Already exists: {output}")
    plan = load_plan(args.plan)
    scene = build(plan)
    # Save a private copy first. Exclusive creation protects an output that
    # may have appeared during the build, including through a symlink.
    with TemporaryDirectory(dir=output.parent) as folder:
        temp = Path(folder) / "rehearsal.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(temp), copy=True, relative_remap=False)
        with temp.open("rb") as src, output.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    print(f"viewpoints-shot | {len(scene.timeline_markers)} cameras | {scene.frame_end} frames | {output}")


if __name__ == "__main__":
    main()
