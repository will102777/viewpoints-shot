"""Reopen a built scene and check every camera pose inside Blender."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def check(scene, plan):
    fps = plan["fps"]
    assert len(scene.timeline_markers) == len(plan["shots"])
    assert scene.frame_start == 1
    assert scene.frame_end == fps * plan["seconds"]
    assert scene.render.fps == fps
    for index, shot in enumerate(plan["shots"], 1):
        first = shot["start"] * fps + 1
        last = shot["end"] * fps
        start, end, t0, t1 = [Vector(shot[k]) for k in ("from", "to", "aim_from", "aim_to")]
        for f in range(first, last + 1):
            scene.frame_set(f)
            cam = scene.camera
            assert cam.name.startswith(f"{index:02d} | "), (f, index, cam)
            assert abs(cam.data.lens - shot["lens"]) < 0.0001, f
            u = (f - first) / (last - first)
            u = 0.64 * u + 0.36 * u * u * (3 - 2 * u)
            expected, aim = start.lerp(end, u), t0.lerp(t1, u)
            assert (cam.location - expected).length < 0.0001, f
            assert (cam.data.dof.focus_object.location - aim).length < 0.0001, f
            actual = cam.rotation_quaternion @ Vector((0, 0, -1))
            assert (actual - (aim - expected).normalized()).length < 0.0001, f
    print(f"Verified {len(plan['shots'])} shots, {scene.frame_end} frames")


if __name__ == "__main__":
    path = Path(sys.argv[sys.argv.index("--") + 1])
    check(bpy.context.scene, json.loads(path.read_text(encoding="utf-8-sig")))
