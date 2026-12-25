<p align="center"><b>简体中文</b>　 / 　<a href="README.en.md">English</a></p>

![温江雾晨 · 四川农业大学成都校区建筑轴测示意](docs/images/wenjiang.svg)

<p align="center">
  <a href="https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU_V07_1080p.mp4"><b>▶　校园漫游 · 40 s</b></a>　 ·
  <a href="https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/Roof_V07_1080p.mp4">屋顶近景 · 6 s</a>　 ·
  <a href="https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU-Wenjiang-V07-Blender.zip">下载 Blender 工程</a>
</p>

# 四川农业大学成都校区 · 温江雾晨

清晨，从惠民路越过校名石刻，沿中轴进入校园。走到四教，镜头从连廊下穿过，掠过社团摊位，转向映着云层的图书馆。

这是一次独立的建筑可视化练习。我用 **Blender、Python 和 EEVEE** 搭建温江校区，把同一组建筑放在两种距离下观察。航拍看楼群和街道的关系，近景看人行尺度下的招牌、栏杆和树荫。

[![图书馆门前广场 · 点击下载 40 秒校园漫游](docs/images/S566.jpg)](https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU_V07_1080p.mp4)

*00:23.5　图书馆门前。点击画面下载 1080p 主片。*

## 01　从空中到廊下

| ![校区全景](docs/images/S79.jpg) | ![入口](docs/images/S166.jpg) |
| :--- | :--- |
| **00:00**　从高空看教学区、操场和公寓 | **00:06**　惠民路 · 东门石刻与花坛 |
| ![四教连廊](docs/images/S443.jpg) | ![林荫路](docs/images/S817.jpg) |
| **00:18**　第四教学楼 · 连廊下的社团摊位 | **00:30**　从跑道转入林荫路 |

<details>
<summary><b>展开细节图册　/　立面、游园与屋顶</b></summary>

![连廊、外机和活动空间](docs/images/Campus_Details.jpg)

![树荫坐台和教学区小游园](docs/images/Gardens.jpg)

![通信塔、水箱与屋面设备](docs/images/Roofscape.jpg)

</details>

主片共 **14 个镜头、7 个章节**，以 24 fps 播放 960 帧，配有音乐和环境声。独立的 6 秒无声短片分两段拍摄，前三秒环绕西康楼，后三秒移向五教屋顶。两段影片均为原生 1920 × 1080。

## 02　打开场景

1. 下载 [V07 模型包](https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU-Wenjiang-V07-Blender.zip)，解压时保持两份 `.blend` 在同一目录。只想浏览模型，下载模型包即可。
2. 用 **Blender 5.3.1** 打开 `SICAU_Wenjiang_V07.blend`。主场景从第 1 帧开始，时间线标记可定位各段相机。按小键盘 `0` 进入相机，`F12` 渲染当前帧。
3. 切换到以 `02` 开头的场景，在第 **433–455** 帧用左右方向键查看 23 个固定机位。两个场景共享模型，适合对照同一处细节。
4. 单独打开 `SICAU_V07_Roof.blend` 可编辑屋顶短片的两台相机。它通过相对路径引用主工程，时间范围为第 433–576 帧。

## 03　复现一张画面

克隆本仓库，再将模型包解压到仓库根目录。确认 `blender` 可从命令行运行。在根目录执行下面一行，即可用 EEVEE 重渲染四教连廊。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 SICAU_Wenjiang_V07.blend -P Source/work/v07/test.py -- full 443
```

输出为 `Stills/EEVEE_0443.png`，分辨率 3840 × 2160。把 `443` 换成 `166`、`566` 或 `817`，可分别查看东门、图书馆或林荫路。全片渲染参数与编码命令见 [制作说明](Final_1080p/Source/渲染说明.md)。

## 04　模型从哪里来

| 层次 | 实现方式 |
| --- | --- |
| 校园骨架 | [局部米制坐标](Source/refs/01_Plans/site_m.json) 以东门为原点，包含 54 个建筑轮廓和 40 条道路中心线。页眉的金色体块突出教学楼、图书馆和麦立方。 |
| 建筑与景观 | [建模脚本](Source/work/v07/) 按开间和楼层布置窗间构件、空调与立管，再补充连桥、步行支路、树池和坐凳。 |
| 光影与镜头 | [晨雾和灯光](Source/work/v07/air.py) 结合近地体积散射与远景雾层。主片保留贝塞尔路径、NLA、景深和运动模糊。 |
| 出片 | [正式渲染脚本](Final_1080p/Source/master.py) 以 32 次时域采样输出 16 位 RGB PNG 序列。建模和输出脚本分开维护。 |

> **复现范围**　下载 V07 即可浏览、编辑和重渲染。归档的 `build.py` 是 V06 到 V07 的增量建模流程，依赖旧版场景与字体。请勿在 V07 成品上重复叠加。旧版工程和原始参考照片未随仓库发布。

个人作品，非校方发布。楼高、设备、活动与园林含艺术推演，请勿用作实测或施工资料。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。部分材质与天空来自 [Poly Haven](https://polyhaven.com/license) · CC0。

[下载与校验值](https://github.com/moramxin/SICAU-Digital-Campus/releases/tag/v0.7.0)　·　[渲染与编码](Final_1080p/Source/渲染说明.md)　·　[数据与使用说明](CREDITS.md)
