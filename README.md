<div align="center">

# KenFlow Open Edit · AI 全自动剪辑开源引擎

### 放进素材，一句话全自动出成片（支持豆包工作 / Codex / Claude Code / Cursor）

**作者：司马涛肯（抖音 / B站 / 视频号：司马涛肯）**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Templates: 100 Open Source](https://img.shields.io/badge/Templates-100%20Real%20TSX-52e5a8.svg)](templates/)
[![Engines: FFmpeg + OpenFilm](https://img.shields.io/badge/Engines-FFmpeg%20%2B%20OpenFilm-38bdf8.svg)](kenflow-open-edit/references/04_OpenFilm与FFmpeg及Remotion引擎分工指南.md)

[🌐 访问 KenFlow 官网](https://kenflow.ai-yundian.com) · [⚡ 60 秒在线一键成片（免装环境）](https://kenflow.ai-yundian.com/create) · [📦 往期免费工具下载区](https://kenflow.ai-yundian.com/resources) · [🚀 专业版 / 旗舰版](https://kenflow.ai-yundian.com/pricing)

</div>

---

> 💡 **纯新手不想配 Python / FFmpeg？**
> 本开源仓库是喂给电脑 AI 助手（豆包工作 / Codex / Claude Code / Cursor）运行的**本地插件与源码包**（用自己电脑算力，永久免费不限次）。
> 如果你只想在浏览器里输入一句话、点一下鼠标 **60 秒直接出 1080p 高清成片**，请直接打开官网 **[在线成片工作台](https://kenflow.ai-yundian.com/create)**（新账号免费试玩，还支持 40% 推广分佣）。

---

## ✨ 这套开源引擎能帮你做什么？

单靠纯文字提示词很难让 AI 稳定剪出好视频——大模型常常瞎编大字页、算错时间轴、剪吞字头，或导出死停 PPT。

**KenFlow Open Edit（v0.16）** 把实战打磨出来的 **1 份主执行 `SKILL.md` + 6 份去 PPT / 口播节奏干货卡 + 6 个本地自动化脚本 + 10 个 CC0 短音效 + 100 套真实开源动效模板源码** 打包在一起，让任何本地 AI 智能体 3 分钟就能跑通整条成片闭环：

1. **真人口播全自动剪辑（横屏 16:9 & 竖屏 9:16 通用）**
   - 自动检测并剪掉拖沓死气口与卡壳重说（保留自然换气与人味儿，切点自带字头字尾缓冲防吞字）；
   - 按 **口播 5 选 1 节奏铁律** 自动排布：普通白字幕呼吸感 + `0.15s` 无框冲脸大字 + 画面推近 `1.15×` + `sfx/` 卡点短音效 + 90 套 2D 透明贴片 + 10 套 2.5D 立体高光镜头；
   - 自动严守抖音 / 小红书 / B站横竖屏安全区，绝不遮挡人脸与底部互动栏；
   - **FFmpeg（短平快直出 MP4）+ OpenFilm（3 分钟以上复杂多轨长片直出 MP4）** 双引擎全自动成片，并自动抽帧生成 3×3 审看拼图防黑屏死停。
2. **文稿 / 动画短片全自动 5 步出片（兼容普通网页 / 手机豆包）**
   - 真实检索 100 套开源模板 → 过防 PPT 硬闸门校验 → 批量高清渲染 → FFmpeg 自动拼片混音 → 抽帧自检；
   - 就算只有普通网页/手机版豆包，让豆包输出标准分镜 JSON 后拖到 `01_一键出片.cmd` 照样 10 秒跑出成品 MP4。
3. **随仓附带 100 套真实可编辑动效模板源码（零缩水）**
   - `templates/2d-overlays/`：**90 套 `OP-*` 高频 2D 口播贴片与数据图表源码**（React / Remotion TSX + 完整 `core/` 辅助库，MIT 协议）；
   - `templates/2.5d-scenes/`：**10 套 `SC-*` 2.5D 立体运镜与产品展示模板源码**（含 `Ink Press` 完整工程与 9 款精选 2.5D 镜头卡 + `_fixtures/`，Apache-2.0 协议）；
   - 全部已编入中文检索库 `kenflow-open-edit/catalog/open_100_catalog.json`（每条均带 `template_path` 源码直达路径），AI 搜到即可直接读码改字渲染。

---

## 📁 仓库目录结构

```text
kenflow-open-edit/
├── 00_一键检测环境.cmd                  # Windows 双击检测 Python / Node / FFmpeg / Whisper
├── 01_一键出片.cmd                      # Windows 10 秒跑通自带演示片（也支持拖入自定义 JSON）
├── 00_先读我_3分钟跑通一句话自动剪辑.md
├── kenflow-open-edit/                   # 核心 AI 剪辑 Skill（直接拖给豆包工作 / Codex / Claude）
│   ├── SKILL.md                         # 主执行说明书（含工具自动安装清单与全流程红线）
│   ├── catalog/
│   │   ├── open_100_catalog.json        # 100 套真实模板中文检索索引（含 template_path）
│   │   ├── 100套开源组件清单.csv
│   │   └── 100套开源组件速查表.md
│   ├── references/                      # 6 份实战审美与口播节奏干货卡
│   │   ├── 01_去PPT感黄金三条铁律.md
│   │   ├── 02_2D与2.5D混搭升维公式.md
│   │   ├── 03_一句话起手指令与普通豆包用法.md
│   │   ├── 04_OpenFilm与FFmpeg及Remotion引擎分工指南.md
│   │   ├── 05_口播去口误与短停顿气口剪辑铁律.md
│   │   └── 06_口播5选1节奏与横竖安全区铁律.md
│   ├── scripts/                         # 6 个轻量自动化脚本（零黑盒）
│   │   ├── kenflow_silence_detect.py    # 口播气口检测与底剪
│   │   ├── kenflow_search.py            # 100 套真实开源模板中文检索
│   │   ├── kenflow_plan_check.py        # 分镜防 PPT 硬闸门校验
│   │   ├── kenflow_render.mjs           # 本地零依赖中文高清镜头渲染
│   │   ├── kenflow_assemble.py          # FFmpeg 全自动拼接、转场与人声响度混音
│   │   └── kenflow_motion_check.py      # 成片抽帧防黑屏/防死停自检
│   └── examples/                        # 演示分镜计划（文稿短片 + 口播计划）
├── templates/                           # 100 套真实开源动效模板源码
│   ├── 2d-overlays/                     # 90 套 OP-* 2D 动效源码 + core/ 公共库 (MIT)
│   └── 2.5d-scenes/                     # 10 套 SC-* 2.5D 立体场景源码 + _fixtures/ (Apache-2.0)
├── sfx/                                 # 10 个 CC0 无版权可商用口播短音效
├── LICENSE                              # MIT License (Copyright 司马涛肯 / KenFlow)
└── THIRD_PARTY_NOTICES.md               # 上游开源动效库合规授权声明
```

---

## 🚀 3 分钟快速开始

### 方式一：交给豆包工作 / Codex / Claude Code / Cursor（最省心，一句话全自动）

1. 克隆或下载本仓库 ZIP 并解压：
   ```bash
   git clone https://github.com/zhou293130/kenflow-open-edit.git
   ```
2. 打开 **豆包电脑版 → 切换「豆包工作」**（或 Codex / Claude Code / Cursor），把整个文件夹拖进对话框，发一句：
   > 请先读 `kenflow-open-edit/SKILL.md` 第 0 步，帮我自动检查电脑缺哪些工具（Python、Node.js、FFmpeg、faster-whisper），缺什么直接帮我装好。
3. 把一段 10 秒测试口播视频放进文件夹，再发一句：
   > 按 `kenflow-open-edit/SKILL.md` 把我这段口播全自动剪完：听写去拖沓气口和口误、底部配白字幕、重点句加无框冲脸大字和 `sfx/` 短音效并画面推近 15%、列举要点时从 `templates/` 100 套开源库挑透明贴片、高光段切 1 个 2.5D 动效，最后直接输出成品 MP4 并抽帧自检。

### 方式二：10 秒一键跑通演示片（命令行 / Windows 双击）

Windows 用户可直接双击 **`00_一键检测环境.cmd`** 和 **`01_一键出片.cmd`**，或在终端依次运行：

```bash
python kenflow-open-edit/scripts/kenflow_search.py --query "清单 数据" --limit 5
python kenflow-open-edit/scripts/kenflow_plan_check.py --plan kenflow-open-edit/examples/demo_plan.json
node kenflow-open-edit/scripts/kenflow_render.mjs --plan kenflow-open-edit/examples/demo_plan.json --out output/clips
python kenflow-open-edit/scripts/kenflow_assemble.py --plan kenflow-open-edit/examples/demo_plan.json --clips output/clips --out output/final_video.mp4
python kenflow-open-edit/scripts/kenflow_motion_check.py --video output/final_video.mp4 --out output/audit
```

---

## 🧭 KenFlow 完整产品生态对比

| 版本 | 适用人群 | 核心能力与素材体量 | 入口 |
| :--- | :--- | :--- | :--- |
| **开源免费版 Free（本仓库）** | 会用豆包工作 / Codex / Claude 的创作者与开发者 | 完整口播 & 动画全自动剪辑 Skill + 6 脚本 + 10 音效 + **100 套真实开源动效源码**（FFmpeg / OpenFilm 双引擎直出 MP4，永久免费不限次） | 本 GitHub 仓库 / [官网下载区](https://kenflow.ai-yundian.com/resources) |
| **在线一键成片（月卡 ¥19 起）** | 零配置小白、副业矩阵多号、不想装环境 | 浏览器输入一句话 **60 秒直出 1080p 成片**（2.5D 动效片 & AI 故事插画短片），免折腾本机环境，支持 40% 推广分佣 | [在线成片工作台](https://kenflow.ai-yundian.com/create) |
| **专业会员 Pro（¥298 买断）** | 口播带货与日更自媒体（横竖屏通用） | 包含免费版全部内容 + **500 套专业口播带货动效库** + **【独享】一键自动生成可编辑剪映专业版多轨草稿流** + 6 套行业剪映蓝图 + 专属答疑 | [升级 Pro](https://kenflow.ai-yundian.com/pricing) |
| **旗舰会员 Studio（¥1,866 买断）** | 专业自媒体、小团队与工作室 | 包含全部内容 + **2,201 套全库**（156 真 3D + 300 2.5D + 89 原创）+ **本地独立可视化 AI 审片台** + 35 份核心课与音频母带脚本 + VIP 陪跑 | [升级 Studio](https://kenflow.ai-yundian.com/pricing) |

---

## 👤 作者与交流

- **作者 / 维护者**：**司马涛肯（KenFlow）**
- **自媒体全网同名**：抖音 / B站 / 微信视频号搜索 **「司马涛肯」**
- **官方网站与免费工具库**：https://kenflow.ai-yundian.com
- **推广合伙人计划（40% 月卡 / 30% 买断返佣）**：https://kenflow.ai-yundian.com/affiliate

如果这个开源项目帮你省下了剪辑时间，欢迎点一颗免费的 **⭐ Star** 支持持续更新！

---

## 📄 开源许可

本仓库核心脚本、Skill 与文档采用 [MIT License](LICENSE) 开源；`templates/` 与 `sfx/` 下包含的上游开源模板与公共领域音效授权详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
