# 霍格沃茨室外地图美术来源

- 城堡使用 Sebastian Holthausen 的《Hogwarts HD》，Icosa Gallery 标注 Creative Commons Attribution。此版在 Blender 中调整尺度和摆放，重做石墙及板岩屋面的材质与 UV，打包纹理，并对网页导出副本减面。原作者署名适用于城堡底模。[作品与许可](https://icosa.gallery/view/8tgxicKay0K)
- 温室使用 Michiel Swerts 的《Greenhouse landegem》，Icosa Gallery 标注 Creative Commons Attribution。本版调整比例、简化网格和玻璃颜色。[作品与许可](https://icosa.gallery/view/b-T7XOa2VUK)
- 霍格莫德村舍、站房、船屋、球场看台、小屋与谷桥使用 Kay Lousberg 的 KayKit Medieval Hexagon Pack 1.0，许可为 CC0。使用版本 84fa4e91，建筑在 Blender 中重新编排与调色。[原作与许可](https://github.com/KayKit-Game-Assets/KayKit-Medieval-Hexagon-Pack-1.0)
- 城堡石墙、屋瓦使用 Quaternius 的 Medieval Village MegaKit，许可为 CC0。颜色依照冷灰屋面、暖灰石墙调整，纹理嵌入源模型及 GLB。[作者页](https://quaternius.com/packs/medievalvillagemegakit.html) · [使用版本](https://github.com/J-Ponzo/gltf-medieval-village-megakit/tree/21104b4045261c28fc312360841ed1a7b0ac8782)
- 美术参考核对日期为 2026 年 11 月 18 日。官网黑湖渡船图展示近处船影、远处城堡和暖灯。廊桥图展示木柱重复节奏和深色边框。电影模型展示了礼堂、圆塔与不同高度尖顶的组合。地图自行设计了船屋至礼堂、谷桥至球场、东翼至禁林三段步行距离。[游戏黑湖宣传图](https://www.harrypottermagicawakened.com/pc/gw/20201020114844/img/bg_1159d29.jpg) · [游戏廊桥图](https://nie.res.netease.com/r/pic/20230719/c190fca5-8fbf-4ea2-a29a-b3c33bfb87d0.jpg) · [电影模型及制作说明](https://www.wbstudiotour.co.uk/explore-the-tour/art-department/)

- 湖面与天空采用 Poly Haven 的 Kloofendal 38d Partly Cloudy Pure Sky，许可为 CC0。云层重新定色，黑湖水面通过镜像相机反射天空和岸上物体。[天空原作](https://polyhaven.com/a/kloofendal_38d_partly_cloudy_puresky)
- 湖岸采用 Poly Haven 的 Coastal Cliff 02，草地与路径使用 Forest Floor 和 Rock Boulder Dry 的颜色纹理。树冠是 Fir Tree 01 在 Blender 中两个方向的透明渲染。靠近树干仍能辨认出交叉树片。各资产采用 CC0。[岩岸](https://polyhaven.com/a/coastal_cliff_02) · [林地](https://polyhaven.com/a/forest_floor) · [路面](https://polyhaven.com/a/rock_boulder_dry) · [冷杉](https://polyhaven.com/a/fir_tree_01)
- 船屋、码头栏杆、石阶、门廊、木桥屋面和站台使用 Quaternius 的 Medieval Village MegaKit 建筑部件。球场使用 KayKit 四色学院旗。门边的火把使用 Kay Lousberg 的 Dungeon Remastered 1.0，调整了尺寸及发光材质，许可为 CC0。[火把原作](https://github.com/KayKit-Game-Assets/KayKit-Dungeon-Remastered-1.0)

### 固定机位与设计取舍

栈桥取游戏官网的冷色月夜、船与城堡剪影为参考。上山转角使用电影微缩模型考察临崖建筑和礼堂屋面之间的遮挡。礼堂入口参考游戏室内的石材与暖灯，外门造型、路长、灯位和钟庭连接关系是本版的游览设计。在总图中，A、B、C 对应栈桥、转角、礼堂门前，具体机位保存在 `layout.json` 与源 Blender 场景。对照图保留来源与实景各自的画幅和曝光。

### 黑湖泊位

木划艇采用 Google 的《Rowboat》，铁灯采用 Michael Pretz 的《lantern》，两件作品均由 Icosa Gallery 标注 CC Attribution。在 Blender 中调整了尺度与泊位，并将灯具改为安装在木柱上的油灯。[划艇原作](https://icosa.gallery/view/dt1yhb5AYXD) · [铁灯原作](https://icosa.gallery/view/08BJnpQZs-4)

码头木板颜色与法线、河床石砾、岸石以及岸草来自 Poly Haven，使用 CC0 许可。素材在 Blender 和网页中按月夜光照重新布置。月面使用 NASA Scientific Visualization Studio 的 2024 月相序列第 528 帧，缩放裁切后用于天空和倒影。[木板](https://polyhaven.com/a/wood_planks_grey) · [河床](https://polyhaven.com/a/river_small_rocks) · [岸石](https://polyhaven.com/a/rock_boulder_dry) · [岸草](https://polyhaven.com/a/grass_medium_02) · [NASA 月相序列](https://svs.gsfc.nasa.gov/5187/)

Three.js r180 的 Reflector 生成岸景倒影。波纹贴图由本项目的方向性波谱生成，三层法线随风错速移动。近岸使用导航地形深度和河床贴图近似透视水底，浅浅的碎浪跟随水线。[Three.js Reflector 源码](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/objects/Reflector.js)

### 山谷廊桥与黑湖画风对照

廊桥采用网易发布的霍格沃茨廊桥插画作为参考。原图里有重复的尖拱、四叶装饰、暗色屋架，以及斜穿木板路的夕光。本版在 Blender 中重新组合 Quaternius 的屋顶、木栏、承托和地板部件，并将项目自有礼堂的尖拱及四叶花饰改为木雕窗格。桥板纹理调整自 Poly Haven 木板。西谷的球场位置、22 米桥长和行走时渐入的暮色是本版设计。[网易廊桥原图](https://nie.res.netease.com/r/pic/20230719/c190fca5-8fbf-4ea2-a29a-b3c33bfb87d0.jpg) · [Quaternius](https://quaternius.com/packs/medievalvillagemegakit.html) · [木板纹理](https://polyhaven.com/a/wood_planks_grey)

黑湖采用官网渡船宣传插画对照色彩、光照和主次。本版压低暗水与岸边环境光，在小船上放置一盏油灯，保留泊位和导航需要的栈桥。官方图中满载人物的船队、被雾遮住的城堡、宽阔而有棱角的浪面与本版仍有差异。官方插画和网页机位不同。[黑湖官方参考](https://www.harrypottermagicawakened.com/pc/gw/20201020114844/img/bg_1159d29.jpg)

### 西谷魁地奇球场

观察《击球、游走、起飞，魁地奇》官方宣传片约 00:05.7 和 00:21.5 的塔楼比例、格纹面料、草地划线和屋顶投影。球场采用原创的塔楼间距、入口、木座席和布料花纹。Blender 围绕现有西谷地形重新组合 Quaternius 的木栏、屋顶、木板、立柱和砖墙，并使用 KayKit 的院旗。三枚球门提取自 Thomas DR 的《quidditch game parts》，Icosa Gallery 标注 CC Attribution。已重做球门的木杆与铜环材质。对照图的官方帧只用于美术说明。[官方赛季宣传片](https://nie.v.netease.com/nie/2023/1010/cdab6a2770ecb48f0683b18a058bc1b6qt.mp4) · [球门授权原作](https://icosa.gallery/view/fqJ4MXwpKrV)

### 全地图初版 · 东线、北线和钟庭

- **总体关系。** 城堡、崖岸和礼堂的高低轮廓延续电影微缩模型的启发。城堡外的区域尺度、路径、树线、月台和站屋相互位置经重新安排。游戏画面的轮廓、明暗和局部暖灯用于美术方向。[电影模型及制作说明](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/art-department/) · [游戏官网](https://www.harrypottermagicawakened.com/cn/)
- **草药温室。** 官方赛季片约 00:34 的温室段落提供暖色侧光和植物色块，片场照片提供玻璃与栽培台的关系。在 Blender 内编辑既有 Landegem 玻璃温室的架体和玻璃，整理出面向步道的种植区。花槽与叶丛采用 Quaternius 构件。[官方赛季片](https://nie.v.netease.com/nie/2023/1010/cdab6a2770ecb48f0683b18a058bc1b6qt.mp4) · [片场温室](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/professor-sprouts-greenhouse-2/) · [温室底模](https://icosa.gallery/view/b-T7XOa2VUK)
- **海格小屋与禁林。** 石面、木框和暖灯参考片场。林缘参考游戏官网禁林插画的近景树干与暖光，片场林门用于对照铁栅尺度。近路树干使用 Poly Haven 冷杉模型减面，背后的枝冠沿用 Blender 渲染的剪影贴片。人物和原画的戏剧性光效不在实景对照中。[小屋片场照片](https://www.wbstudiotour.co.uk/wp-content/uploads/2026/01/Hagrids-Hut.webp) · [游戏官网禁林图](https://nie.res.netease.com/r/pic/20221019/5dd216f5-8e05-420b-a8e5-e3fb5019efc9.jpg) · [片场禁林](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/the-forbidden-forest/) · [冷杉模型](https://polyhaven.com/a/fir_tree_01)
- **霍格莫德与车站。** 村街、屋脊、集市和月台采用原有 KayKit、Quaternius 构件重组。初版静态蒸汽机车使用 Gianni Polito 的《Steam Locomotive》，许可 CC Attribution，在 Blender 中改为绛红锅炉、深色底架。站屋与铁轨的布局按户外游览设计。[机车原作](https://icosa.gallery/view/5aE2a34t012) · [电影机车与月台](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/platform-9-%c2%be/)

### 入校与校园细化

- 禁林继续参考网易的禁林宣传插画。背景保留冷色树冠和少量暖点，前景用原创粗树干、偏斜枝杈和互相遮挡的树冠形成纵深。电影片场的粗树干提供尺度参考。版本采用原有网易图档。两次浏览器实景使用同一机位，官方插画的构图和照明另有差异。[禁林原图](https://nie.res.netease.com/r/pic/20221019/5dd216f5-8e05-420b-a8e5-e3fb5019efc9.jpg) · [电影片场](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/the-forbidden-forest/)
- 蜂蜜公爵使用现有霍格莫德村舍，增设原创绿漆凸窗、莓红珐琅嵌板、糖果和招牌。四处学院门道具与反馈台词为原创。叩桶、问答、画像守门和地下隐门取自学院入口描述。礼堂入校引导沿用原有《魔法觉醒》室内美术，电影分院段落用于选择观看方向和路线终点。[官方霍格莫德设定](https://www.harrypotter.com/fact-file/locations/hogsmeade) · [学院入口设定](https://www.harrypotter.com/writing-by-jk-rowling/hufflepuff-common-room) · [电影礼堂](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/the-great-hall/)
- 各区域共享带月光的暮色天空，廊桥和村街保留暖色局部照明。可编辑道具在 `model/Hogwarts_Grounds.blend` 的 `Campus · painted landmarks` 集合内。使用 `blender -b world/model/Hogwarts_Grounds.blend --python-exit-code 1 -P world/model/refine_campus.py` 重做该集合，再运行现有模型导出和贴图打包脚本。

### 校园漫游地图

- 沿用本项目已保存的《魔法觉醒》温室赛季画面和禁林宣传插画。温室内廊的玻璃骨架、栽培台与暖灯参考温室画面，植物造型、开放通道和位置为原创。禁林内环加了岩块、倒木和暖灯。南瓜地、露台与初版车站站名牌使用同一套模块色面，平面布局服务于连续步行。[游戏赛季画面](https://nie.v.netease.com/nie/2023/1010/cdab6a2770ecb48f0683b18a058bc1b6qt.mp4) · [禁林插画](https://nie.res.netease.com/r/pic/20221019/5dd216f5-8e05-420b-a8e5-e3fb5019efc9.jpg) · [片场温室](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/professor-sprouts-greenhouse-2/)
- 温室内廊、南瓜垄、观星望远镜和林深空地均可在高地 Blender 源文件里编辑。新版月台陈设见 Station.blend。细化脚本会更新导航障碍数据。网页路线和总图使用同一份 `layout.json`。

### 草药温室换盆台

- 盆栽采用 Nicholas 3D 的《Optimized Potted Plants》。选用了四种，调整比例和摆放，重调花盆颜色，并为网页共用一张带透明裁切的颜色图集。[Fab 原作](https://www.fab.com/listings/f37cf699-c332-49a3-ba04-d45575936802) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- 小铲与手耙采用 Wahyu NT 的《Low Poly Garden Tools Pack》。工具调为实物大小，重配木柄与铁件颜色，分别置于桌面和下层搁板。[Fab 原作](https://www.fab.com/listings/a40982e5-0b0b-400c-bfe8-73a3698b88fc) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- 自制木台、育苗盘和摆件保存在 `Hogwarts_Grounds.blend` 的 `Greenhouse · potting bench` 集合中。纹理已打包。运行 `refine_campus.py` 重新生成周围温室时会保留这组陈设和对应的碰撞范围。

### 霍格沃茨与周边高地

- 以用户提供的全景为构图参考，让黑湖铺在城堡背后，禁林和海格小屋位于画面左侧，球场位于右侧，霍格莫德及铁路在近景。城堡与附属塔楼的比例参考电影微缩模型，湖水的青色和林地里零散的琥珀光参考《魔法觉醒》中文官网渡船与网易禁林插画。浏览器实景仍保留现有低多边形轮廓。湖岛、山地遗迹、林间营地及步行距离采用本项目的布局。[电影模型](https://www.wbstudiotour.co.uk/explore-the-tour/art-department/) · [游戏黑湖宣传图](https://www.harrypottermagicawakened.com/pc/gw/20201020114844/img/bg_1159d29.jpg) · [禁林插画](https://nie.res.netease.com/r/pic/20221019/5dd216f5-8e05-420b-a8e5-e3fb5019efc9.jpg)
- 打人柳与尖叫棚屋的通道参考《哈利·波特与阿兹卡班的囚徒》第 17 章。酒馆参考同书第 10 章的三把扫帚，以及《哈利·波特与凤凰社》第 16 章的猪头酒吧。棚屋的歪斜屋檐、封窗木板和两个地道入口由本项目制作。[尖叫棚屋设定](https://www.harrypotter.com/fact-file/locations/the-shrieking-shack) · [霍格莫德设定](https://www.harrypotter.com/fact-file/locations/hogsmeade)
- 初版猫头鹰棚屋与仍在使用的山地遗迹分别采用 Quaternius 的 `Roof_Tower_RoundTiles` 和 `Wall_UnevenBrick_Door_Round` 网格。在 Blender 中调整比例并套用已打包材质。猪头酒吧复用 KayKit 村舍，加上原创招牌和窗台。洞穴岩壁复用 Poly Haven 的 Coastal Cliff 02。三个来源均为 CC0。[Quaternius](https://quaternius.com/packs/medievalvillagemegakit.html) · [GitHub 上的 glTF 版本](https://github.com/J-Ponzo/gltf-medieval-village-megakit/tree/21104b4045261c28fc312360841ed1a7b0ac8782) · [KayKit](https://github.com/KayKit-Game-Assets/KayKit-Medieval-Hexagon-Pack-1.0) · [Poly Haven](https://polyhaven.com/a/coastal_cliff_02)
- Blender 中的 `Atlas ·` 集合保存可编辑地标。网页共用一套有顶点色的远景冷杉网格，按树林用 Three.js 实例化。GLB 在本地打包。Chromium 桌面视口和窄屏模拟已检查地图加载、目录、导览起点、地道双向通过、礼堂入口及探索进度恢复。[浏览器全图](highlands-preview.jpg)

### 实地漫游的三处精修地标

- 打人柳、尖叫棚屋和猫头鹰棚屋使用本仓库 Blender 原创模型。打人柳露根随地图地面起伏，舱盖放在根间小径尽头。尖叫棚屋移到远离球场的霍格莫德外缘。猫头鹰棚屋装在廊桥西侧的岩坡上，沿石阶可走到约 2.2 米高的拱门前。
- Blender 源模型保留各构件。网页导出把三处地标按集合合并网格，并把木纹、石材和苔色烘焙到本地颜色图集。地标尺度、石阶起伏和地道落点在第一人称中复核。[网页实景](landmarks-walk.jpg)

### 高地地表与碎石

- 草土采用 Charlotte Baglioni 的 Leafy Grass，苔岩和路面分别采用 Rob Tuytel 的 Mossy Rock 与 Gravel Ground 01，均为 CC0。取三套素材的 1K 贴图，色彩图以 896 像素的边长存为 WebP，法线和粗糙度贴图为 768 像素。`*-detail.webp` 用 RGB 存 OpenGL 法线、Alpha 存粗糙度。[草土](https://polyhaven.com/a/leafy_grass) · [苔岩](https://polyhaven.com/a/mossy_rock) · [碎石路面](https://polyhaven.com/a/gravel_ground_01) · [Poly Haven 许可](https://polyhaven.com/license)
- 碎石用原创网格，沿步道两侧及潮湿岸坡成簇摆放，石底嵌入导航地形。实例化参考 Three.js r180 的公开撒布示例，分布沿用本项目的步道与地形数据。[Three.js 撒布示例](https://github.com/mrdoob/three.js/blob/r180/examples/webgl_instancing_scatter.html)

### 高地冷杉

- 参考 Poly Haven 的 Fir Tree 01 中瘦长树干、分层横枝和枝梢针叶的形态。复用 Rob Tuytel 与 Rico Cilliers 的 CC0 树皮色彩、法线和针叶图集。针叶图集合并颜色与透明度，树皮贴图缩到 512 像素。[Fir Tree 01](https://polyhaven.com/a/fir_tree_01) · [Poly Haven 许可](https://polyhaven.com/license)
- 同一套根、主干、侧枝与针叶片按树高、枝层和树冠宽度生成三种变体。网页按林区实例化，在原有落点混合树形、大小和方向。三种冷杉的 Draco GLB 共约 1.4 MB，贴图嵌在模型内。[浏览器实景及单株对照](woodland-comparison.jpg)

### 九又四分之三站台精修

- 电影质感参考 Warner Bros. Studio Tour 的真实布景照片。近图可见黑色烟箱、绛红锅炉和黄铜边，广角照片提供铁棚支撑、站台钟和铺装的比例。本地图的山地室外车站沿用既有地理位置，站房与铁棚采用原创布局。[片场页面](https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/platform-9-%c2%be/) · [片场近图](https://www.wbstudiotour.co.uk/wp-content/uploads/2026/02/hogwarts-express-1920x1080-1-e1785931324159.jpg) · [片场广角](https://www.wbstudiotour.co.uk/wp-content/uploads/2026/02/hogwarts-express-wide-1920x1080-1.webp)
- 游戏画风参考《霍格沃茨之遗》媒体页的公开场景截图，采用冷环境、琥珀灯和暖色石材之间的明暗关系。该画面为游戏里的楼梯厅。[官方媒体页](https://www.hogwartslegacy.com/en-us/media) · [游戏截图](https://cdn-hogwartslegacy.warnerbrosgames.com/media/screen-02.jpg)
- 查看 Nathaniel Onandia 的机车模型和 Tessa Cowan 3D 的 Jacobite 模型，观察烟箱、缓冲器、轮辐与传动杆在正侧两面的关系。车体、站棚、站房与路牌由本项目重新建模，沿用工程已有的 Quaternius 砖石、石板和木纹资源。第三方模型仅作视觉参考。[Nathaniel Onandia](https://sketchfab.com/3d-models/none-373a1594ecd24ee59f4517cb2d5a7b96) · [Tessa Cowan 3D](https://sketchfab.com/3d-models/none-a41dee279d8e4ef1b07a947bfeebf84c) · [网页实景对照](station-comparison.jpg)

### 霍格莫德主街与蜂蜜公爵

- 参考官方百科的《阿兹卡班的囚徒》霍格莫德雪街剧照和《霍格沃茨之遗》村落截图，采用贴近路面的屋墙、错落的陡屋顶和不齐的烟囱。街区形状和建筑尺寸为本项目原创，按既有步行网络布置在无雪的高地暮色中。[霍格莫德官方百科](https://www.harrypotter.com/fact-file/locations/hogsmeade) · [电影街景](https://contentful.harrypotter.com/usf1vwtuqyxm/3tLBDQ65WW2wgZVljljfzW/4b5d3eac9e117b2e6bace1ddeb70bcfa/hogsmeade_3_1800x1248.png) · [游戏村落截图](https://contentful.harrypotter.com/usf1vwtuqyxm/4Xe2LtxRadCfXpwGTNUjZe/36c0e11c03a68c301ca8cd92b8a3a3cf/fact-file-images-hogwarts-legacy-hogsmeade.jpg)
- 蜂蜜公爵取官方游戏橱窗图的深绿色细格凸窗和莓红饰板，也查看了 Ruxandragp 的独立作品，参考橱窗内道具的大小和层次。柜体、标牌、糖罐和街道模型均在 Blender 内重建。[蜂蜜公爵官方百科](https://www.harrypotter.com/fact-file/locations/honeydukes) · [游戏橱窗截图](https://contentful.harrypotter.com/usf1vwtuqyxm/5HSmA5tkna8Vhg0bjvkyM4/da670779f2cadbdeac867d6b18dd9f60/honeydukes_12_1800x1248.png) · [Low Poly Honeydukes](https://sketchfab.com/3d-models/none-be7c42497c7f41c4a10935125b1d9b79)
- 街道、石墙和灰泥使用 Poly Haven 的 CC0 色彩与法线贴图，缩至 768 像素并打包进 Blender。屋顶瓦片、窗框、灯具和墙角石有独立几何轮廓。[Rob Tuytel 石铺路](https://polyhaven.com/a/cobblestone_floor_05) · [Charlotte Baglioni 石墙](https://polyhaven.com/a/old_stone_wall_02) · [Dimitrios Savva 灰泥](https://polyhaven.com/a/worn_plaster_wall) · [网页实景对照](village-comparison.jpg)
