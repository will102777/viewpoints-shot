"""Validate a viewpoints-shot plan and optionally export a spreadsheet-safe camera sheet."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

PLAN_KEYS = {"version", "title", "fps", "seconds", "shots"}
SHOT_KEYS = {"name", "start", "end", "lens", "from", "to", "aim_from", "aim_to", "note"}
VECTORS = ("from", "to", "aim_from", "aim_to")
MAX_BYTES = 1_048_576


def require(ok, message):
    if not ok:
        raise ValueError(message)


def keys(obj, required, optional, where):
    require(isinstance(obj, dict), f"{where}: expected an object")
    missing = required - obj.keys()
    extra = obj.keys() - required - optional
    require(not missing, f"{where}: missing {', '.join(sorted(missing))}")
    require(not extra, f"{where}: unknown fields {', '.join(sorted(extra))}")


def string(field, value):
    require(isinstance(value, str) and value.strip() and len(value) <= 400
            and not any(ord(c) < 32 or c in "\x7f\x85\u2028\u2029" or
                        0xD800 <= ord(c) <= 0xDFFF for c in value),
            f"{field}: expected 1–400 characters on one line")


def number(value, lo, hi):
    return type(value) in (int, float) and lo <= value <= hi and math.isfinite(value)


def closest_target(shot):
    """Minimise the distance to the target over the whole motion, including between frames."""
    a = [x - y for x, y in zip(shot["aim_from"], shot["from"])]
    b = [x - y for x, y in zip(shot["aim_to"], shot["to"])]
    delta = [y - x for x, y in zip(a, b)]
    length_sq = sum(x * x for x in delta)
    t = -sum(x * y for x, y in zip(a, delta)) / length_sq if length_sq else 0
    t = max(0, min(1, t))
    return math.sqrt(sum((x + t * y) ** 2 for x, y in zip(a, delta)))


def validate(plan):
    keys(plan, PLAN_KEYS, {"title_zh"}, "plan")
    for key in ("title", "title_zh"):
        if key in plan:
            string(key, plan[key])
    for key, maximum in (("version", 1), ("fps", 120), ("seconds", 600)):
        require(type(plan[key]) is int and 1 <= plan[key] <= maximum,
                f"{key}: expected an integer from 1 to {maximum}")
    shots = plan["shots"]
    require(isinstance(shots, list) and 1 <= len(shots) <= 100, "expected 1–100 shots")
    cursor = 0
    for i, shot in enumerate(shots, 1):
        label = f"shot {i}"
        keys(shot, SHOT_KEYS, {"name_zh", "note_zh"}, label)
        for key in ("name", "name_zh", "note", "note_zh"):
            if key in shot:
                string(f"{label}.{key}", shot[key])
        start, end = shot["start"], shot["end"]
        require(type(start) is int and type(end) is int and start == cursor
                and start < end <= plan["seconds"],
                f"{label}: start at {cursor}s, end later within the runtime, whole seconds only")
        require((end - start) * plan["fps"] >= 2, f"{label}: requires at least two frames")
        require(number(shot["lens"], 8, 400), f"{label}: lens must be 8–400 mm")
        for key in VECTORS:
            point = shot[key]
            require(isinstance(point, list) and len(point) == 3 and
                    all(number(x, -100000, 100000) for x in point),
                    f"{label}.{key}: expected [x, y, z] in metres within ±100000")
        require(closest_target(shot) >= 0.01 - 1e-10, f"{label}: camera meets its target during the move")
        cursor = end
    require(cursor == plan["seconds"], f"last cut is at {cursor}s, expected {plan['seconds']}s")
    return plan


def load_plan(path):
    with Path(path).open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    require(len(data) <= MAX_BYTES, "plan exceeds 1 MiB")
    try:
        return validate(json.loads(data.decode("utf-8-sig")))
    except RecursionError as exc:
        raise ValueError("plan is nested too deeply") from exc


def safe_cell(text):
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def export_csv(plan, path):
    fps = plan["fps"]
    with Path(path).open("x", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["shot", "name", "start_s", "end_s", "first_frame", "last_frame",
                         "lens_mm", *VECTORS, "note"])
        for index, s in enumerate(plan["shots"], 1):
            writer.writerow([index, safe_cell(s["name"]), s["start"], s["end"],
                             1 + s["start"] * fps, s["end"] * fps, s["lens"],
                             *(json.dumps(s[key]) for key in VECTORS), safe_cell(s["note"])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--csv", type=Path, metavar="NEW_FILE")
    args = parser.parse_args()
    try:
        plan = load_plan(args.plan)
        if args.csv:
            export_csv(plan, args.csv)
    except (OSError, ValueError) as e:
        parser.exit(2, f"viewpoints-shot: {e}\n")
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    print(f"{plan['title']} | {len(plan['shots'])} shots | {plan['seconds']}s "
          f"at {plan['fps']} fps | frames 1–{plan['seconds'] * plan['fps']}")


if __name__ == "__main__":
    main()
