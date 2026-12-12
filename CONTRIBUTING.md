# Contribute a walk

A good first contribution is one camera move in a place you know well. Pick a foreground edge, the thing it hides and the small change that brings it into view. An empty arcade at opening time works as well as a landmark.

## Submit a location

1. Copy [an example](examples/zhengbin.json) to `examples/your-place.json`. Keep your coordinates local in metres. Use a stable origin you can explain to another artist. [Read the plan format](skills/blender-location-prompt/references/plan.md).
2. Describe the origin, the route and one way to test the illusion from the other side. Cite primary references in [the location notes](docs/locations.md). Keep staged details and measured dimensions distinct. Avoid personal addresses and private data.
3. Run the plan through the validator, then import it in `index.html`. Check that each foreground reveal works in Blender once you supply the set. State what you actually tested. New plans can ship as files without entering the default menu.
4. Open a pull request. Include the runtime, frame rate and one unresolved question about the place. English and Traditional Chinese are both welcome.

## Work on the tools

Use Python 3.10+ and Node.js 22+. The validator and the browser app have no third-party runtime dependencies. Run these commands from the repository root.

```sh
python -m unittest discover -s tests
node --test tests/plan.test.cjs
node --check web/app.js
python tools/bundle.py --check
```

After changing a bundled example, run `python tools/bundle.py` to regenerate the offline data in `web/examples.js`. Check that imports reject malformed plans without losing the current walk. The Python and browser validators must agree about fields, cut coverage and camera clearance. Use whole numbers for integer fields. JavaScript reads 24 and 24.0 as the same number, while the Python reader requires an integer literal.

For Blender changes follow the [rehearsal guide](docs/blender.md). After building a clean scene, run this optional check from the root.

```sh
blender -b walk.blend --python-exit-code 1 -P tests/check_scene.py -- examples/taipei.json
```

Submit material you can license under the [code](LICENSE) or [media](media/README.md) terms. Leave out third-party music, reference photos, private paths and cache files.

## 中文投稿

找一段你熟悉的路線，寫出鏡頭移動時近景如何讓出後方的主角。複製範例 JSON，註明座標原點、查證來源及推估部分，提供一個反方向的驗收方法。先在網頁匯入並執行上方測試，再用 PR 交代已檢查的項目。請確認素材可以依本專案的授權分享。
