# 从场景到短片

## 浏览已有成果

克隆后，在项目目录执行以下命令即可通过 [本机预览](http://127.0.0.1:8136/) 访问已经构建的网页。页面通过 HTTP 读取 glTF 和碰撞数据，双击 HTML 会受到浏览器的本地文件限制。

```sh
python3 -m http.server 8136 --bind 127.0.0.1 --directory docs
```

需要 WebGL 2 和支持 DecompressionStream 的现代浏览器。图册、短片可独立访问。网站使用相对路径，不需要地图服务密钥或第三方 CDN。GitHub Pages 发布目录为 main 分支下的 docs。

## 修改网页

```sh
npm ci
npm test
npm run build
npm start
```

以 Node.js 26 和 npm 11 测试。编辑 src 下的源文件，构建会同步到 docs，保留已生成的模型、图册和短片。坐标约定如下。

| 使用场景 | 坐标顺序 |
| --- | --- |
| Python 校园绘制、影片分镜 | 向东、向南、向上 |
| Three.js 机位和 GLB | 向东、向上、向南 |
| Blender 场景 | 向东、向北、向上 |

## 重建模型

可选步骤，在单独的 Python 环境中安装 requirements.txt。原始场景生成使用 NumPy 2.5、SciPy 1.18 和 Pillow 13。输出集中在 .work 目录。Chrome 测试和更新缩略图需要 Playwright。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 model/landscape.py
python3 model/export.py
```

输出包括 .work/Zhuhai.glb、docs/assets/campus.bin 和建筑占地数据。校园底图通过程序绘制，GLB 中嵌入了地面贴图和校名匾额。林冠使用 EXT_mesh_gpu_instancing。使用支持该扩展的软件打开模型，或在网页版的帮助面板直接下载 GLB。

校名纹理已包含在仓库中。重制时可以向 `python3 model/sign.py` 传入本机中文字体文件的路径，在导出前执行。仓库没有附带系统字体。

## 渲染与声音

用 Blender 5.2 Cycles 测试。按本机配置使用支持后台模式、禁用自动执行且会在 Python 报错时退出的 Blender 命令行入口。以下示例使用 blender-cli。先生成模型，再试拍，最后才是整片渲染。

```sh
blender-cli --python "$PWD/film/campus.py" -- 1 180 300 420 540 660 780 960
blender-cli --python "$PWD/film/campus.py" -- full save all
```

无参数时默认用 CPU 输出各段中间帧的小样。在已配置 Metal 的 Mac 上，可以在双横线后加入 gpu 使用 Metal。save 把两张贴图打包进 .work/Zhuhai-40s.blend。all 按 1 至 960 逐帧输出 PNG 并跳过已有帧；修改模型或调色后，请将旧帧目录改名再渲染。建议准备 8 GB 以上临时空间。

每个镜头 120 帧，每秒 24 帧。film/shots.json 的条目依次记录中文名、英文名、相机起止位置、目标起止位置、焦距和雾效分组参数。不同镜头之间直接切换。两段环绕镜头按角度和半径调整位置。配乐共 16 小节，每分钟 96 拍，每两个小节切换一个镜头。

安装带 libx264 和 AAC 编码器的 FFmpeg 后运行以下命令。字幕默认使用 macOS 的宋体和 Arial，可通过 TITLE_FONT 和 LABEL_FONT 环境变量设置本地字体路径。

```sh
python3 scripts/check_frames.py
python3 film/score.py
python3 film/stills.py
python3 film/finish.py master
python3 film/finish.py short
python3 film/finish.py web
python3 scripts/check_media.py
```

检查脚本会标出低对比度、黑块或帧间突变。可使用单帧模式复拍并核对预览，再替换对应帧。

母版和十秒剪辑分别写到 .work/Zhuhai-40s.mp4 和 .work/Zhuhai-10s.mp4。网页版写到 docs/assets/zhuhai.mp4。Blender 工程只包含三维动画，双语标题和配乐在后期合成。十秒版从四段取景并使用单独的四小节乐句。

## 交互检查

保持本机预览服务运行，在另一个终端执行。网页检查访问 127.0.0.1，并将截图放入 .work/web。缩略图脚本会更新 docs/assets 中的 20 张机位图。

```sh
python3 -m playwright install chromium
python3 scripts/check_web.py http://127.0.0.1:8136/ movie
python3 scripts/check_pages.py
python3 scripts/check_places.py
python3 scripts/thumbnails.py
```
