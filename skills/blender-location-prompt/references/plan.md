# viewpoints-shot camera plan · version 1

Deliver one UTF-8 file named `shotplan.json`, at most 1 MiB. If a file cannot be attached, return the raw JSON object without fences or commentary. Use only the keys below. Keep any separately requested brief outside the JSON.

## Stage the route

Choose one origin the crew can find again, such as the centre of a drain at floor level. Pick a positive X direction along a visible edge and keep a right-handed coordinate system with Z up. State the origin and orientation in the first note when useful. Use local metres. For a real site, mark estimated blocking and any uncertainty in the notes. Keep evidence links in the brief if one was requested.

Position the camera and its moving point of interest separately. For a rough framing check, multiply the distance to the target by `36 / lens` to get the frame width there in metres. Check the space swept by the move, including the midpoint. A straight segment through a corner needs a cut or a new route.

## File rules

| Field | Required value |
| --- | --- |
| `version` | Integer `1` |
| `title` | Location or film title |
| `fps`, `seconds` | Integers from 1 to 120 and 1 to 600 respectively |
| `shots` | Array of 1 to 100 shots in playback order |
| Each shot's `name`, `note` | Shot title and a short direction describing what changes on screen |
| `start`, `end` | Whole seconds. Include the start and exclude the end. Begin at 0, join every cut exactly, finish at `seconds`. Each shot must last at least two frames. |
| `lens` | One number from 8 to 400 mm, with a 36 mm horizontal sensor and 16:9 frame |
| `from`, `to` | First and last camera positions |
| `aim_from`, `aim_to` | First and last target positions in the same space, expressed as points |

Write required text in the requested language. For bilingual plans use English in the base fields and add `title_zh` on the plan and `name_zh`, `note_zh` on shots for Chinese. Only these translations are optional. Omit absent translations. Every string must be nonblank, on one line and at most 400 characters, with no control characters.

Each position is an array of three finite numbers `[x, y, z]`, each between −100000 and 100000. Camera and target interpolate linearly. Their separation must stay at least 0.01 m throughout the move. To test the closest approach, set `a = aim_from − from` and `b = (aim_to − to) − a`. Use `t = clamp(−dot(a,b) / dot(b,b), 0, 1)`, or 0 if `b` is zero. Check the length of `a + t*b`.

Blender frames run from `start * fps + 1` through `end * fps` inclusive. If a requested setting cannot be represented in version 1, flag the conflict before changing it.

## Worked example

This fictional fish market runs for 12 seconds. The first cut lands on frame 121. The close-up frames roughly 32 cm across, enough to see water bridge the joint between two tiles.

```json
{
  "version": 1,
  "title": "Last rinse at the fish market",
  "title_zh": "魚市收攤，最後一道水",
  "fps": 24,
  "seconds": 12,
  "shots": [
    {
      "name": "The empty aisle",
      "name_zh": "空走道",
      "start": 0,
      "end": 5,
      "lens": 28,
      "from": [-1.4, -6, 1.5],
      "to": [-0.2, -3, 1.25],
      "aim_from": [0, 0.1, 0.4],
      "aim_to": [0, 0, 0.2],
      "note": "Fictional set. Floor drain at the origin, +Y down the aisle. Pass a stack of blue crates as the hose clicks off.",
      "note_zh": "虛構場景。排水孔中心為原點，沿走道往前是 +Y。鏡頭掠過藍色魚箱，水閥喀一聲關上。"
    },
    {
      "name": "The broken glaze",
      "name_zh": "缺了一角的釉面",
      "start": 5,
      "end": 9,
      "lens": 65,
      "from": [-0.18, -0.55, 0.21],
      "to": [0.14, -0.55, 0.21],
      "aim_from": [-0.06, -0.06, 0.01],
      "aim_to": [0, 0, 0.01],
      "note": "Slide right. The chipped tile catches the last thread of water before it breaks over the drain.",
      "note_zh": "往右橫移。最後一線水在磁磚缺角處停了一下，流到排水孔邊才斷開。"
    },
    {
      "name": "Across the drain",
      "name_zh": "從排水孔另一側回望",
      "start": 9,
      "end": 12,
      "lens": 35,
      "from": [1.6, 1.4, 0.35],
      "to": [1.6, 2.25, 0.6],
      "aim_from": [0, 0, 0.08],
      "aim_to": [-0.3, -2.5, 0.8],
      "note": "Cut to the reverse angle. Rise until the blue crates reappear, reflected in the wet aisle.",
      "note_zh": "切到反向機位。鏡頭慢慢升高，濕亮的走道上又映出那疊藍色魚箱。"
    }
  ]
}
```

Parse the result and check the duration, framing and aim separation before delivery. If the viewpoints-shot repository is available, run `python tools/shotplan.py shotplan.json` from its root with the actual path to the file. The browser preview in `index.html` also accepts the plan. A valid plan still needs a collision and sightline check against the model.
