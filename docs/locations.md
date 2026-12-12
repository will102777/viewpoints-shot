# Camera plans for three locations · 三地運鏡筆記

Each example has a separate local frame. Coordinates are **[X, Y, Z] in metres**. Z points up. Face +Y and +X is on your right. Subtract the surface height from camera Z to find the height above a step, deck or path. Each cut starts a new move. The two endpoints approximate a curved walk with a straight chord. The aim points set the viewing direction and may lie in open space.

三個場景各有自己的原點。座標 **[X, Y, Z] 以公尺為單位**，Z 軸朝上。面向 +Y 時，右手邊就是 +X。攝影機的 Z 值要扣掉腳下階面、甲板或步道的高度，才是離地高度。每鏡各自起訖，彎道先取兩端連成直線試走。瞄準點決定視線，也可以落在空中。

The sources below establish landmarks and route order. They do not locate individual cameras. All distances, elevations and bearings here are staging choices for virtual shots. Use the links for reference. No third-party photographs or maps are bundled. The checks assume you have added your own scenery, lighting and motion.

下方資料可用來核對地標與路線先後，沒有提供逐鏡機位。文中的距離、高程與方位皆為虛擬取景的估值，未經現場測量。地圖與照片僅提供來源連結。請在加入自建場景、光源及物件動畫後，再做各地的驗收。

At 24 fps the interval `[start, end)` plays from frame `24 × start + 1` through `24 × end`. Use a 36 mm horizontal sensor and a 16∶9 frame. Check the first, middle and last frames of every shot, then watch across the cut.

每秒 24 格，時間區間 `[start, end)` 對應第 `24 × start + 1` 格到第 `24 × end` 格。感光元件橫幅設為 36 mm，畫面比例 16∶9。逐鏡抽看首、中、尾格，再連播檢查剪接點。

## [Jiufen Old Street · 九份老街](../examples/jiufen.json)

**8 shots · 60 s · 1,440 frames**<br>
**8 鏡 · 60 秒 · 1,440 格**

Start at street level where Qingbian Road meets the Shuqi Road steps. +Y climbs toward Jishan Street, staged at `[0, 40, 14]`. The high shots look downhill toward −Y. Place the ticket window near `[-3.3, 1.4, 1.25]`. After the theater, follow the wet stone up to a tea table, turn onto the cross street and look back to sea.

原點落在輕便路與豎崎路交會處的路面。沿 +Y 上階，基山街口暫放在 `[0, 40, 14]`。高處機位回望 −Y 的下坡方向。把售票口放在 `[-3.3, 1.4, 1.25]` 附近，從戲院前沿濕石階走到窗邊茶席，轉入橫向商街，再回頭看海。

- [ ] **15–22 s · 361–528** Slide past the ticket window. The frame should reveal the inner ledge while the streetlight reflection moves across the glass.<br>
  **售票口**　橫移時，內檯緣應從窗框後方露出，玻璃上的街燈倒影也要跟著視角滑動。
- [ ] **22–29 s · 529–696** Check from the side. The drop travels from Z 1.12 to 0.96 before the reflection ripples.<br>
  **石階**　從側面檢查，水滴從高 1.12 公尺的階沿落到 0.96 公尺的階面後，燈影才晃動。

Use [New Taipei City’s Shuqi Road guide · 新北市豎崎路介紹](https://newtaipei.travel/zh-tw/attractions/detail/109961) for the junctions and [the Gold Museum’s Shengping Theater history · 黃金博物館昇平戲院簡介](https://www.gep.ntpc.gov.tw/xmdoc/cont?xsmsid=0G246371101027433254) for the restored ticket window.<br>
以新北市的路線介紹核對街口相對位置，另查博物館的戲院沿革，確認復原後的售票口樣貌。

## [Zhengbin Fishing Harbor · 正濱漁港](../examples/zhengbin.json)

**5 shots · 30 s · 720 frames**<br>
**5 鏡 · 30 秒 · 720 格**

Set the origin at the foot of the near bollard. +Y crosses the basin roughly southwest to the painted houses at Y 70. The quay is dry at Z 0, water sits at Z −1.1 and the platform is at Z 1.8 near Y −7. Cut from the platform to the mooring line. A streak of reflected yellow connects the bow shot back to the platform.

以近岸繫纜樁的底座中心為原點，+Y 往西南橫越港池，彩色街屋暫放在 Y 70。乾燥碼頭的高度為 Z 0，水面在 Z −1.1，觀景平台位於 Y −7 附近，高度為 Z 1.8。從平台切到繫船的纜繩，再循船頭外的一抹黃色倒影切回平台。

- [ ] **11–18 s · 265–432** Compare the rail and the bollard during the 35 cm slide. The rope eye stays seated as the bow takes up the slack.<br>
  **繩眼**　橫移 35 公分時，船欄應相對樁帽移動。船頭拉緊繩子，繩眼仍要貼住樁頸。
- [ ] **18–30 s · 433–720** Hide and restore the near boat. The hull should interrupt the band of yellow on the water. Keep the concrete dry.<br>
  **倒影**　暫時隱藏近船再恢復，船身應遮斷一部分黃色倒影。水泥地面全程保持乾燥。

Compare the shoreline on [Keelung City’s project map, p. 1 · 基隆市府位置圖第 1 頁](https://www.klcg.gov.tw/wSite/public/Attachment/01805/f1718949134333.pdf#page=1) with the viewpoint in [Keelung Travel’s harbor guide · 基隆旅遊網正濱漁港色彩屋](https://travel.klcg.gov.tw/TourContent.aspx?n=8851&s=52). The project boundary does not establish current paint colors.<br>
比對市府位置圖的岸線與旅遊網所示的平台視角。計畫範圍無法證明各戶現有的牆色。

## [Yehliu Geopark · 野柳地質公園](../examples/yehliu.json)

**6 shots · 60 s · 1,440 frames**<br>
**6 鏡 · 60 秒 · 1,440 格**

Place the origin at rock level below the Area 2 end of the bridge. +Y follows the cape roughly northeast. Cross from Area 1 over a deck at Z 0.6. Turn left toward the natural Queen’s Head near `[-14, 37, 0]`. The camera travels along Y 29 for both close views, then cuts back to the approach for the final rise.

原點放在拱橋靠第二區那一端的正下方，以岩盤為零高度。+Y 順著岬角往東北延伸。從第一區越過 Z 0.6 的橋面，左轉往 `[-14, 37, 0]` 附近的天然女王頭。兩段近景的機位都沿 Y 29 移動，最後切回來路上方拉高。

- [ ] **26–38 s · 625–912** Lock the rock. Compare frames 625, 808 and 912. Near frame 808 the camera looks almost straight along +Y. Align the profile here and check that it breaks up on either side.<br>
  **側臉**　固定岩體，比較第 625、808、912 格。第 808 格附近的視線幾乎正朝 +Y，讓側臉在這裡成形，再確認前後兩個角度都會出現輪廓重疊。
- [ ] **38–50 s · 913–1,200** Move the 135 mm camera another half metre. A near rim should obscure part of a deeper cavity. Inspect the same hole from behind.<br>
  **孔壁**　135 mm 機位再挪半公尺，近處孔緣應遮住一部分深處的孔壁，再從側後方檢查同一處凹洞。

Trace the path on [the park’s route diagram, p. 2 · 園方地景路線圖第 2 頁](https://www.ylgeopark.org.tw/Content/images/VisitInformationView/DigitalResources/Brochure/%E9%87%8E%E6%9F%B3%E5%9C%B0%E8%B3%AA%E5%85%AC%E5%9C%92%E7%B0%A1%E4%BB%8BDM%28%E4%B8%AD%E6%96%87%29.pdf#page=2) and compare [the official Area 2 map, p. 5 · 第二區核心區圖第 5 頁](https://www.forest.gov.tw/file/75941#page=5) to distinguish the natural formation from the replica near the entrance.<br>
循園方路線圖確認步道動線，再對照第二區核心區圖，分辨天然女王頭與入口附近的仿真岩體。
