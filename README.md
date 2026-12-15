# 山海之间 · 中山大学珠海校区 3D

从唐家湾向西看，沙滩后面是海琴楼群。走到湖边，红砖倒映在水面上。沿着逸仙大道向西，从长教学楼下穿过去，路一直通向山谷。

**[进入三维校园](https://lichh53.github.io/sysu-zhuhai-3d/)　·　[校园漫步](https://lichh53.github.io/sysu-zhuhai-3d/#walk)　·　[观看 40 秒短片](https://lichh53.github.io/sysu-zhuhai-3d/#film)　·　[山海八景图册](https://lichh53.github.io/sysu-zhuhai-3d/atlas.html)**

[![从唐家湾上空看海琴楼、湖水、公共教学楼和山谷](docs/assets/atlas-0.jpg)](https://lichh53.github.io/sysu-zhuhai-3d/)

本项目是独立制作的非官方校园模型。网页和影片共用一套参数化场景，包含校园建筑、绿地、山林、湖泊、沙滩和滨海道路。网页采用 Three.js，影片采用 Blender Cycles 渲染。

## 选一种看校园的方式

| 入口 | 玩法 |
| --- | --- |
| [三维导览](https://lichh53.github.io/sysu-zhuhai-3d/) | 14 个机位。点击地名跳转，拖动旋转，右键平移，滚轮缩放。右侧工具可切换日照、标注和树木。 |
| [校园漫步](https://lichh53.github.io/sysu-zhuhai-3d/#walk) | 16 个起点。按 WASD 移动，Shift 加速，拖动环视，R 回到起点。手机用左下摇杆移动。 |
| [航拍短片](https://lichh53.github.io/sysu-zhuhai-3d/#film) | 8 段镜头，配原创音乐。点击章节卡片可从指定地点开始观看。 |
| [山海八景](https://lichh53.github.io/sysu-zhuhai-3d/atlas.html) | 查看和下载无字幕的 1080p 渲染图，或从图册返回对应的三维机位。无需 WebGL。 |

按左右方向键切换地点，按 H 收起界面。地址栏会记住当前机位或影片章节，复制网址即可分享。点右上角问号可下载可编辑的 GLB 模型。网页首次载入约需下载 11 MB 场景数据。

## 选一条路走走

点左上角的 **步行路线** 或按 **M**，选好起终点，点击“开始漫步”。橙色路线由模型路网计算。点击地图右下角的加号放大路口，拖动地图查看沿途建筑。你可以在小地图中看自己的位置和朝向，也可以点开它重新规划。

[![若海桥连通海琴楼群和西岸步道，图中为模型路线](docs/assets/route.svg)](https://lichh53.github.io/sysu-zhuhai-3d/?walk=1&to=14#walk)

| 推荐漫步 | 沿途 |
| --- | --- |
| [校门 → 逸仙大道](https://lichh53.github.io/sysu-zhuhai-3d/?walk=0&to=6#walk) | 从示意门楼出发，经若海北岸，穿过公共教学楼下的通道，进入山谷。 |
| [海琴楼前 → 博物馆（规划）](https://lichh53.github.io/sysu-zhuhai-3d/?walk=1&to=14#walk) | 从沿海的红楼出发，走过若海桥，到达规划馆舍东侧。 |
| [隐湖 → 南门方向](https://lichh53.github.io/sysu-zhuhai-3d/?walk=7&to=10#walk) | 绕过音乐厅，经现用图书馆前方，沿慧池和若海之间的道路向南。 |

自动漫步可用 1×、2×、4×，按空格暂停或继续。拖动环视会暂停，按 WASD 或拖动摇杆可接管移动。路线时长仅按模型内的速度估计。模型为非官方示意，不提供实地通行建议。

## 教学楼南北两端的场馆

[中山大学珠海校区地图（2024 年 10 月）](https://www.sysu.edu.cn/images/map-zhuhai-2024-10.jpg)把两座圆形馆舍列为规划项目。片中 00:25 拍到的是北侧的 206。点击下图可在三维场景中对照。

| 北 · 206 图书馆（规划） | 南 · 203 博物馆（规划） | 南门附近 · 202 图书馆（现用） |
| --- | --- | --- |
| [![槿园运动场以西，教学楼北端](docs/assets/v5.jpg)](https://lichh53.github.io/sysu-zhuhai-3d/?view=5) | [![教学楼南端的圆形建筑](docs/assets/v12.jpg)](https://lichh53.github.io/sysu-zhuhai-3d/?view=12) | [![朝南门展开的 V 形建筑](docs/assets/v13.jpg)](https://lichh53.github.io/sysu-zhuhai-3d/?view=13) |

规划标注沿用所引校图，不代表最新施工进度或开放状态。各地点的地图编号及核对依据见[地名对照](REFERENCES.md)。

## 影片路线

| [00:05 · 校门（示意）](https://lichh53.github.io/sysu-zhuhai-3d/?shot=1#film) | [00:10 · 海琴楼群](https://lichh53.github.io/sysu-zhuhai-3d/?shot=2#film) |
| --- | --- |
| ![从广场走近校门](docs/assets/atlas-1.jpg) | ![从海琴楼拱廊升至屋檐](docs/assets/atlas-2.jpg) |
| [00:15 · 若海](https://lichh53.github.io/sysu-zhuhai-3d/?shot=3#film) | [00:20 · 公共教学楼](https://lichh53.github.io/sysu-zhuhai-3d/?shot=4#film) |
| ![临湖红楼和水中倒影](docs/assets/atlas-3.jpg) | ![公共教学楼与操场](docs/assets/atlas-4.jpg) |
| [00:25 · 图书馆（规划）](https://lichh53.github.io/sysu-zhuhai-3d/?shot=5#film) | [00:30 · 山谷望海](https://lichh53.github.io/sysu-zhuhai-3d/?shot=6#film) |
| ![教学楼北端的规划图书馆](docs/assets/atlas-5.jpg) | ![从教学楼向海面眺望](docs/assets/atlas-6.jpg) |

[![00:35 · 夕照下的校园全景](docs/assets/atlas-7.jpg)](https://lichh53.github.io/sysu-zhuhai-3d/?shot=7#film)

## 在本地运行

```sh
git clone https://github.com/lichh53/sysu-zhuhai-3d.git
cd sysu-zhuhai-3d
python3 -m http.server 8136 --bind 127.0.0.1 --directory docs
```

用支持 WebGL 2 的浏览器打开 [本机预览](http://127.0.0.1:8136/)。修改网页时执行 `npm ci`、`npm test` 和 `npm run build`。

- [生成指南](GUIDE.md) 包含建模、GLB 导出、相机分镜、配乐和视频编码的操作方法。
- [建模依据](REFERENCES.md) 说明地图、建筑参考和简化之处。
- [参与校正](CONTRIBUTING.md) 介绍如何反馈机位或建筑问题。

## 说明与致谢

模型参考校方公开资料人工绘制。校门、立面、地形、树木与周边街区经过简化，部分场馆按校园立体图表达。模型不能代替实地导航或测量。

感谢 [quanfeifan/sysu-shenzhen-3d](https://github.com/quanfeifan/sysu-shenzhen-3d) 提供校园可视化的设计思路。珠海校区的模型、导览、分镜和配乐在本项目中独立制作。[Three.js 许可](licenses/three.txt)。
