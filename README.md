# viewpoints-shot

**Turn a place name into a Blender camera plan.** Rehearse the cuts before you build the set.

[**Try the live demo**](https://will102777.github.io/viewpoints-shot/) · [繁體中文](README.zh-TW.md) · [Download ZIP](https://github.com/will102777/viewpoints-shot/archive/refs/heads/main.zip) · [Get the Blender scene](https://raw.githubusercontent.com/will102777/viewpoints-shot/main/examples/taipei.blend) · [Agent skill](skills/blender-location-prompt/SKILL.md)

[![Two matched views of Taipei 101 and its mass damper. The left half shows the generated Blender layout. The right half shows the finished reference film.](media/reel.gif)](https://will102777.github.io/viewpoints-shot/?shot=8)

*The same moves, side by side.* Left is the editable scene in this repo. Right is a separate, fully dressed production made in Blender. The comparison runs faster than real time. Both full-length previews are in the planner.

## Try the cut at 00:39

1. [Open the planner at frame 937](https://will102777.github.io/viewpoints-shot/?shot=8) in your browser. To work offline, download the ZIP, unpack it and open **[index.html](index.html)**. No sign-up or API key required.
2. With **The pendulum** selected in the filmstrip, try all three views. Select **Render → Layout → Path**. The cut stays on frame **937** as you go from the finished shot to the geometry and then the camera move.
3. Open **[examples/taipei.blend](examples/taipei.blend)** in Blender 4.5 LTS. Press Space or jump to frame 937. The camera is already on the timeline. Try changing the lens from 18.6 mm to 35 mm and see which cables leave the frame.

The browser previews are silent, 960 × 540 and 24 fps. The project includes a simplified Taipei set. The detailed production set is separate.

## Make a walk through your own city

**No special setup.** Choose **New location**, type a place, and select a written **Creative brief** or a **Camera plan**. Copy the generated instructions into your preferred AI assistant. For a plan, paste the JSON reply into **Import**. Scrub the path and export JSON for Blender or CSV for a crew. You can also edit an example by hand. The planner never sends your location or calls a model.

**Using an agent skill.** Copy the entire [blender-location-prompt](skills/blender-location-prompt) folder to your agent’s skills directory. For a project in [Codex](https://developers.openai.com/codex/skills/), use `.agents/skills/blender-location-prompt/`. Start a new session in that project and try either request.

```text
$blender-location-prompt Bologna, the market just before the shutters go up.
$blender-location-prompt Jiufen at blue hour. Return a 30-second viewpoints-shot JSON plan.
```

The first request gives you a shootable brief with a local detail and a shot to test it. The second gives you camera coordinates and cuts. Check the suggested geometry against real references before using it.

## Build a Blender timeline

From the unzipped repository, run this command with **Blender 4.5 LTS** on your path. Replace the JSON path with your own plan for a different walk. Pick a new output filename each time.

```sh
blender -b --factory-startup --python-exit-code 1 -P blender/build.py -- examples/taipei.json --out walk.blend
```

You'll get an editable camera for each shot, focal targets, motion paths and timeline markers. Other locations start with a scaled reference grid. Add geometry and materials in Blender. [See the Blender guide](docs/blender.md).

For a timing check or a camera sheet, Python 3.10+ is enough. No pip packages are required.

```sh
python tools/shotplan.py examples/jiufen.json --csv jiufen.csv
```

The [plan format](skills/blender-location-prompt/references/plan.md) uses local metres with Z up. Each cut has two camera positions, two aim points and a focal length. The validator checks every cut, including whether the camera passes through its own target **between** frames. It cannot detect a wall on your set.

## Four ways to reveal a place

| Plan | Shots | Duration | Try this |
| --- | ---: | ---: | --- |
| [Taipei 101](examples/taipei.json) | 10 | 60 s | Move past the suspension cables to expose a steel seam. |
| [Jiufen Old Street](examples/jiufen.json) | 8 | 60 s | Let the stairway open into the cross street. |
| [Zhengbin Fishing Harbor](examples/zhengbin.json) | 5 | 30 s | Follow a line from a mooring post to a moving hull. |
| [Yehliu Geopark](examples/yehliu.json) | 6 | 60 s | Find the Queen’s Head silhouette, then walk past it. |

[Explore the location notes and sources](docs/locations.md) · [See the shot planner](media/planner.jpg)

## Bring a place you know

Pick a move a local would recognise. Write down the object that passes the lens, what it reveals and how to check the reverse angle. [Contribute a plan](CONTRIBUTING.md) or [suggest a location](https://github.com/will102777/viewpoints-shot/issues/new?template=location.yml).

Code, skill and plans are under [MIT](LICENSE). The supplied render media and demo scene are available under [CC BY 4.0](media/README.md). Both allow changes.
