# Rehearse in Blender · 在 Blender 試鏡

Use **Blender 4.5 LTS** with the repository downloaded. Run this from its root directory. Replace `blender` with the executable path if needed. The builder uses Blender's bundled Python, the [shared validator](../tools/shotplan.py) and built-in materials. Once saved, the file plays without the repository.

下載整份專案，在專案根目錄用 **Blender 4.5 LTS** 執行下列指令。若找不到 `blender`，請改用執行檔路徑。腳本會先驗證分鏡資料。存好後，單獨開啟 `.blend` 就能播放。

```sh
blender -b --factory-startup --python-exit-code 1 -P blender/build.py -- examples/taipei.json --out taipei.blend
```

Choose a new `.blend` name in an existing directory for every build. The script refuses to overwrite an existing file. Keep the `--` before the JSON path.

每次都要在已存在的資料夾指定新檔名，腳本會拒絕覆寫舊檔。請保留 JSON 路徑前的 `--`。

## Watch the cuts · 檢查切鏡

1. Open `taipei.blend` in the **viewpoints-shot | Taipei 101** scene. The Layout workspace starts in camera view. Press **Space** to play or drag the timeline. Scrub frames **144 → 145** for the switch from skyline to station. Jump to **937** for the damper.
2. Press **Numpad 0** to leave camera view and **Shift Alt Z** to show overlays. Select a `Path` in **02 | Paths and focus** and press **Numpad .** to frame it. The wire edges join both camera positions to their targets. The small sphere tracks the aim. Toggle overlays off for playback. Guides are excluded from renders.
3. Select a camera in **01 | Cameras**. Its custom properties include the original notes. Camera markers make the cuts. The camera and focus object have keys on every frame. Rotation is baked, so moving an aim object alone will not reorient the camera. For broad edits, adjust the JSON and rebuild with a fresh name.

1. 開啟 `taipei.blend`，選擇 **viewpoints-shot | Taipei 101** 場景。在 Layout 工作區按**空白鍵**播放或拖曳時間軸。從第 **144 格**跨到 **145 格**會切到捷運站。第 **937 格**進入阻尼球展間。
2. 按**數字鍵盤 0** 離開攝影機視角，按 **Shift Alt Z** 顯示疊加資訊。在 **02 | Paths and focus** 選一個 `Path`，按**數字鍵盤小數點**將路徑置中。線段連接機位與起訖瞄準點，小球顯示當前焦點。播放前再關閉疊加資訊。算圖時輔助線會自動隱藏。
3. 在 **01 | Cameras** 選取攝影機，自訂屬性中有原始筆記。時間軸標記負責切鏡。機位、轉向和焦點都已逐格寫入關鍵影格，單獨移動焦點不會改變鏡頭朝向。大幅修改時可調整 JSON，再另存一份新場景。

## What the scene contains · 場景內容

The exact plan title `Taipei 101` selects a stylized tower, station, crossing, bikes, café and damper gallery. The geometry is a staging approximation. Workbench uses daylight throughout the sequence. Replace these collections to add your own architecture, lighting or motion.

標題完全符合 `Taipei 101` 才會建立八節塔身、捷運站、斑馬線、單車、咖啡座與阻尼球展間。這些模型供試鏡估算空間，全片採用 Workbench 日光預覽。可自行替換建築、燈光與動態物件。

All other titles produce **03 | Generic reference stage**. The grid object's name shows the spacing in metres. A teal ring marks each shot's midpoint aim. Add scenery using the [location notes](locations.md), then hide or remove the reference collection.

其他標題會建立 **03 | Generic reference stage**。格線物件的名稱會標出每格公尺數，綠色圓環放在每鏡的中段瞄準點。請參照[三地運鏡筆記](locations.md)加入自己的模型，再隱藏或刪除參考場景。

## Render a still · 試算一格

```sh
blender -b taipei.blend -f 937
```

The default PNG is `frames/viewpoints-shot_0937.png` beside the blend file. Workbench rendering needs a supported graphics context. Camera motion uses metres, Z up, 36 mm horizontal film width and 1920 × 1080 pixels. Each shot starts at `start × fps + 1` and ends at `end × fps`. With normalized frame index `t` from 0 to 1, both position and aim use `0.64t + 0.36t²(3 − 2t)`.

預設 PNG 存在專案檔旁的 `frames/viewpoints-shot_0937.png`。Workbench 算圖需要支援的圖形環境。場景以公尺為單位，Z 軸向上，感光元件橫幅 36 mm，畫面 1920 × 1080。每鏡從第 `start × fps + 1` 格到第 `end × fps` 格，機位與瞄準點使用相同的緩動曲線。
