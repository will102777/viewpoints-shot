# viewpoints-shot

**從一句地名，走到 Blender 裡能播放的分鏡。** 先試走鏡頭，再決定哪些地方值得精細建模。

[**線上試用**](https://will102777.github.io/viewpoints-shot/?lang=zh) · [English](README.md) · [下載離線工具](https://github.com/will102777/viewpoints-shot/archive/refs/heads/main.zip) · [直接下載 Blender 範例](https://raw.githubusercontent.com/will102777/viewpoints-shot/main/examples/taipei.blend) · [換景技能](skills/blender-location-prompt/SKILL.md)

[![同一組機位拍攝台北 101 與風阻尼球，左為簡化模型，右為完整場景](media/reel.gif)](https://will102777.github.io/viewpoints-shot/?lang=zh&shot=8)

左邊是這個專案能建立的預演模型，右邊是另外製作的 Blender 寫實成片。上圖加速比較兩個鏡頭，工具內可用原速觀看兩段完整預覽。

## 先看第 39 秒

1. [點這裡直接看第 937 格](https://will102777.github.io/viewpoints-shot/?lang=zh&shot=8)。離線使用時，下載專案並解壓縮，雙擊 **[index.html](index.html)**，再點右上角「繁中」。無須登入或填 API 金鑰。
2. 選到第 8 鏡「風阻尼球」後，依序切換 **成片、預演、軌跡**。畫格會停在第 **937 格**，可以對照鋼纜怎麼遮住球面、模型如何安排、攝影機往哪裡移。
3. 用 Blender 4.5 LTS 開啟 **[examples/taipei.blend](examples/taipei.blend)**，按空白鍵播放或直接跳到第 937 格。把焦段從 18.6 mm 改成 35 mm，看看哪幾條鋼索離開畫面。

網頁中兩段預覽皆為無聲、960 × 540、每秒 24 格。專案附台北簡化模型，完整寫實製作場景另存。

## 把地點換成自己的城市

按**新地點**，輸入地名、時間與想拍的感覺。選「拍攝提示詞」可以拿到請助理寫出完整製作指令的文字。選「運鏡計畫」則可以把提示詞交給 AI 助理，將它回傳的 JSON 貼到**匯入**，試走機位並匯出分鏡表。網頁本身不會傳送你的地點或呼叫模型。也可以直接修改範例檔。

如果使用 [Codex](https://developers.openai.com/codex/skills/)，請把 [blender-location-prompt 整個資料夾](skills/blender-location-prompt) 放入工作專案的 `.agents/skills/`，確認其中有 `.agents/skills/blender-location-prompt/SKILL.md`。在該專案開新對話，試試以下兩種說法。

```text
$blender-location-prompt 換成九份老街，雨剛停。
$blender-location-prompt 我用正濱漁港彩色街屋，清晨乾地，給我 30 秒 viewpoints-shot JSON 運鏡計畫。
```

第一句會得到可直接交給製作者的完整提示詞。第二句則產生包含機位、焦段和切點的計畫。位置與比例是預演設定，請在製作前對照實景。

## 在 Blender 建立時間軸

在解壓縮後的專案根目錄執行下列指令。需要 Blender 4.5 LTS。請換上自己的 JSON 路徑，每次指定新的輸出檔名。

```sh
blender -b --factory-startup --python-exit-code 1 -P blender/build.py -- examples/taipei.json --out walk.blend
```

每一鏡都有可編輯的攝影機、瞄準點、運動軌跡與時間軸切點。台北以外的場景會先建立比例格線和瞄準環，建築、地形及材質由製作者補上。[Blender 操作指南](docs/blender.md)

只想檢查時間軸或匯出 CSV，可以用 Python 3.10 以上版本，不需要 pip 套件。

```sh
python tools/shotplan.py examples/jiufen.json --csv jiufen.csv
```

[檔案格式](skills/blender-location-prompt/references/plan.md)使用公尺與 Z 軸朝上的座標系。工具會檢查鏡頭是否缺格、重疊，以及攝影機是否會在兩格之間穿過瞄準點。實際場景的碰撞與遮擋仍需在 Blender 內檢查。

## 四條路線，四種看法

| 運鏡計畫 | 鏡數 | 秒數 | 試拍重點 |
| --- | ---: | ---: | --- |
| [台北 101](examples/taipei.json) | 10 | 60 | 橫移穿過鋼纜的視線，讓鋼板接縫吃到側光。 |
| [九份老街](examples/jiufen.json) | 8 | 60 | 從窄石階抬頭，看見橫向商街。 |
| [正濱漁港](examples/zhengbin.json) | 5 | 30 | 從一條繫纜繩看出船身的重量。 |
| [野柳女王頭](examples/yehliu.json) | 6 | 60 | 從特定角度看見側臉，再走半步看輪廓散開。 |

[在地考據與驗收方式](docs/locations.md) · [介面預覽](media/planner.jpg)

## 讓別人也能沿著你熟悉的街道試走

歡迎[貢獻運鏡計畫](CONTRIBUTING.md)，或[提名下一個地方](https://github.com/will102777/viewpoints-shot/issues/new?template=location.yml)。請說說當鏡頭往旁邊移動時，哪個前景會先經過，又會露出什麼。

程式、技能與運鏡資料採 [MIT](LICENSE)，示範影像與預演場景採 [CC BY 4.0](media/README.md)，兩者均允許修改。
