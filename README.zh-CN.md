# world.execute(me); — 一支"只靠一首歌生成"的 MV

![poster](docs/poster.jpg)

这支 MV **不是一帧一帧手K出来的**。一条 DSP 流水线分析了一首歌和一份歌词文件，
产出了一部 3 分 32 秒的影片，其中每一个与时间有关的事件——节拍网格、段落边界、
数学段的八张图、歌手念出每一个数字的时刻、系统停机的那一帧——都是**测量出来的**，
不是谁敲进去的数字。

| | |
|---|---|
| 分辨率 / 帧率 | 1920×1080 · 60 fps |
| 时长 | 211.983 s · 12 719 帧 |
| 视频 | H.264 High，19.8 Mbit/s |
| 音频 | AAC-LC，44.1 kHz，立体声 |
| 节拍对齐 | 中位 **−0.1 ms**，96.5 % 在 ±50 ms 内 |
| 歌词对齐 | 中位 **−0.013 s**，73.8 % 在 ±0.25 s 内 |
| 情感曲线 | 动态范围 51.7，无空帧 |
| 屏幕上的中文字符 | **0** |
| 质量门 | 7 类检查，0 error，0 craft 告警 |

<table>
<tr>
<td><img src="docs/still-maths.jpg" alt="数学段"></td>
<td><img src="docs/still-count.jpg" alt="数数段"></td>
</tr>
<tr>
<td align="center"><em>数学段是一笔一笔<em>画</em>出来的</em></td>
<td align="center"><em>数字落在歌手实际起拍的那一拍</em></td>
</tr>
</table>

---

## 这部片子必须遵守的规矩

| 规矩 | 怎么落实 |
|---|---|
| 屏幕上一律英文 | 双语 LRC 的中文行整条丢弃（85 行）；审计必须扫出 **0** 个汉字 |
| 不把中文歌词"翻译"成字幕 | 89 条字幕全部取自 LRC 自带的英文轨 |
| **不许写死任何数字** | BPM、拍点、段落、静音、歌词偏移、人声起音，全部由分析阶段产出 |
| GSAP 只用绝对秒 | 每个 tween 都落在分析出的时间点上；没有相对时序、没有累加 |
| 真频谱 | 音轨经 `OfflineAudioContext` 渲染，`AnalyserNode` 取 16 个频段驱动 3000 粒��� |
| GLSL 写在独立的 script 标签里 | 每个着色器一个 `<script type="x-shader/x-vertex">` |
| 不引框架、不建构建步骤 | 纯 HTML + GSAP + Three.js（UMD）——打开就能跑 |
| 永不询问、永不等待 | 每一个决定都附带证明它的那个度量 |

---

## 流水线

```
   world.execute(me);.aac ─┐
                           ├─► analyze-beatgrid.py ─► beatgrid.json（BPM、拍点、强拍、
   world.execute(me);.lrc ─┘        STFT → 梳状滤波测速 →        起音、段落、静音、
                                    DP 相位 → 起音吸附            能量、频谱）

   world.execute(me);.lrc ─► parse_lyrics.py ─► lyrics_en.json（只留英文）
                                    │
                                    ├─► align_lyrics.py   （人声频带互相关；数数句与
                                    │                     最后一句逐词对齐到人声起音）
                                    ├─► build_assets.py          ─► mv/assets/beatgrid.js、lyrics.js
                                    ├─► build_counting_events.py ─► work/events.json
                                    ├─► build_events.mjs         ─► mv/compositions/events.html
                                    ├─► build_captions.mjs       ─► mv/compositions/captions.html
                                    └─► sync_math.py             ─► mv/compositions/stage.html
                                                                  mv/compositions/overlay.html
                                                                  （数学计划只有一个 JSON）

   hyperframes check --json ─► 7 类质量检查
   hyperframes render --gpu ─► render/video.mp4（VideoToolbox 硬件编码）
   ffmpeg 合成 + AAC 重编   ─► output.mp4
   verify_output.py / verify_visual.py / audit_cjk.py / test_mathstate.js ─► 证据
```

`mv/compositions/` 下的每一个文件都是**构建产物**。要改，请改 `work/` 里的生成器，
不要手改 HTML。

---

## 快速开始

```bash
git clone <本仓库>
cd world.execute-me

# 1. 原始素材不在仓库里（那是作者自己的录音）——把两个文件放到仓库根目录：
#      world.execute(me);.aac
#      world.execute(me);.lrc

python3 -m pip install -r requirements.txt   # numpy + Pillow

make prepare      # 解码原始音频并跑分析阶段（只需一次）
make build        # 重新生成所有产物
make check        # lint + 质量门
make test         # 数学段状态机单元测试
make render       # M1 Pro 上约 5 分钟（GPU 编码）
make mux          # → output.mp4
make verify       # 节拍对齐、歌词同步、情感曲线、中文审计
```

环境要求：Python 3.11+（numpy、Pillow）、Node 18+、`ffmpeg`，
以及 [HyperFrames](https://hyperframes.studio) CLI（脚本用 `npx` 自动获取）。
依赖装好之后就不需要联网了——渲染过程完全本地。

---

## 仓库结构

```
.
├── README.md / README.zh-CN.md   本文件与英文版
├── design.md                      导演对这首歌的读解与视觉方案
├── making-of.md                   完整制作日志：7 轮往返、12 个坑、全部实测数据
├── docs/                          影片截图
├── beatgrid.json                  分析产物（拍点、强拍、起音、段落、静音）
├── lyrics_en.json                 对齐后的 89 条英文歌词
├── mv/                            HyperFrames 工程
│   ├── index.html                 根合成：4 个场景 + 音轨
│   ├── compositions/
│   │   ├── stage.html             WebGL 舞台（Three.js r160、GLSL、数学绘图、后处理）
│   │   ├── overlay.html           标题卡、启动日志、数学批注、故障卡、HUD
│   │   ├── events.html            58 个系统读数：面板、条形图、波形、大数字
│   │   └── captions.html          89 条字幕
│   └── assets/                    gsap、three、分析数据、音轨
├── work/                          全部工具、探针与验证器（见 making-of.md §11）
├── Makefile                       流水线
├── requirements.txt
└── LICENSE                        代码 MIT；歌曲不在仓库内
```

---

## 四个场景

| 场景 | 内容 |
|---|---|
| `#stage` | WebGL 舞台：背景着色器、3000 个由频谱驱动的粒子、可变形的核心、数学绘图，以及后处理链（切片撕裂、色散、泛光、扫描线、颗粒、暗角、故障洗白） |
| `#events` | 系统读数层：终端面板、条形图、呼噜波形、绘图纸、记忆图、大号动感数字 |
| `#overlay` | 标题卡、启动日志、15 条数学批注、故障卡、演出边框、版权与实时 HUD |
| `#captions` | 89 条英文字幕——一层不改变构图中心的叠加层 |

---

## 怎么验证

| 工具 | 证明什么 |
|---|---|
| `hyperframes check --json` | 7 类检查：lint、runtime、layout、motion、contrast、craft、audio |
| `work/test_mathstate.js` | 数学段状态机：8 张图的画/停/擦、图间纸面必须空、笔只在落笔时移动、15 条批注与 8 条读数的窗口必须与其图形一致 |
| `work/verify_visual.py` | 歌词同步（互相关）、情感曲线、空帧——**权威** |
| `work/verify_output.py` | 封装、时长、音画差、节拍对齐 |
| `work/audit_cjk.py` | 渲染工程内的汉字数必须为 0 |
| `work/cdp_*.js` | 无头 Chrome 里的真实运行时：DOM 与 `window.__HF_*` 状态 |
| `work/probe_*.py` | **在成片上**做的像素测量：白色绘图点在哪、数字何时亮、核心轮廓多宽 |

全部实测表格、七轮制作史，以及让这部片子第一次做错的十二个坑，都写在
[making-of.md](making-of.md) 里。

---

## 可复现性

这条流水线是用"把仓库克隆到一个干净目录、放进原始音频与歌词、跑完整条链"的方式验证的：

```bash
git clone <本仓库> && cd repo
make prepare && make build && make check && make test
make render && make mux && make verify
```

重建出来的影片与交付的母版**逐像素相同**——每个采样帧的相关系数都是 1.0000，
没有���个像素的差值超过 24 级；验证器给出的数字也完全一致：歌词同步中位 −0.013 s、
±0.25 s 内 73.8 %、情感动态范围 51.7、无空帧、无中文。

这次验证抓出了两个真 bug，都已修掉：

* `work/sync_math.py` 每跑一次就给每条数学批注**追加**一份 style 属性，
  于是仓库里的文件永远和重新构建出来的不一致，每次构建还会胖 373 字节。
  现在它重建整个开标签，连续两次构建逐字节相同。
* 验证器依赖手工生成的 `work/out_audio.wav`；现在它们自己从交付文件里抽音频，
  仓库里不再有任何手工中间产物。

---

## 致谢

* **[HyperFrames](https://hyperframes.studio)** —— HTML 转视频的流水线（CLI 0.8.223+）
* **[Three.js](https://threejs.org)** r160 —— WebGL 舞台
* **[GSAP](https://gsap.com)** 3.14.2 —— 时间线
* 歌曲与歌词是作者本人的作品

## 许可

代码采用 MIT（见 [LICENSE](LICENSE)）。歌曲与歌词不在仓库内，也不适用该许可。
