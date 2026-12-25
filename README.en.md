<p align="center"><a href="README.md">简体中文</a>　 / 　<b>English</b></p>

![Wenjiang at Dawn · A relief of the Chengdu campus](docs/images/wenjiang.svg)

<p align="center">
  <a href="https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU_V07_1080p.mp4"><b>▶　Campus film · 40 s</b></a>　 ·
  <a href="https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/Roof_V07_1080p.mp4">Rooftops · 6 s</a>　 ·
  <a href="https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU-Wenjiang-V07-Blender.zip">Download the Blender files</a>
</p>

# Sichuan Agricultural University · Wenjiang at Dawn

The camera rises over the lettering at the East Gate on Huimin Road. It follows the campus axis, passes the student club stalls beneath the bridges of Building 4, then turns toward clouds reflected in the library façade.

This independent architectural study explores the Chengdu campus in Wenjiang at two scales. From above, the roads connect the teaching blocks, residences and athletics field. At walking height, railings, signs and tree shade set the scale. I built the scene in **Blender with Python** and rendered it in **EEVEE**.

[![The library forecourt · Download the 40-second campus film](docs/images/S566.jpg)](https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU_V07_1080p.mp4)

*00:23.5　The library forecourt. Select the frame to download the film in 1080p.*

## 01　From the skyline to the courtyard

| ![Aerial view](docs/images/S79.jpg) | ![Gate](docs/images/S166.jpg) |
| :--- | :--- |
| **00:00**　An aerial view of the teaching blocks, field and residences | **00:06**　East Gate · Lettering and flower beds |
| ![Building 4](docs/images/S443.jpg) | ![Avenue](docs/images/S817.jpg) |
| **00:18**　Building 4 · Student clubs beneath the bridges | **00:30**　From the athletics track to the tree-lined avenue |

<details>
<summary><b>Open the detail plates　/　Façades, gardens and rooftops</b></summary>

![Bridges, façade details and public spaces](docs/images/Campus_Details.jpg)

![Seating and pocket gardens](docs/images/Gardens.jpg)

![Masts, water tanks and rooftop equipment](docs/images/Roofscape.jpg)

</details>

The **40-second campus film** has 14 shots in seven chapters, with music and ambient sound. The separate **six-second silent study** spends three seconds circling Xikang Building before cutting to the rooftop of Building 5. Both films were rendered at 1920 × 1080 and 24 fps.

## 02　Explore the scene

1. Download the [V07 Blender archive](https://github.com/moramxin/SICAU-Digital-Campus/releases/download/v0.7.0/SICAU-Wenjiang-V07-Blender.zip) and extract both `.blend` files into the same directory. The archive is enough to explore the model.
2. Open `SICAU_Wenjiang_V07.blend` in **Blender 5.3.1**. The film starts at frame 1. Timeline markers identify the camera cuts. Use Numpad `0` for camera view and `F12` to render a frame.
3. Switch to the scene beginning with `02`. Step through frames **433–455** with the arrow keys to visit 23 still cameras. Both scenes share the same geometry.
4. Open `SICAU_V07_Roof.blend` to edit the two rooftop cameras on frames 433–576. It links to the main project by relative path.

## 03　Render a frame

Clone this repository and extract the Blender archive into its root. With `blender` on your PATH, run the following command from that directory to render the bridges at Building 4.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 SICAU_Wenjiang_V07.blend -P Source/work/v07/test.py -- full 443
```

The result is a 3840 × 2160 image at `Stills/EEVEE_0443.png`. Substitute `166` for the East Gate, `566` for the library or `817` for the avenue. The [production notes](Final_1080p/Source/渲染说明.md) cover the complete frame sequences and encoding options.

## 04　Inside the model

| Layer | Implementation |
| --- | --- |
| Site | [Local coordinates](Source/refs/01_Plans/site_m.json) in metres place the origin at the East Gate. The plan contains 54 building footprints and 40 road centre lines. Gold highlights the teaching buildings, library and Wheat Cube in the header. |
| Architecture | [Python scripts](Source/work/v07/) distribute façade components, air conditioners and pipes by floor and bay. Separate modules add footpaths, bridges, planted beds and seating. |
| Atmosphere and cameras | [Morning light](Source/work/v07/air.py) combines low-level volumetric scattering with distance haze. The edit retains Bézier camera paths, NLA, depth of field and motion blur. |
| Rendering | The [production script](Final_1080p/Source/master.py) uses 32 temporal samples and writes 16-bit RGB PNG sequences. |

> **Reproducibility**　The V07 release supports editing and re-rendering. The archived `build.py` applies incremental changes to a V06 scene and depends on fonts. Running it on the finished V07 model would duplicate work. The earlier scene and reference photographs are excluded.

Independent study, unaffiliated with the university. Heights, equipment, events and landscaping include artistic interpretations. This model is unsuitable for surveying or construction. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Selected materials and skies by [Poly Haven](https://polyhaven.com/license) · CC0.

[Downloads and checksums](https://github.com/moramxin/SICAU-Digital-Campus/releases/tag/v0.7.0)　·　[Rendering and encoding](Final_1080p/Source/渲染说明.md)　·　[Data and usage notes](CREDITS.md)
