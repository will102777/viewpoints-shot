"""Run from the viewpoints-shot root with python -m unittest discover -s tests."""

import codecs
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import shotplan
sys.path.pop(0)


def shot(start, end):
    return {
        "name": "Pier", "start": start, "end": end, "lens": 35.5,
        "from": [0, 0, 1.5], "to": [2, 0, 1.5],
        "aim_from": [0, 5, 1.5], "aim_to": [2, 5, 1.5],
        "note": "Follow the waterline.",
    }


def plan(seconds=3, fps=24):
    return {
        "version": 1, "title": "Harbour", "fps": fps,
        "seconds": seconds, "shots": [shot(0, seconds)],
    }


class PlanTests(unittest.TestCase):
    def test_required_and_unknown_keys(self):
        for scope in ("plan", "shot"):
            fields = plan() if scope == "plan" else shot(0, 3)
            for key in [*fields, "typo"]:
                with self.subTest(scope=scope, key=key):
                    p = plan()
                    obj = p if scope == "plan" else p["shots"][0]
                    if key in obj:
                        del obj[key]
                    else:
                        obj[key] = "unexpected"
                    with self.assertRaises(ValueError):
                        shotplan.validate(p)

    def test_object_and_array_shapes(self):
        for value in (None, [], "plan", {**plan(), "shots": [None]},
                      {**plan(), "shots": {}}, {**plan(), "shots": []}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                shotplan.validate(value)

    def test_numeric_limits_are_inclusive(self):
        for seconds, fps, lens in [(1, 2, 8), (2, 1, 35.5), (600, 120, 400)]:
            with self.subTest(seconds=seconds, fps=fps, lens=lens):
                p = plan(seconds, fps)
                p["shots"][0].update(lens=lens, to=[100000, -100000, 0])
                shotplan.validate(p)

    def test_invalid_numbers_and_types(self):
        bad = {
            "version": [True, 1.0, 0, 2, "1"],
            "seconds": [True, 3.0, 0, 601],
            "fps": [True, 24.0, 0, 121, "24"],
            "start": [False, 0.0, -1, 1],
            "end": [True, 3.0, 0, 4],
            "lens": [True, "35", 7.99, 400.01, float("inf"), float("nan")],
        }
        for field, values in bad.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    p = plan()
                    if field == "seconds":
                        # Avoid an unrelated runtime mismatch hiding a bad duration.
                        p["shots"][0]["end"] = int(value)
                    obj = p if field in p else p["shots"][0]
                    obj[field] = value
                    with self.assertRaises(ValueError):
                        shotplan.validate(p)

    def test_text_and_optional_translations(self):
        p = plan()
        p["title_zh"] = "港" * 400
        p["shots"][0].update(name_zh="碼頭", note_zh="沿著水線往前移動。")
        shotplan.validate(p)
        for field in ("title", "title_zh", "name", "name_zh", "note", "note_zh"):
            for bad in (None, "", "  ", "a\nb", "x\t", "a\u2028b", "\ud800", "港" * 401):
                with self.subTest(field=field, value=repr(bad)[:12]):
                    p = plan()
                    obj = p if field.startswith("title") else p["shots"][0]
                    obj[field] = bad
                    with self.assertRaises(ValueError):
                        shotplan.validate(p)

    def test_vectors_are_three_finite_coordinates_in_range(self):
        for field in ("from", "to", "aim_from", "aim_to"):
            for bad in (None, "123", [0, 0], [0] * 4, [True, 0, 1], [0, "1", 2],
                        [0, 0, -100001], [100001, 0, 0], [0, float("nan"), 0],
                        [0, 0, float("inf")]):
                with self.subTest(field=field, value=bad):
                    p = plan()
                    p["shots"][0][field] = bad
                    with self.assertRaises(ValueError):
                        shotplan.validate(p)

    def test_shot_count_with_an_otherwise_valid_timeline(self):
        for count in (100, 101):
            p = plan(count)
            p["shots"] = [shot(i, i + 1) for i in range(count)]
            if count == 100:
                shotplan.validate(p)
            else:
                with self.assertRaises(ValueError):
                    shotplan.validate(p)

    def test_cuts_must_cover_the_runtime_once(self):
        for cuts in [[(0, 1), (2, 3)], [(0, 2), (1, 3)], [(0, 2)],
                     [(0, 2), (2, 2), (2, 3)], [(0, 2), (2, 1), (1, 3)]]:
            with self.subTest(cuts=cuts):
                p = plan()
                p["shots"] = [shot(a, b) for a, b in cuts]
                with self.assertRaises(ValueError):
                    shotplan.validate(p)

    def test_each_shot_needs_at_least_two_frames(self):
        p = plan(seconds=3, fps=1)
        p["shots"] = [shot(0, 2), shot(2, 3)]
        with self.assertRaises(ValueError):
            shotplan.validate(p)
        p["fps"] = 2
        shotplan.validate(p)


class CameraTests(unittest.TestCase):
    def test_constant_direction_and_clamped_closest_point(self):
        # An intersection outside the shot interval must not disqualify a move.
        for start, end, distance in [(5, 5, 5), (1, 3, 1), (4, 2, 2)]:
            with self.subTest(start=start, end=end):
                p = plan()
                s = p["shots"][0]
                s.update(aim_from=[0, start, 1.5], aim_to=[2, end, 1.5])
                self.assertAlmostEqual(shotplan.closest_target(s), distance)
                shotplan.validate(p)

    def test_camera_and_target_meet_at_either_endpoint(self):
        for key in ("from", "to"):
            with self.subTest(key=key):
                p = plan()
                s = p["shots"][0]
                s["aim_" + key] = s[key]
                with self.assertRaises(ValueError):
                    shotplan.validate(p)

    def test_between_frame_crossing_and_near_miss(self):
        # Only two frames. Both endpoints and the midpoint look safe.
        # The relative X distance changes from +1 to -3, crossing at t = 1/4.
        for separation in (0, 0.00999, 0.01, 0.02):
            with self.subTest(separation=separation):
                p = plan(seconds=1, fps=2)
                s = p["shots"][0]
                s.update(aim_from=[1, separation, 1.5], aim_to=[-1, separation, 1.5])
                self.assertAlmostEqual(shotplan.closest_target(s), separation)
                if separation < 0.01:
                    with self.assertRaises(ValueError):
                        shotplan.validate(p)
                else:
                    shotplan.validate(p)

    def test_one_centimetre_threshold_survives_translation(self):
        for x in (0, 5, 99999):
            with self.subTest(x=x):
                p = plan()
                s = p["shots"][0]
                s["from"] = s["to"] = [x, 0, 0]
                s["aim_from"] = s["aim_to"] = [x + 0.01, 0, 0]
                shotplan.validate(p)


class FileTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "plan.json"
        self.sheet = Path(tmp.name) / "shots.csv"

    def read_csv(self, path=None):
        with (path or self.sheet).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))

    def test_bundled_examples_have_gapless_one_based_frame_numbers(self):
        examples = sorted((ROOT / "examples").glob("*.json"))
        expected = {"jiufen", "taipei", "yehliu", "zhengbin"}
        self.assertTrue(expected.issubset({path.stem for path in examples}))
        for path in examples:
            with self.subTest(example=path.name):
                p = shotplan.load_plan(path)
                sheet = self.sheet.with_name(path.stem + ".csv")
                shotplan.export_csv(p, sheet)
                rows = self.read_csv(sheet)
                self.assertEqual(len(rows), len(p["shots"]))
                cursor = 1
                for i, (row, s) in enumerate(zip(rows, p["shots"]), 1):
                    self.assertEqual(int(row["shot"]), i)
                    self.assertEqual(int(row["start_s"]), s["start"])
                    self.assertEqual(int(row["end_s"]), s["end"])
                    self.assertEqual(int(row["first_frame"]), cursor)
                    cursor += (s["end"] - s["start"]) * p["fps"]
                    self.assertEqual(int(row["last_frame"]), cursor - 1)
                self.assertEqual(cursor - 1, p["seconds"] * p["fps"])

    def test_skill_example_is_importable(self):
        guide = ROOT / "skills" / "blender-location-prompt" / "references" / "plan.md"
        blocks = re.findall(r"```json\s*(.*?)```", guide.read_text(encoding="utf-8"), re.S)
        self.assertTrue(blocks)
        for block in blocks:
            self.source.write_text(block, encoding="utf-8")
            shotplan.load_plan(self.source)

    def test_utf8_with_bom_and_byte_limit(self):
        p = plan()
        p["title"] = "基隆"
        data = json.dumps(p, ensure_ascii=False).encode("utf-8-sig")
        self.source.write_bytes(data.ljust(1_048_576))
        self.assertEqual(shotplan.load_plan(self.source), p)
        self.source.write_bytes(data.ljust(1_048_577))
        with self.assertRaises(ValueError):
            shotplan.load_plan(self.source)

    def test_invalid_input_files(self):
        for data in (b"\xff", b"{", b"null", b"[" * 5000 + b"]" * 5000):
            with self.subTest(prefix=data[:4]):
                self.source.write_bytes(data)
                with self.assertRaises(ValueError):
                    shotplan.load_plan(self.source)

    def test_csv_preserves_vectors_and_quotes_formula_like_text(self):
        p = plan(seconds=4)
        p["shots"] = [shot(i, i + 1) for i in range(4)]
        for prefix, s in zip("=+-@", p["shots"]):
            s.update(name=prefix + "1", note="  " + prefix + '港邊, "水線"')
        shotplan.export_csv(shotplan.validate(p), self.sheet)
        self.assertTrue(self.sheet.read_bytes().startswith(codecs.BOM_UTF8))
        rows = self.read_csv()
        self.assertEqual(len(rows), 4)
        for row, s in zip(rows, p["shots"]):
            self.assertEqual(row["name"], "'" + s["name"])
            self.assertEqual(row["note"], "'" + s["note"])
            self.assertEqual(float(row["lens_mm"]), s["lens"])
            for field in ("from", "to", "aim_from", "aim_to"):
                self.assertEqual(json.loads(row[field]), s[field])

    def run_cli(self, encoding="utf-8"):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "tools" / "shotplan.py"),
             str(self.source), "--csv", str(self.sheet)],
            env={**os.environ, "PYTHONIOENCODING": encoding},
            capture_output=True, encoding=encoding, timeout=15,
        )

    def test_cli_exports_unicode_even_with_legacy_stdout_encoding(self):
        p = plan()
        p["title"] = "正濱漁港"
        p["shots"][0]["name"] = "纜繩"
        self.source.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
        result = self.run_cli(encoding="cp1252")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("72", result.stdout)
        self.assertEqual(self.read_csv()[0]["name"], "纜繩")

    def test_cli_writes_only_new_files_and_only_after_validation(self):
        self.source.write_text("{}", encoding="utf-8")
        self.assertEqual(self.run_cli().returncode, 2)
        self.assertFalse(self.sheet.exists())
        self.source.write_text(json.dumps(plan()), encoding="utf-8")
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_csv()[0]["name"], "Pier")
        self.sheet.write_bytes(b"keep this")
        self.assertEqual(self.run_cli().returncode, 2)
        self.assertEqual(self.sheet.read_bytes(), b"keep this")


if __name__ == "__main__":
    unittest.main()
