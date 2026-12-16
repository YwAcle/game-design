# 魔法留声 · 霍格沃茨校园漫游

**[在线打开魔法留声](https://ywacle.github.io/game-design/)** · [直接进入开放地图](https://ywacle.github.io/game-design/world/)

在首页可以写回忆、从「走进霍格沃茨」直接进入八个室内场景，或从「探索霍格沃茨地图」开始步行。回忆保存在当前浏览器和站点域名下。迁移旧站回忆时，在旧站「备份回忆」，再在 GitHub Pages 首页「导入回忆」。

八处可漫游的霍格沃茨场景，与私人回忆录连接成一个网站。室内场景包括烛光礼堂、决斗场、魔药课教室、占卜课教室，以及格兰芬多、斯莱特林、拉文克劳、赫奇帕奇休息室。

首页「探索霍格沃茨地图」进入同一个连续室外场景。选择地点后可步行，走近室内入口可进入八个场景，使用「返回室外地图」回到原入口。键鼠使用 WASD 或方向键移动，拖动转向，M 回到全图。触屏使用方向按钮。

室外模型保存在 `world/model/Hogwarts_Grounds.blend`，内含可编辑建筑及已打包纹理。色彩与比例处理在 Blender 中完成。网页读取导出的 GLB。室外总图见 `world/ground-plan.png`，网页截图与参考对照位于 `world/preview.png` 和 `world/reference-comparison.jpg`，美术许可见 `world/CREDITS.md`。早期 Linux 回忆录单独保存在 `memoir-linux/`。

「沿新生路线入校」从月下栈桥出发，经过船屋、上山石阶与钟庭抵达礼堂。浮标显示室外下一段的方向与距离。进门后沿长桌走过烛光，在席位旁点「写下入校这一天」。打开「地点目录」可选择其他路线。四个学院的入口有画像、门环、木桶和暗门，各有一段可点选的回应。返回室外时面向来路。

从黑湖到西谷球场共用同一片暮色天空。网页新旧实景与参考对照见 [入校与校园对照图](world/arrival-comparison.jpg)。用 `/world/?view=honeydukes` 查看原创蜂蜜公爵橱窗，或用 `/world/?view=house-doors` 查看北廊的两扇学院门。

从 `/world/?view=village` 可步行经过新版霍格莫德主街，走近蜂蜜公爵的绿漆凸窗，也可沿街去三把扫帚。村街采用随坡铺设的石路、陡坡石板屋顶和旧石砌立面。[同机位网页对照](world/village-comparison.jpg) · [可编辑街区](world/model/Village.blend)

在地图网址后加上 `?view=water` 可直接到黑湖泊位。船屋、小船和铁灯随视角投下倒影，浅水处可见湖底碎石。同机位的新旧网页截图见 `world/lake-comparison.jpg`。

在本地用 `/world/?view=highland-shore` 查看黑湖东岸的湿岩、碎石和草土交界，用 `/world/?place=gamekeeper-trail` 查看猎场小径的砂砾和苔岩路标。地表材质随坡度和沿岸高度过渡，路肩和水边的碎石有实际的三维起伏。[同机位网页对照](world/ground-comparison.jpg)

高地林地由宽冠、瘦高和幼树三种冷杉组成。可在黑湖东岸看针叶与树皮，在猎场小径看混合树形的林缘。单棵可编辑模型见 [Woodland.blend](world/model/Woodland.blend)，地形实景与三种树形见 [冷杉对照](world/woodland-comparison.jpg)。

从 `/world/?view=station` 看霍格莫德车站全景，或从 `/world/?view=platform-934` 走到九又四分之三站牌、铁棚和静停列车旁。站台精修采用电影片场的金属与石材质感，以及游戏画面里的冷暖光对照。[同机位网页对照](world/station-comparison.jpg) · [可编辑站台](world/model/Station.blend)

在仓库根目录运行 `blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/build_station.py` 可重建站台源模型。下方的既有 GLB 导出流程会装入 `Station.blend`。

在仓库根目录运行 `blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/build_village.py` 可重建霍格莫德主街源模型和临街碰撞数据。既有 GLB 导出流程会装入 `Village.blend`。

在仓库根目录运行 `blender -b --factory-startup --python-exit-code 1 -P world/model/build_woodland.py` 可重建三种冷杉，输出 `world/model/Woodland.blend` 和网页资源 `world/woodland.glb`。贴图来源和组装方式记录在 [美术来源](world/CREDITS.md)。

沿西线可穿过山谷廊桥，桥内机位为 `/world/?view=gallery`。黑湖和廊桥的官方插画、上一版及本版浏览器原色截图见 `world/style-comparison.jpg`。

球场可从西线穿过山谷廊桥步行抵达。草地机位为 `/world/?view=pitch`，官方季赛画面与新旧网页实景对照见 `world/pitch-comparison.jpg`。

## 全地图

30 处地标组成同一个可步行的室外世界，地点目录提供 13 条导览。地图用高位视角呈现黑湖群岛、城堡、禁林、球场与霍格莫德。行走时可打开「路线图」，查看当前位置、朝向和下一站。已到访地点会记在当前浏览器中。

可从黑湖船屋出发沿岸走到湖边洞穴，从廊桥走到猫头鹰棚屋的石阶，或走猎场小径进林间营地。从霍格莫德向西会经过猪头酒吧、尖叫棚屋和山地遗迹，三把扫帚在车站方向。走近打人柳根下的舱口或尖叫棚屋的门，可以通过地道往返。猫头鹰棚屋可登上门前平台，阁楼可在 Blender 源文件里查看。酒吧和棚屋可从室外观览。

三处精修模型按米制装入地图。步行视角高 1.65 米，键盘默认步行，按住 Shift 跑步。可在本地地图用 `?place=willow`、`?place=shack`、`?place=owlery` 从小径走近。[网页第一人称实景](world/landmarks-walk.jpg)

「温室与南瓜地」穿过铜框玻璃内廊，再绕到海格小屋院旁。「禁林深处到月台」从林门经林深空地走向车站。「月台到霍格莫德」抵达蜂蜜公爵橱窗。观星露台从天文塔外侧小径步行可达。海格小屋和霍格莫德店铺提供室外观览，机车在月台边静态展示。

草药温室北门旁有一张换盆台，摆着高低不一的草药盆栽、小铲和育苗盘。进入温室内廊后朝右看即可看到。 [同机位网页对照](world/greenhouse-comparison.jpg)

- [新版 3D 全图实景](world/highlands-preview.jpg) · [完整路线总图](world/ground-plan.png) · [早期浏览器机位汇总](world/map-review.jpg)
- 在线直达 [温室内廊](https://ywacle.github.io/game-design/world/?place=greenhouse) · [南瓜地](https://ywacle.github.io/game-design/world/?place=pumpkins) · [观星露台](https://ywacle.github.io/game-design/world/?place=observatory) · [禁林空地](https://ywacle.github.io/game-design/world/?place=clearing) · [蜂蜜公爵](https://ywacle.github.io/game-design/world/?place=honeydukes) · [列车月台](https://ywacle.github.io/game-design/world/?place=platform)
- 在线步行 [温室与南瓜地](https://ywacle.github.io/game-design/world/?route=herbology) · [禁林深处到月台](https://ywacle.github.io/game-design/world/?route=forest-walk) · [月台到霍格莫德](https://ywacle.github.io/game-design/world/?route=village-walk)

`world/ground-plan.png` 与网页路线共用 `layout.json` 和 `navigation.json`。编辑布局后可用 `python3 world/model/draw_plan.py` 重新绘图。该命令依赖 Pillow 和 Noto Serif CJK，也可以通过 `HOGWARTS_PLAN_FONT` 指定可用的中文字库。

在仓库根目录更新高地模型并导出网页资产。现有 Blender 源文件已包含重建所需的外部网格与纹理。

```sh
blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/extend_atlas.py
blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/ground_castle.py
blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/place_landmarks.py
blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/export.py
python3 world/model/pack_textures.py
python3 world/model/draw_plan.py
npm run build
```

## 在本地打开

从 GitHub 克隆后，在仓库目录运行 `npm ci`、`npm run build` 和 `npm start`。GitHub Actions 在 `main` 更新时自动测试并发布到 GitHub Pages。

完整解压后，Windows 双击 `Start-Windows.cmd`。安装了 Node.js 20+ 的电脑也可在本文件夹执行 `node server.mjs --open`；Python 3 用户可执行 `python server.py --open`。macOS 可在终端执行 `sh Start-Mac.command`，该启动器未在实体 Mac 验证。

默认地址是 `http://127.0.0.1:4175/`。保持启动窗口运行。`dist/` 已包含网页、图片、GLB、Three.js 和本地 Draco，使用时不需要安装 npm 依赖或联网。请通过启动器的本地 HTTP 服务打开，直接双击 HTML 无法正确加载 ES Modules 和模型。

端口 4175 被其他程序占用时，先关闭对应的旧版本启动窗口，再启动本版。也可设置环境变量 `MEMORIES_PORT` 使用其他端口；改变端口会改变浏览器存储位置，需要用回忆备份导入迁移。

## 一次旧地重游

1. 首页点击「走进霍格沃茨」，选择八处场景中的任意一处。
2. 六处教室与休息室支持拖动旋转、滚轮缩放、三个观景点和地面漫游。礼堂及决斗场保留原有控制。
3. 点击「开始漫游」后，WASD 或方向键行走，Shift 加快，鼠标转头；Esc 退出。鼠标锁定不可用时，按住画面拖动环顾。触屏进入漫游后显示方向键。
4. 上方「前往」可切换全部八个地点，「回忆录」回到首页，「写下此刻」带上当前地点和封面。
5. 保存故事后，可以从故事详情「重返」对应场景。H 隐藏或恢复界面，R 回到主视角，右上角问号查看操作。六处教室与休息室的「微光」可以开关。

占卜教室的漫游路线位于中央地面通道；两侧高台作为陈设区不可直接登上。

首页「相册里的旧时光」中的廊桥、天文塔、宿舍保留原版插画回望，不代表额外可漫游场景。

## 保存回忆

室外漫游时，地点卡片上的「写下此刻」会把当前位置和视角带进回忆表单。保存后，故事详情的「重返」可以回到记录的位置。地图地点卡片上的「此地回忆」可打开该地点的故事列表，导入或导出 JSON 回忆时也会保留这些位置。

在室内观景时写下的回忆会保留观景点。行走时，记录最接近的预设机位。新生路线的专用入口会保存长桌旁的机位。旧故事仍可重返原房间，备份也会保存新故事的机位。

沿用 `hogwarts-always-v1` 本地存储键与版本，旧故事、收藏、学院、JSON 备份仍兼容。新增六个地点和对应回忆封面。故事不上传；换浏览器、端口或清除网站数据会影响回忆可见性。

旧网页的数据若不在相同浏览器、域名和端口，请先在旧版点击「备份回忆」，在本版点击「导入回忆」选择 JSON。导入合并已有故事，重复导入不重复添加，相同编号的不同故事另存。保存失败会提示并保留草稿。建议定期备份。

## 交付内容

- `dist/` 由 `npm run build` 生成，包含可离线运行的网页和模型。
- `src/memoir/`：回忆录与八场景入口。
- `src/interior/`：六处教室与休息室共用的查看器、控制与家具碰撞。
- `src/hall/`、`src/arena/`：本轮修订后的礼堂与决斗场查看器。
- `src/shared/`：地点目录、统一导航、回忆存储与合并逻辑。
- `scene-assets/`：全部八场景 GLB 和机位/边界数据。
- `model/`：八场景可编辑 `.blend`、重跑脚本和作者纹理。礼堂以 `Great_Hall_ArtRefined.blend` 为本轮源文件，保留重建所需的前序基础。每处新场景有制作说明。
- `previews/`：实际网页截图、各观景点、窄屏截图与单独标识的 Blender 渲染。
- `Visual_Review.md`：逐场景修改效果及仍可见的美术差异。
- `GITHUB_RESEARCH.md`：实际查阅的 GitHub 代码、提交、许可证和本次采用的技术。
- `references/`、`REFERENCES.md`：原色官方参考、来源与创作边界。
- `Official_Comparison.jpg`、`comparisons/`：八场景官方图 / 修改前网页 / 本轮网页三列比较。
- `VERIFICATION.md`、`verification.json`：浏览器操作、资源与交付验证，以及准确的未测范围。
- `tests/`：旧数据兼容、新地点备份往返、家具/边界碰撞与输入逻辑检查。

## 编辑和重建

网页使用固定的 Three.js 0.180.0 和 esbuild 0.25.11。执行 `npm ci`、`npm test`、`npm run build`。普通浏览无需运行这些命令。模型使用 Blender 5.3；打开相应 `.blend` 即可编辑。建模、烘焙和导出步骤见各 `model/<场景>/` 说明与脚本，GPU 不可用时需按机器调整渲染设备。源材质纹理已打包或存于相邻文件夹。

此项目是原创建模习作，重点是参考画面的空间轮廓、色块、主道具与光色。隐藏区域、尺寸和背墙为原创补全；人物、精细雕刻、逐像素手绘笔触与游戏原作仍有差距。未加入角色、战斗、多人或云端同步。来源和权利说明见 `REFERENCES.md`。
