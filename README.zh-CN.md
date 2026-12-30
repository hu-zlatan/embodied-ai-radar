# 具身智能雷达 · Embodied AI Radar

**中英双语（[English](README.md) / 中文）、持续更新的具身智能与机器人学习全景图。**
人工核验的论文、代码、数据集、仿真器与硬件，配一句话要点；外加每天自动抓取并按主题标注的 arXiv 机器人新论文。

### 🌐 [打开网站 → embodied-ai-radar.com](https://embodied-ai-radar.com/?lang=zh)

[![Website](https://img.shields.io/badge/website-live-0f6fde)](https://embodied-ai-radar.com/?lang=zh)
[![Glama MCP Server](https://img.shields.io/badge/MCP-Glama-10b981)](https://glama.ai/mcp/servers/hu-zlatan/embodied-ai-radar)
[![Daily arXiv intake](https://github.com/hu-zlatan/embodied-ai-radar/actions/workflows/intake.yml/badge.svg)](https://github.com/hu-zlatan/embodied-ai-radar/actions/workflows/intake.yml)
[![Verified links](https://github.com/hu-zlatan/embodied-ai-radar/actions/workflows/verify.yml/badge.svg)](https://github.com/hu-zlatan/embodied-ai-radar/actions/workflows/verify.yml)
[![License: MIT + CC BY 4.0](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-lightgrey)](LICENSE-DATA.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshot-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/screenshot-light.png">
  <img alt="具身智能雷达网站截图" src="docs/screenshot.png">
</picture>

**当前规模：** 覆盖 12 大主题 2,070+ 精选条目、5,890+ 近期 arXiv 论文、890+ 开源代码仓库、33 个顶会/期刊与 44 家核心机构，每日自动更新。

**CoRL 2026（11 月 9–12 日，奥斯汀）：** [会议指南](https://embodied-ai-radar.com/venues/corl-2026-program.html?lang=zh)按日程与海报编号列出全部 687 篇录用论文，可筛选，附 arXiv 与代码链接，并收录 32 场研讨会。

**刚入门？** 跟着[入门路线](https://embodied-ai-radar.com/start.html?lang=zh)读：10 个阶段，从强化学习/模仿学习基础，到视觉运动策略、VLA、仿真、足式运动、世界模型，再到可以动手搭建的硬件，共 41 个精选条目，每条都有中英文要点。

## 特点

- **可信**：每个精选条目的 arXiv 编号都会与 arXiv 核对，所有链接每周由 CI 自动检查。
- **新鲜**：GitHub Action 每天抓取 cs.RO 新论文（以及 cs.CV / cs.LG / cs.AI / cs.CL 中的机器人相关论文）并按主题标注，自动出现在网站上。
- **极速与高密度交互**：任意页面按 `⌘K` / `Ctrl+K` / `/` 打开全局瞬搜，支持手动亮/暗双主题切换、**卡片 / Compact 紧凑视图**一键切换、双栏论文详情工作台与一键复制 BibTeX / Markdown，纯静态零外部依赖。
- **好找**：快速静态网站，支持即时搜索（可直接输入中文关键词，如“人形 强化学习”“触觉”，自动匹配英文论文）与筛选（主题 · 机器人形态：机械臂、灵巧手、人形、足式、无人机… · 已录用会议（CoRL、NeurIPS、IROS 等） · 精选/每日 · 是否有代码），手机友好。已被会议接收的论文还按会议汇总成页面，例如 [CoRL 2026](https://embodied-ai-radar.com/venues/corl-2026.html?lang=zh)（[全部会议/期刊](https://embodied-ai-radar.com/venues/index.html?lang=zh)）；每种机器人形态也有独立页面和 Atom 订阅，例如 [人形](https://embodied-ai-radar.com/robots/humanoid.html?lang=zh) · [灵巧手](https://embodied-ai-radar.com/robots/hand.html?lang=zh) · [四足](https://embodied-ai-radar.com/robots/legged.html?lang=zh)；还可以按机构浏览，例如 [英伟达](https://embodied-ai-radar.com/labs/nvidia.html?lang=zh) · [清华大学](https://embodied-ai-radar.com/labs/tsinghua.html?lang=zh) · [上海人工智能实验室](https://embodied-ai-radar.com/labs/shanghai-ai-lab.html?lang=zh)（[全部机构](https://embodied-ai-radar.com/labs/index.html?lang=zh)）。
- **双语**：每个精选条目都有中英文一句话要点，网站支持 EN / 中文 切换。
- **好引用**：网站上每篇 arXiv 论文均支持一键复制 BibTeX 与 Markdown，[`curated.bib`](https://embodied-ai-radar.com/curated.bib) 打包了全部精选论文（由 arXiv 元数据生成）。每个精选条目都有独立的双栏工作台详情页，例如 [LEAP Hand](https://embodied-ai-radar.com/e/arxiv-2309-06440.html)。
- **不只是数量**：每篇论文显示其代码的 GitHub 星数；登上 [Hugging Face Daily Papers](https://huggingface.co/papers) 的论文还会显示社区点赞数（▲）。搜索可按二者排序，首页分段榜单支持横滑查看 HF 热议、7 天升温与开源星标榜。
- **代码追踪**：[精选索引的全部开源仓库](https://embodied-ai-radar.com/code.html)集中在一页：GitHub 星标、本周新增、最后更新与检测到的许可证，可按主题和许可证筛选。
- **可复用 · AI Agent 原生友好**：全部精选数据可下载为 [`curated.json`](https://embodied-ai-radar.com/curated.json) 或 [`curated.csv`](https://embodied-ai-radar.com/curated.csv)（CC BY 4.0）；同时面向 AI 编程与科研 Agent 提供 [`llms.txt`](https://embodied-ai-radar.com/llms.txt) · [`latest.md`](https://embodied-ai-radar.com/latest.md) · [分片 JSON API](https://embodied-ai-radar.com/api/v1/manifest.json) · [Agent Skill (`SKILL.md`)](skill/SKILL.md) · [零依赖本地 MCP Server](scripts/radar_mcp.py)。

| 内容 | 更新频率 |
|---|---|
| 每日 arXiv 论文（[网站](https://embodied-ai-radar.com/feed.html?lang=zh) · [Atom 订阅](https://embodied-ai-radar.com/feed.xml)；每个主题也有单独的 Atom 订阅，如 [VLA](https://embodied-ai-radar.com/topics/vla.xml)） | 每天自动 |
| 精选索引（见下方与网站）· 从每日论文中挑选的精选（[Atom 订阅](https://embodied-ai-radar.com/picks.xml)，每天几篇，中英双语） | 每周多次 |
| [每周精选](digest/) | 每周 |

## AI Agent 与 MCP 接入

具身智能雷达内置**零依赖 stdio MCP Server**（`scripts/radar_mcp.py`，仅需 Python 3.10+ 标准库），并提供 [`llms.txt`](https://embodied-ai-radar.com/llms.txt)、[`latest.md`](https://embodied-ai-radar.com/latest.md)、[按月分片 JSON API](https://embodied-ai-radar.com/api/v1/manifest.json) 与 [`skill/SKILL.md`](skill/SKILL.md)，已收录于 [Glama MCP 目录](https://glama.ai/mcp/servers/hu-zlatan/embodied-ai-radar)。

- **内置 4 个工具**：`radar_search`（中英双语检索 2,000+ 精选与每日 arXiv 论文）、`radar_trending`（最新精选、HF 热门论文与飙升代码仓）、`radar_paper_detail`（按月分片秒查单篇论文详情）、`radar_daily_feed`（每日 arXiv `cs.RO` 新论文流）。

**Claude Desktop / Cursor / Claude Code 配置（本地零依赖运行）：**
```json
{
  "mcpServers": {
    "embodied-ai-radar": {
      "command": "python3",
      "args": ["/path/to/embodied-ai-radar/scripts/radar_mcp.py"]
    }
  }
}
```

**或通过 Gemini CLI 扩展一键安装：**
```bash
gemini extensions install https://github.com/hu-zlatan/embodied-ai-radar
```

## 精选索引

**推荐星级：** ⭐⭐⭐ 必读（每个主题最多一篇）· ⭐⭐ 强烈推荐 · ⭐ 推荐 · 无星 = 值得了解。每个主题先列出有星条目，再列最新精选，点击“查看全部”打开完整列表。由 [`data/curated/`](data/curated) 自动生成——请修改 YAML，而不是这些列表。

<!-- radar:start -->

[VLA 与机器人基础模型](#vla) · [操作与灵巧手](#manipulation) · [触觉与视触觉感知](#tactile) · [运动控制与人形机器人](#locomotion) · [世界模型](#world-models) · [导航与具身智能体](#navigation) · [感知、SLAM 与三维建图](#perception) · [规划、控制与安全](#control) · [机器人学习：强化学习与模仿学习](#learning) · [仿真与 Sim-to-Real](#sim) · [数据集与基准](#datasets) · [硬件与开源机器人](#hardware)

<a id="vla"></a>
### VLA 与机器人基础模型

_视觉-语言-动作模型与通用机器人策略。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/vla.html)

- ⭐⭐⭐ **[π0: A Vision-Language-Action Flow Model for General Robot Control](https://arxiv.org/abs/2410.24164)** (2024) — VLM 主干加流匹配动作专家，跨多种机器人训练，能完成叠衣服等长时程灵巧任务。 · [代码](https://github.com/Physical-Intelligence/openpi)
- ⭐⭐ **[$η_0$: On the Emergence of Robot Use Capabilities in Agentic Models](https://arxiv.org/abs/2612.40976)** (2026) — 基于统一接口 OpenETA 的 27B 具身代理模型 η0：仅用 2,083 条 LIBERO 仿真轨迹微调即令 RoboCasa 由 25.0% 升至 50.4%；完整模型在 LIBERO 达 88.5%、改任务 LIBERO-Pro 达 81.0%（VLA 仅 0–0.8%），Franka 真机 29/30 并零样本控双臂 Piper。 · [代码](https://github.com/OpenMOSS/OpenETA) · [项目页](https://openmoss.ai/OpenETA/index.html)
- ⭐⭐ **[A Pragmatic VLA Foundation Model](https://arxiv.org/abs/2601.18692)** (2026) — LingBot-VLA：Apache-2.0 开源的基础模型，用九种双臂构型约 2 万小时真实数据训练，并在四个平台各 100 项任务上评测；代码、基座模型和评测数据一并开放。 · [代码](https://github.com/Robbyant/lingbot-vla) · [项目页](https://technology.robbyant.com/lingbot-vla)
- ⭐⭐ **[Bringing π₀.₅ to 60 Hz: Real-Time Inference for Dynamic Dexterous Manipulation](https://arxiv.org/abs/2612.42549)** (2026) — 通过单时钟同步感知-推理-控制与低延迟控制器，在单卡 RTX 5090 上将 π₀.₅ 实时重规划推至 60 Hz（推理 9.64 ms、端到端 25.2 ms），仅凭 SFT 在 23,414 次双灵巧手抛接测试中达 99.7%。
- ⭐⭐ **[DirectAct: Action Experts Can Just Predict the Action Chunk without Denoising](https://arxiv.org/abs/2612.29037)** (2026) — 让 VLA/WAM 动作专家直接从零嵌入一步预测动作块，省去多步去噪迭代；动作专家提速 7.7–9.5 倍，在 LIBERO、RoboTwin 及四项真机 Franka 任务上与十步 Flow Matching 持平。 · [代码](https://github.com/iPPLab/DirectAct)
- ⭐⭐ **[Embo-Harness: Towards Understanding Frontier-Model-as-Policy Harness](https://arxiv.org/abs/2611.31201)** (2026) — 系统研究前沿模型直接作策略的闭环框架四要素（提示、规划、执行、工具），提炼出优先利用模型原生视觉推理与工具能力的实用配方。报告 RoboLab-120 成功率 83.3%（比最强基线高 26.2 个百分点），四个真实操作任务零样本 15/20 成功。 · [代码](https://github.com/DravenALG/Embo-Harness) · [项目页](https://dravenalg.github.io/projects/Embo-Harness/)
- ⭐⭐ **[From Pixels to Actions - Towards Native Vision-Language-Action Policies](https://arxiv.org/abs/2611.06918)** (2026) — NEO-VLA 去掉独立视觉编码器：图像与语言在同一主干中共同演化，流匹配动作专家从多个深度读取特征。逐层探测显示，对动作关键的信号往往在最终视觉层之前达到峰值。 · [代码](https://github.com/EvolvingLMMs-Lab/NEO) · [项目页](https://weichenfan.github.io/NEO-VLA-Page/)
- ⭐⭐ **[Open-HumanWAM: An Open Recipe for Scaling Human and Robot Experience for Embodied Foundation Models](https://arxiv.org/abs/2611.06817)** (2026) — 开源 5 万小时带标注的第一视角视频语料及流程和权重。报告预训练时长与机器人成功率之间的对数线性规律，后训练后在 RoboTwin 2.0 Clean2Random 上达到 84.6%。 · [代码](https://github.com/DAGroup-PKU/HumanNet) · [项目页](https://dagroup-pku.github.io/open-humanscale/)
- ⭐⭐ **[PodeRUA: Pointing and Coding Turn Small VLMs into Robot-Use Agents](https://arxiv.org/abs/2612.45377)** (2026) — 无需外部检测器与超大模型的 2B 视觉语言机器人操作模型，每轮生成 Python 调用 9 个原语：LIBERO 90.2%、LIBERO-PRO 58.7%、双臂 RoboDojo 30.1%（π₀.₅ 仅 6.9%）、真机 Franka 84.4%，单轮 0.22 s。
- ⭐⭐ **[PyRUA-Coder 1.0: Towards a Real-Time Open-World Robot-Use Agent](https://arxiv.org/abs/2612.17172)** (2026) — 把代码当动作，显式推理就变得多余：PyRUA-Coder 用行级语义注释保留代码表达不了的上下文（残差上下文推理），把直接末端控制与高层函数调用统一到同一表示，并在仿真中蒸馏 + 强化学习训练 27B 智能体；五个仿真基准上比同尺寸推理智能体少消耗 18–45 倍 token、每轮推理约 1 秒，RoboTwin 2.0 成功率 57.1%，并在未见过的真机双臂上实时零样本运行。 · [项目页](https://dagroup-pku.github.io/PyRUA-Lean/coder/)
- ⭐⭐ **[RoLT: Robot Learning with Text](https://arxiv.org/abs/2612.30082)** (2026) — Meta 提出纯文本 VLM 机器人学习方法 RoLT：用稀疏 RDP 动作表示与两帧视觉输入替代专用 VLA 动作头，LIBERO 达 99.1%、RoboTwin 2.0 达 88.9%、RoboCasa-GR1 达 61.0%，边规划边执行实现 15–20 Hz 零空闲控制。 · [代码](https://github.com/facebookresearch/RoLT)
- ⭐⭐ **[RoboColosseum: Evaluating Physical Intelligence at Scale In-The-Wild](https://arxiv.org/abs/2611.02497)** (2026) — 在 124 个站点做盲测两两对比，横跨四种机器人评测 VLA 与前沿智能体。不同机器人的排名几乎不一致（Kendall W = 0.24），开箱排名也难以预测微调后的表现；G1 人形上没有策略完成任何任务。 · [代码](https://github.com/RoboColosseum/robocolosseum-client) · [项目页](https://robocolosseum.ai/)

**[查看全部 416 条 →](lists/vla.zh-CN.md)**

<a id="manipulation"></a>
### 操作与灵巧手

_模仿学习、扩散策略、抓取、双臂与灵巧操作。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/manipulation.html)

- ⭐⭐⭐ **[Diffusion Policy: Visuomotor Policy Learning via Action Diffusion](https://arxiv.org/abs/2303.04137)** (2023) — 以去噪方式生成动作序列，比回归更能处理多模态演示，已成为模仿学习标准基线。 · [代码](https://github.com/real-stanford/diffusion_policy)
- ⭐⭐ **[AIRoA-0: Long-Horizon, Precise, Cross-Embodiment Manipulation from Handheld Data](https://arxiv.org/abs/2611.03815)** (2026) — 从 16,151 小时手持夹爪演示中学习，全程不采机器人数据；报告十项任务平均成功率 78%，其他 VLA 最好为 27%，并开放数据集、权重和后训练方案。 · [代码](https://github.com/airoa-org/AIRoA-0) · [项目页](https://a-0.airoa.io)
- ⭐⭐ **[HexaShell: A Universal Harness for Robot Coding Agents in Simulation and the Real World](https://arxiv.org/abs/2610.23479)** (2026) — 编程智能体通过一条命令行驱动双臂机器人；每次失败后读取日志，编写或修复可复用的小工具程序。 · [代码](https://github.com/HexaFuture/HexaShell) · [项目页](https://hexafuture.ai/home/)
- ⭐⭐ **[LeanRetarget: Are We Overcomplicating Physics-Based Dexterous Retargeting?](https://arxiv.org/abs/2612.40583)** (2026) — 摒弃复杂动力学课程与接触奖励设计，仅靠运动学与执行器感知动作参考优化 RL 起点：在 DexRetargetBench 50 段高难人手交互序列上实现 100% 成功率，训练速度提升 10 倍。 · [代码](https://github.com/lean-retarget/lean-retarget) · [项目页](https://lean-retarget.github.io/)
- ⭐⭐ **[Look Ahead Together, Act Locally: Learning a Shared Predictive Brain for Multi-Robot Manipulation](https://arxiv.org/abs/2612.45387)** (2026) — 共享预测 Brain（多深度未来 3D 特征对齐）指导可独立替换（含 GR00T）的局部 Expert：6 项 RoboFactory 均值由 62.0% 提至 86.8%（三机叠块 84%、四机拍照 72%），4 项 RoboTwin 2.0 由 55.0% 提至 73.5%。 · [代码](https://github.com/y-y-sheng/Look-Ahead-Together-Act-Locally) · [项目页](https://look-ahead-together.github.io)
- ⭐⭐ **[MiroHand: A Unified Multimodal Model for Egocentric Hand Reconstruction](https://arxiv.org/abs/2612.18207)** (2026) — 免裁剪 MoT 多模态第一视角手部 3D 重建模型：融合全帧 RGB、相机射线与可选深度，原生支持针孔/鱼眼相机，在 6 个基准刷新绝对尺度 SOTA 并完成真机灵巧手重定向验证。 · [代码](https://github.com/miro-dynamics/mirohand) · [项目页](https://mirod.ai/en/blog/mirohand-1-0)
- ⭐⭐ **[Generalizable Humanoid Manipulation with 3D Diffusion Policies](https://arxiv.org/abs/2410.10803)** (2024) — iDP3：上半身全身遥操作、带三维激光雷达的 25 自由度人形，加上改进的三维扩散策略，使技能不再局限于单一场景。 · [代码](https://github.com/YanjieZe/Improved-3D-Diffusion-Policy) · [项目页](https://humanoid-manipulation.github.io/)
- ⭐⭐ **[Universal Manipulation Interface: In-The-Wild Robot Teaching Without In-The-Wild Robots](https://arxiv.org/abs/2402.10329)** (2024) — 手持夹爪加 GoPro 可随处采集演示，训练出的策略可直接迁移到机械臂。 · [代码](https://github.com/real-stanford/universal_manipulation_interface)
- ⭐⭐ **[Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware](https://arxiv.org/abs/2304.13705)** (2023) — ALOHA + ACT：约 2 万美元的双臂遥操作平台，加上动作分块 Transformer，约 50 条演示即可学会精细任务。 · [代码](https://github.com/tonyzhaozh/act)
- ⭐ **[AgenDexGrasp: Universal Cross-Embodiment Dexterous Grasping with Agent-Learned Skills](https://arxiv.org/abs/2612.37328)** (2026) — 由 Coding Agent 自主合成 URDF 标定的几何条件灵巧抓取代码策略，支持跨机械手与构型零样本迁移，10 任务均值 87.1% 并完成真机验证。
- ⭐ **[Constraint-Decomposed Impedance Control from Generative Policy for Articulated Object Manipulation](https://arxiv.org/abs/2610.16316)** (2026) — CoRL 2026 Spotlight。针对开门、拧螺栓、拉抽屉等铰接任务解决阻抗增益选择问题，这类任务中神经策略可能违反运动学约束。 · [代码](https://github.com/erickun0125/constraint-decomposed-impedance-control) · [项目页](https://erickun0125.github.io/constraint-decomposed-impedance/)
- ⭐ **[DexWAR: Reliable Dexterous Manipulation via World Model-Guided Action Refinement](https://arxiv.org/abs/2612.41909)** (2026) — 力矩增强世界模型联合预测视觉特征与接触力矩，并结合失败感知采样评分器在推理期反向传播精炼 VLA 动作：DexSuite 均达 65.42%，真机工业装配成功率 41.5%（较基线 +14.5pp）。

**[查看全部 281 条 →](lists/manipulation.zh-CN.md)**

<a id="tactile"></a>
### 触觉与视触觉感知

_触觉传感器、触觉表征与接触丰富的控制。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/tactile.html)

- ⭐⭐⭐ **[DIGIT: A Novel Design for a Low-Cost Compact High-Resolution Tactile Sensor with Application to In-Hand Manipulation](https://arxiv.org/abs/2005.14679)** (2020) — 低成本、紧凑的 GelSight 式指尖传感器，让视触觉传感器得以普及。 · [代码](https://github.com/facebookresearch/digit-interface)
- ⭐⭐ **[Belief in Hand: Purely Tactile Object Reorientation from Unknown Initial Poses](https://arxiv.org/abs/2612.39744)** (2026) — 首个无视觉、无初始位姿先验的纯触觉目标条件手内重定向框架：结合流匹配去噪粒子滤波与解耦双轨 Q 学习，仿真成功率 92%，零样本迁移至真实力控人形灵巧手达 76%–95%。
- ⭐⭐ **[Learning Heterogeneous Tactile Representation for General Dexterous Manipulation](https://arxiv.org/abs/2611.12806)** (2026) — LingBot-Touch 为压阻式、磁式和视触觉等不同触觉传感器学习统一表征，且易于扩展到新传感器。其触觉 token 可即插即用地接入扩散策略和 VLA（π0.5、LingBot-VLA），报告在仿真和多种真实平台上提升灵巧操作。 · [代码](https://github.com/Robbyant/lingbot-touch) · [项目页](https://technology.robbyant.com/lingbot-touch)
- ⭐⭐ **[Touch-AoE: Joint Tactile and Geometric Modeling of Egocentric Hand Manipulation](https://arxiv.org/abs/2612.37032)** (2026) — 提出 FeelFormer 从第一视角 RGB 联合预测 3D 手势、表面交互场、接触与触觉响应，开源 24h 动捕触觉真值与 100h 伪标签，并验证灵巧手真机迁移。 · [代码](https://github.com/ant-research/Touch-AoE) · [项目页](https://ant-research.github.io/Touch-AoE/)
- ⭐ **[RoboTouch: Benchmarking the Robustness of Visuo-Tactile Manipulation under Tactile Observation Failures](https://arxiv.org/abs/2612.24575)** (2026) — 基于 UniVTAC 构建的视触觉操作鲁棒性基准，系统评测触觉传感器失效与异常观测下的策略退化，附 30 页技术报告、交互式演示页与完整开源代码。 · [代码](https://github.com/yanglei18/RoboTouch) · [项目页](https://yanglei18.github.io/RoboTouch-Project/)
- ⭐ **[TacMimic: Tactile-Aware World Model Is All You Need for Dexterous Hand-Object Tracking Control](https://arxiv.org/abs/2612.30622)** (2026) — 面向灵巧手-物追踪控制的触觉感知世界模型：显著提升单步运动预测与动作雅可比估计精度；零样本部署至 Wuji Hand 2 真机，无需测试时触觉反馈即可连续完成 23 圈旋转。
- ⭐ **[Touch in the Loop: Hierarchical Visuo-Tactile World Action Models for Contact-Rich Manipulation](https://arxiv.org/abs/2612.13532)** (2026) — TouchCompass 在三个时间尺度闭合触觉回路：慢速视触觉世界动作模型联合预测未来画面、触觉与动作；快速模块用实时触觉纠正当前动作；中间模块把实时触觉与纠正聚合成交互状态、调制下一动作块的去噪。配套 TouchAtlas 数据集含 32,081 条轨迹、105 个任务、26 类接触行为；真机平均任务分 73.75，比最强基线高 23 分，加入 TouchAtlas 预训练后 79.75。 · [代码](https://github.com/bl9cksheep/touch-in-the-loop-code) · [项目页](https://bl9cksheep.github.io/touch-in-the-loop/)
- ⭐ **[TouchICL: Efficient and Evolving Tactile In-Context Learning for Contact-Rich Robot Manipulation](https://arxiv.org/abs/2612.37035)** (2026) — 免训练触觉上下文学习框架，结合接触感知上下文与自适应推理粒度；仿真成功率 78.59%→85.92%（耗时 -57.0%、token -60.7%），真机 45.0%→85.0%。 · [项目页](https://jeffry-wen.github.io/TouchICL-Project-Page/)
- ⭐ **[Visible Touch: Rendering Contact for Visuomotor Policies](https://arxiv.org/abs/2609.14156)** (2026) — CoRL 2026 Spotlight。通过渲染接触信息把触觉带入基于图像的视觉运动策略，针对现有方法需要专用触觉硬件、独立触觉编码器或非图像主干，难以与预训练 2D 视觉表征策略兼容的问题。 · [代码](https://github.com/qaz1678249/visibletouch) · [项目页](https://visibletouch.github.io/)
- **[DexFIT: Force Informed Transfer for Dexterous Manipulation using Kinematically Isomorphic Tactile Glove](https://arxiv.org/abs/2612.10136)** (2026) — 16 自由度运动学同构触觉手套免重定向实时传递人手指尖力；结合自适应力控与无视觉 Diffusion Policy，在真机拧灯泡任务实现 100% 完成率且耗时降 36.8%。 · [项目页](https://jaylee00.github.io/Dex-FIT/)
- **[SHEAR: Shaping Contact-Rich Assembly Policies with 1-DOF Compressive Force Feedback at Demonstration Time](https://arxiv.org/abs/2612.16675)** (2026) — SpaceMouse 没有力反馈，演示因此抓不住力调节行为。SHEAR 用一个开源、约 50 美元的单自由度压缩力旋钮扩展它：把接触力投影到指令运动方向、以阻力形式反馈，同时旋钮决定推进量，闭合成动觉回路。在紧配合高摩擦的轴孔插入中，用 10 分钟采集的 30 条 SHEAR 演示微调仿真策略，成功率比 SpaceMouse 演示高 25% 且接触力更低，跨未见尺寸与截面接触状态仍有效；策略停滞率降 40%。 · [项目页](https://jdi-5701.github.io/SHEAR)
- **[TACT: Tactile Adaptive Control by Tuning Generative Noise for Dexterous Hands](https://arxiv.org/abs/2612.14276)** (2026) — 把抓握力编码为流匹配策略初始噪声中的一个方向：训练时让每个演示的初始噪声沿固定力轴的份量随其抓握力增大，可证明该份量恰好对应已演示抓握力的某个分位数；执行时用指尖触觉闭环把噪声沿该轴推向载荷所需抓握力，并做实时动作块插值，使修正在当前动作块内生效。未知载荷/摩擦/易碎物仿真中 85.7% 回合稳定抓取，真机 80 次试验 81.3%。 · [项目页](https://jingliangli.com/TACT/)

**[查看全部 100 条 →](lists/tactile.zh-CN.md)**

<a id="locomotion"></a>
### 运动控制与人形机器人

_足式运动、人形全身控制与跑酷。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/locomotion.html)

- ⭐⭐⭐ **[Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning](https://arxiv.org/abs/2109.11978)** (2021) — 数千个 GPU 并行环境几分钟就能训练出四足行走策略；legged_gym 成为标准入门框架。 · [代码](https://github.com/leggedrobotics/legged_gym)
- ⭐⭐ **[Do as SIMON Says: Agentic Self-Improving Motion Synthesis for Humanoid Robots](https://arxiv.org/abs/2612.35514)** (2026) — 智能体从零编写 50 Hz 人形全身运动程序并经物理验证与 HERO-S 世界系跟踪：单会话解 98.4%（1,856 场景，8 并发 100%），编译为零 LLM 的 SIMON-Gen（SIMPLE 89/90），真机 G1 达 88.3%（53/60）。 · [项目页](https://simon-agentic-humanoid.github.io/)
- ⭐⭐ **[GRAIL: Generating Humanoid Loco-Manipulation from World Models](https://arxiv.org/abs/2606.05160)** (2026) — CoRL 2026 Oral。全虚拟的人形移动操作数据管线：把视频世界模型落到 3D 资产与可仿真场景中，无需遥操作或搭建实体环境。 · [代码](https://github.com/NVlabs/GRAIL) · [项目页](https://research.nvidia.com/labs/dair/grail/)
- ⭐⭐ **[HomeBody: A Humanoid That Explores, Remembers, and Acts on Its Own](https://arxiv.org/abs/2612.36163)** (2026) — 开源 Unitree G1 人形平台，融合自主室内探索、LiDAR-SLAM 场景重建与通用 VLM 编排，免额外策略训练即可调度 5 类移动操作技能执行开放式任务。 · [代码](https://github.com/Stanford-TML/homebody) · [项目页](https://tml.stanford.edu/homebody/)
- ⭐⭐ **[Motion Mamba 2.0: Autoregressive Diffusion Mamba for Long-Horizon Humanoid Control](https://arxiv.org/abs/2611.29897)** (2026) — 基于 Mamba 的根-体扩散运动生成：可恢复循环状态与持久内容记忆把压缩运动历史转为局部注意力可访问的内容槽，支持长程可控生成。报告 HiPHI 上最长 39.52 秒 rollout 的精确末端控制，优化后中位延迟 1685→276 ms（6.14 倍）；G1 真机实现文本引导动作组合与键鼠交互移动。 · [代码](https://github.com/AIGeeksGroup/MotionMamba2.0) · [项目页](https://aigeeksgroup.github.io/MotionMamba2.0)
- ⭐⭐ **[Perceptive Humanoid Motion from Simulation](https://arxiv.org/abs/2611.06908)** (2026) — HALO 在上千个程序化生成的家庭场景中合成视觉-语言-动作数据来训练人形技能，数据量随算力增长。报告零微调迁移：六个未建图真实环境的 360 次试验成功率 91%。 · [代码](https://github.com/apple-aiml-research/ml-halo) · [项目页](https://apple-aiml-research.github.io/ml-halo/)
- ⭐⭐ **[BeyondMimic: From Motion Tracking to Versatile Humanoid Control via Guided Diffusion](https://arxiv.org/abs/2508.08241)** (2025) — 用同一套超参数的运动跟踪方案学会侧手翻、飞踢、冲刺等敏捷技能，再用带引导的潜空间扩散模型组合这些技能以完成摇杆遥控、避障等新目标，零样本迁移到真机。 · [代码](https://github.com/HybridRobotics/whole_body_tracking)
- ⭐⭐ **[SONIC: Supersizing Motion Tracking for Natural Humanoid Whole-Body Control](https://arxiv.org/abs/2511.07820)** (2025) — 检验规模定律在人形控制上的效果：扩大网络、数据和算力，得到通用动作跟踪基础模型，无需手工设计奖励。
- ⭐⭐ **[Real-World Humanoid Locomotion with Reinforcement Learning](https://arxiv.org/abs/2303.03381)** (2023) — 在仿真中训练的因果 Transformer 策略零样本驱动全尺寸人形机器人在户外行走。
- ⭐⭐ **[DeepMimic: Example-Guided Deep Reinforcement Learning of Physics-Based Character Skills](https://arxiv.org/abs/1804.02717)** (2018) — 证明强化学习能模仿包括空翻在内的大量动作片段并保持鲁棒，是后续人形动作模仿工作的基本范式。 · [代码](https://github.com/xbpeng/DeepMimic)
- ⭐ **[CMP: Robust Whole-Body Tracking for Loco-Manipulation via Competence Manifold Projection](https://arxiv.org/abs/2604.07457)** (2026) — CoRL 2026 Spotlight。提升足式移动操作臂全身末端跟踪对分布外输入（传感器噪声、不可行指令）的鲁棒性：用逐帧安全方案把无限时域安全约束转化为计算高效的单步流形约束。 · [项目页](https://shepherd1226.github.io/CMP)
- ⭐ **[LoNG: Learning Unified Humanoid Locomotion, Navigation, and Gaze](https://arxiv.org/abs/2612.15247)** (2026) — 一个策略、一个训练阶段同时学步态、导航与注视，不用人类动作参考、教师策略或预训练模块：用稠密稳定通道与稀疏导航通道各自带评论家分离时间尺度，导航只给目标奖励、不规定路径，注视作为动作的一部分由事后自监督先验引导（奖励看向机器人随后走到的地方），深度帧重投影为随头部移动保持对齐的机器人中心高度图。仿真中障碍/迷宫地形到达 80.9% 目标（同奖励共享时间尺度至多 20.2%），真机可上楼梯、绕障并到达 20 米外目标。

**[查看全部 240 条 →](lists/locomotion.zh-CN.md)**

<a id="world-models"></a>
### 世界模型

_学习的动力学模型、视频世界模型、世界动作模型（WAM）与基于模型的强化学习。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/world-models.html)

- ⭐⭐⭐ **[Mastering Diverse Domains through World Models](https://arxiv.org/abs/2301.04104)** (2023) — DreamerV3：一套超参数适用于 150 多个任务，包括从零开始在《我的世界》中挖到钻石。 · [代码](https://github.com/danijar/dreamerv3)
- ⭐⭐ **[Cosmos 3: Omnimodal World Models for Physical AI](https://arxiv.org/abs/2606.02800)** (2026) — 全模态世界模型家族，用一个 Mixture-of-Transformers 同时处理语言、图像、视频、音频和动作，把 VLM、视频生成、世界模拟器和世界动作模型并入同一框架。 · [代码](https://github.com/nvidia/cosmos) · [项目页](https://research.nvidia.com/labs/cosmos-lab/cosmos3/)
- ⭐⭐ **[DreamDojo: A Generalist Robot World Model from Large-Scale Human Videos](https://arxiv.org/abs/2602.06949)** (2026) — 在 4.4 万小时第一视角人类视频上预训练的基础世界模型，用连续潜动作代替缺失的动作标签，再用小规模机器人数据后训练。 · [代码](https://github.com/NVIDIA/DreamDojo) · [项目页](https://dreamdojo-world.github.io/)
- ⭐⭐ **[DreamTamer: From Lucky Samples to Reliable Futures in Action Conditioned World Models](https://arxiv.org/abs/2612.39173)** (2026) — 发现动作条件世界模型随机种子方差源于早期去噪步，结合运动奖励开展定向 RL 后训练，在 Ctrl-World/DreamDojo 等显著降方差，RoboArena 真机成功召回率由 72.7% 升至 90.6%。 · [代码](https://github.com/robbyant-research/DreamTamer) · [项目页](https://robbyant-research.github.io/DreamTamer-projpage/)
- ⭐⭐ **[Drift-WAM: Tailoring Video and Action Objectives for One-Step World-Action Models](https://arxiv.org/abs/2612.29867)** (2026) — Meta 提出无需教师模型与蒸馏的一步世界动作模型训练法：视频分支用未来对齐、动作分支用分量漂移损失，RoboTwin 2.0 达 92.6%、单块仅 45.5 ms（提速 3.9 倍），四项真机任务领先。 · [项目页](https://63days.github.io/drift-wam)
- ⭐⭐ **[MoRA-World: A World Robots Can Practice In](https://arxiv.org/abs/2612.40964)** (2026) — 融合显式 3D 引导与视频生成的混合神经仿真器（预训练超 5,000 小时跨 7 类机器人与人手）：因果蒸馏至 4 步实现 24 fps 实时 VR 遥操作；提出 OMP 管线将单条示教扩增为逼真仿真数据，5 项真机均值成功率由 18% 提至 66%。 · [代码](https://github.com/morphi-ai/MoRA-World) · [项目页](https://morphi-ai.github.io/world-engine/)
- ⭐⭐ **[OpenWAM: An Open, Modular Exploration Towards Systematic World-Action Model Pretraining](https://arxiv.org/abs/2609.07398)** (2026) — 开放研究栈，把世界动作模型拆成可组合模块，并通过对照实验研究该从视频先验继承什么、世界学习与动作学习如何相互作用。 · [代码](https://github.com/OpenWAM-Official/OpenWAM) · [项目页](https://openwam-official.github.io/)
- ⭐⭐ **[RoboJEPA: Scaling Robotic Latent World Models](https://arxiv.org/abs/2610.10515)** (2026) — 跨 12 种机器人形态训练的 JEPA 世界模型；其想象误差随算力服从幂律，因此可以预测超出拟合规模时的模型质量。 · [代码](https://github.com/facebookresearch/robo_jepa) · [项目页](https://robojepa.github.io/)
- ⭐⭐ **[Roll-JEPA: Compressing the World Without Losing Control](https://arxiv.org/abs/2612.37438)** (2026) — 基于 JEPA 紧凑潜空间的世界压缩框架 Roll-JEPA（仅 20M 参数）：单卡 RTX 5090 训练 2 小时在 40 项 LIBERO 达 96.7%，DexJoCo 64.3%，RoboTwin 2.0 达 86.3%/83.7%，特征有效秩降低 79%。 · [代码](https://github.com/teee000/Roll-JEPA) · [项目页](https://teee000.github.io/Roll-JEPA/)
- ⭐⭐ **[WAM Beats VLA on Most Tasks in a Controlled Comparison](https://arxiv.org/abs/2612.41454)** (2026) — 在统一动作专家架构、数据与训练配置下对 114 个任务系统对照 WAM 与 VLA：W-WAM 取得 62 胜 20 平 32 负；视频协同训练带来 10.65–16.00 个百分点增益，推理期注意未来视频 token 可再增 0.50–4.67 点。 · [代码](https://github.com/iPPLab/WAM-vs-VLA) · [项目页](https://huggingface.co/ipplab/WAM-vs-VLA)
- ⭐⭐ **[World Action Models: A Survey](https://arxiv.org/abs/2606.20781)** (2026) — 厘清 WAM 与世界模型、视频生成模型、VLA 的区别，并按生成内容（渲染、潜空间或不生成）和架构分类；结论是领域正走向少生成未来，只保留控制所需。 · [项目页](https://world-action-models.github.io/)
- ⭐⭐ **[WorldAtlas: A Unified Large-Scale Benchmark for World Generation toward World Intelligence](https://arxiv.org/abs/2612.29238)** (2026) — 面向世界智能的统一世界生成基准（10,000 实例）：跨视频、3D、4D 与交互式世界模型评测渲染质量、时空状态一致性、物理演化、动作可控性与 30s/60s 闭环记忆能力。 · [代码](https://github.com/OpenEnvision/WorldAtlas) · [项目页](https://openenvision.org/WorldAtlas)

**[查看全部 247 条 →](lists/world-models.zh-CN.md)**

<a id="navigation"></a>
### 导航与具身智能体

_视觉语言导航、具身问答、移动操作与大模型规划。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/navigation.html)

- ⭐⭐⭐ **[Do As I Can, Not As I Say: Grounding Language in Robotic Affordances](https://arxiv.org/abs/2204.01691)** (2022) — SayCan：大模型提出步骤，学习到的价值函数评估机器人当下实际能做什么。
- ⭐ **[Driving, Fast or Slow? Neuro-Symbolic Guidance for Motion Prediction in Multi-Modal Ground Mobility](https://arxiv.org/abs/2606.15251)** (2026) — TraCS 将由自然语言交规生成的可解释概率逻辑加到黑盒运动预测模型上；报告在 Argoverse 2 上稳定提升。Oral 论文。
- ⭐ **[EmbodiedExploreGym: Completing Embodied Tasks through Exploration, Interaction, and Memory](https://arxiv.org/abs/2611.36464)** (2026) — 基于 UnrealZoo 的可配置 3D 交互环境，配套 307 个任务、12 类任务、11 个室内外场景的基准，统一工具接口让评估聚焦任务规划；报告 12 个 MLLM 中最好的 Gemini-4-Argon 完成 67.43% 的任务，长期记忆是区分模型的关键。 · [代码](https://github.com/NJU-LINK/EmbodiedExploreGym) · [项目页](https://nju-link.github.io/EmbodiedExploreGym.github.io/)
- ⭐ **[ViNT: A Foundation Model for Visual Navigation](https://arxiv.org/abs/2306.14846)** (2023) — 在多种机器人的导航数据上训练的 Transformer 导航策略，经少量微调即可适配新的目标形式和新机器人。 · [代码](https://github.com/robodhruv/visualnav-transformer)
- ⭐ **[GNM: A General Navigation Model to Drive Any Robot](https://arxiv.org/abs/2210.03370)** (2022) — ViNT 的前作：在多种不同机器人汇集的数据上训练一个目标条件导航策略，可迁移到包括训练中未见过的新机器人。 · [代码](https://github.com/robodhruv/visualnav-transformer)
- ⭐ **[The Marathon 2: A Navigation System](https://arxiv.org/abs/2003.00368)** (2020) — ROS 2 标准导航栈 Nav2 的论文：用行为树编排规划器、控制器和恢复行为，并在真实机器人上长距离“马拉松”测试验证。 · [代码](https://github.com/ros-navigation/navigation2)
- **[A Simple Yet Effective Agent for Open-World Aerial Object Search](https://arxiv.org/abs/2611.34115)** (2026) — 免训练、无持久地图的极简无人机搜物智能体 SimpleUAV：用冻结 VLM 结合局部几何与深度避障闭环，UAV-ON 成功率达 41.61%（基线 23.80%），并可迁移至 TravelUAV。 · [代码](https://github.com/beilu-zhuma/SimpleUAV)
- **[SAFARI: Target-Adaptive Search over Functional Regions for Zero-Shot Object Navigation](https://arxiv.org/abs/2612.18237)** (2026) — 零样本 ObjectNav 框架 SAFARI：增量构建功能区域图，用 VLM 区域-前沿推理屏蔽无关探索边界并对相关物体近距离复检，在 HM3D-OVON/v1/v2 三榜均取得最高 SPL。 · [代码](https://github.com/Kaibooo/SAFARI) · [项目页](https://kaibooo.github.io/SAFARI/)
- **[STEMFly: Enhancing UAV Vision-Language Navigation via Sensor Grounding, Temporal Diversity and Episodic Memory](https://arxiv.org/abs/2612.11683)** (2026) — 融合多模态传感语义对齐、视觉多样性时序采样与情景记忆终止校验的室外无人机 VLN 框架，并修正 OpenUAV 评测协议，在未见目标切分上较 TravelUAV 提升 7.89% SR。 · [代码](https://github.com/iLearn-Lab/NeurIPS26-STEMFly)
- **[Decoupling Spatial Memory in Navigation World Models](https://arxiv.org/abs/2612.09794)** (2026) — 导航世界模型在新场景泛化差，原因是冻结特征里仍能读回绝对位姿：模型靠记住训练场景的空间记忆来检索未来画面，而不是学可迁移的动作条件动力学。作者给出下一步观测预测的理论分解与位姿探针证据，提出 DS-NWM 用位姿探针加对抗学习把场景记忆从共享预测骨干中剥离；多个预测时域上未见场景更准，微调新环境时是更好的预训练模型。
- **[EleNav: Sim-to-Real Social Navigation in Dynamic Elevator Scenes with a Code World Model](https://arxiv.org/abs/2612.07016)** (2026) — 在仿真中学会与人共乘电梯的礼貌导航并零样本迁移真机：代码世界模型生成训练场景，动作块策略联合推理行人、门与场景几何，部署时用行人运动预测在动作执行前纠正不安全指令；480 个仿真测试世界成功率 94.6%，真机大厅里 Unitree A2-W 60 次尝试成功 56 次（93.3%）。 · [项目页](https://li-yitong.github.io/EleNav/)
- **[ActiveMoMa: Distilling Verified Active Recovery for Efficient Agentic Mobile Manipulation](https://arxiv.org/abs/2612.03729)** (2026) — 主动恢复的移动操作智能体：把教师对失败技能的回复当作待验证候选，从学生自身失败的存档状态执行教师、学生与参数网格候选，用实测结果监督重试或重规划决策。报告六个未见家庭任务 72.4%（无验证 66.4%），8B 学生决策比教师快 8 倍以上并能迁移真机。 · [项目页](https://activemoma.github.io/)

**[查看全部 112 条 →](lists/navigation.zh-CN.md)**

<a id="perception"></a>
### 感知、SLAM 与三维建图

_视觉/激光 SLAM 与里程计、三维重建、物体位姿、深度估计与开放词汇场景地图。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/perception.html)

- ⭐⭐⭐ **[ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial and Multi-Map SLAM](https://arxiv.org/abs/2007.11898)** (2020) — 最常用的特征点 SLAM 库：支持单目、双目与 RGB-D，可融合 IMU，并支持多地图重定位。 · [代码](https://github.com/UZ-SLAMLab/ORB_SLAM3)
- ⭐⭐ **[Delta3R: Delta Memory for Streaming 3D Reconstruction](https://arxiv.org/abs/2612.31363)** (2026) — 基于帧级 Delta 注意力（FDA）与锚定滑窗的流式 3D 重建模型：万帧序列显存稳定在 11.9 GiB（较逐 Token KDA 降约 40%），在 119 场景 SpatialBench Dense 上位姿、深度与点云 F-Score 全面领先。 · [代码](https://github.com/Wang-pengfei/WorldMirror-3) · [项目页](https://dekuliutesla.github.io/delta3r.github.io/)
- ⭐⭐ **[One Native MLLM to Unify Streaming Spatial Reasoning and Reconstruction](https://arxiv.org/abs/2612.41456)** (2026) — 原生多模态大模型 Uspace 无需外挂几何模块，单遍因果流式输出逐帧稠密深度、相机位姿与空间问答（约 33 ms/帧）：VSI-Bench 达 74.2，Stream3D-Bench 回答时机准确率 96.1%。 · [代码](https://github.com/H-EmbodVis/Uspace) · [项目页](https://h-embodvis.github.io/Uspace/)
- ⭐⭐ **[Segment Anything](https://arxiv.org/abs/2304.02643)** (2023) — SAM：可用点、框、掩码提示的分割模型，在 10 亿级掩码上训练；已成为机器人感知流程中获取物体掩码的常用基础组件。 · [代码](https://github.com/facebookresearch/segment-anything)
- ⭐ **[Memor: Scaling Flexible Memory Decoding for Spatial Intelligence](https://arxiv.org/abs/2612.38632)** (2026) — 6B 参数位姿与几何预训练统一潜空间场景记忆基座 Memor（同权重支持离线与在线流式建图）：无需 BA 在多达 2,048 视角持平或超越 SfM，冻结主干轻量解码即在 4D 跟踪、3D 语言接地、机器人导航与新视角合成比肩专有模型。 · [代码](https://github.com/facebookresearch/memor) · [项目页](https://facebookresearch.github.io/memor/)
- ⭐ **[Spatial Intelligence: Foundations, Architectures, Methodologies, Applications and Challenges](https://arxiv.org/abs/2612.31362)** (2026) — 662 页空间智能全景手册（汇总 3,026 篇文献与 574 个基准）：系统梳理 2D/3D/4D 空间表征、感知到生成管线、世界模型与具身智能应用，附在线交互式文献与数据集检索站。 · [代码](https://github.com/spatial-agi/awesome-spatial-intelligence) · [项目页](https://spatial-agi.github.io/)
- ⭐ **[FoundationStereo: Zero-Shot Stereo Matching](https://arxiv.org/abs/2501.09898)** (2025) — 在大规模合成数据上训练的双目深度模型，报告称在真实场景上零样本精度很强；可直接作为双目相机机器人的深度来源。 · [代码](https://github.com/NVlabs/FoundationStereo)
- ⭐ **[SAM 3: Segment Anything with Concepts](https://arxiv.org/abs/2511.16719)** (2025) — 给定短名词短语或示例图像，即可在图像和视频中分割并跟踪某一概念的所有实例；数据引擎覆盖 400 万个概念标签，开放权重与 SA-Co 基准，可直接用作机器人开放词汇感知模块。 · [代码](https://github.com/facebookresearch/sam3)
- ⭐ **[VGGT: Visual Geometry Grounded Transformer](https://arxiv.org/abs/2503.11651)** (2025) — 单个前馈 Transformer 一次性为多视角图像预测相机参数、深度、点图与跟踪，约一秒完成。 · [代码](https://github.com/facebookresearch/vggt)
- ⭐ **[Depth Anything V2](https://arxiv.org/abs/2406.09414)** (2024) — 先只用深度精确的合成图像训练大教师模型，再给大量真实图像打伪标签来训练小模型；单目深度比 V1 更锐利、更鲁棒。 · [代码](https://github.com/DepthAnything/Depth-Anything-V2)
- ⭐ **[Depth Anything: Unleashing the Power of Large-Scale Unlabeled Data](https://arxiv.org/abs/2401.10891)** (2024) — 在数千万张伪标注图像上训练的单目深度模型，常被机器人系统直接拿来作为深度先验。 · [代码](https://github.com/LiheYoung/Depth-Anything)
- ⭐ **[FAST-LIVO2: Fast, Direct LiDAR-Inertial-Visual Odometry](https://arxiv.org/abs/2408.14035)** (2024) — FAST-LIVO2：在同一滤波器中融合激光雷达、相机与 IMU，两种传感器都采用直接法（无需提取特征）更新，并共用一张体素地图，图像块挂载在激光点上。 · [代码](https://github.com/hku-mars/FAST-LIVO2)

**[查看全部 79 条 →](lists/perception.zh-CN.md)**

<a id="control"></a>
### 规划、控制与安全

_运动规划、轨迹优化、模型预测控制、安全滤波器与安全的学习型控制。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/control.html)

- ⭐⭐⭐ **[cuRobo: Parallelized Collision-Free Minimum-Jerk Robot Motion Generation](https://arxiv.org/abs/2310.17274)** (2023) — 面向机械臂的 GPU 并行运动生成：同时运行大量轨迹优化，在毫秒级给出无碰撞且平滑的轨迹。 · [代码](https://github.com/NVlabs/curobo)
- ⭐ **[From Policies to Systems: Characterizing and Optimizing Embodied AI Execution with EmbodiedPerf](https://arxiv.org/abs/2612.40954)** (2026) — 面向具身策略与底层控制共享 GPU 并发干扰的系统效率基准与建模框架；配套 Policy Backbone 运行时在 Jetson Thor 上将控制 P99 延迟最高降至 1/5.8（H100 3.0×、Orin 2.8×），闭环人形着陆成功率由 28/50 升至 47/50。 · [代码](https://github.com/wan-research-group/EmbodiedPerf) · [项目页](https://wan-research-group.github.io/EmbodiedPerf/)
- ⭐ **[cuRoboV2: Dynamics-Aware Motion Generation with Depth-Fused Distance Fields for High-DoF Robots](https://arxiv.org/abs/2603.05493)** (2026) — cuRoboV2 新增考虑力矩限制的 B 样条轨迹优化和 GPU 原生 TSDF/ESDF 感知，面向高自由度机器人。 · [代码](https://github.com/NVlabs/curobo)
- ⭐ **[PyRoki: A Modular Toolkit for Robot Kinematic Optimization](https://arxiv.org/abs/2505.03728)** (2025) — PyRoki：模块化、跨平台的运动学优化工具包，可原生运行在 CPU、GPU 和 TPU 上。 · [代码](https://github.com/chungmin99/pyroki) · [项目页](https://pyroki-toolkit.github.io)
- ⭐ **[Planning with Diffusion for Flexible Behavior Synthesis](https://arxiv.org/abs/2205.09991)** (2022) — Diffuser：把规划视为对整条轨迹去噪，目标与奖励可以引导采样；扩散模型与控制结合的早期代表作。 · [代码](https://github.com/jannerm/diffuser)
- ⭐ **[Predictive Sampling: Real-time Behaviour Synthesis with MuJoCo](https://arxiv.org/abs/2212.00541)** (2022) — 推出 MuJoCo MPC（MJPC），可在 MuJoCo 中交互式地做实时预测控制，并表明简单的基于采样的规划器在接触丰富的行为上是很强的基线。 · [代码](https://github.com/google-deepmind/mujoco_mpc)
- ⭐ **[legged_control](https://github.com/qiayuanl/legged_control)** (2022) — 基于 OCS2 与 ros-control 的开源四足控制栈：非线性 MPC + 全身控制 + 状态估计，并支持 sim2real；基于模型的足式控制常用的起点。
- ⭐ **[Jerk-limited Real-time Trajectory Generation with Arbitrary Target States](https://arxiv.org/abs/2105.04830)** (2021) — Ruckig：开源 C++/Python 库，可实时生成到任意目标位置、速度和加速度的时间最优、限加加速度（jerk）轨迹；常被直接用于真实控制器上的机械臂平滑运动。 · [代码](https://github.com/pantor/ruckig)
- ⭐ **[OCS2: Optimal Control for Switched Systems](https://github.com/leggedrobotics/ocs2)** (2021) — 面向切换系统的非线性 MPC C++ 工具箱（SLQ、DDP、SQP），附足式机器人与移动操作臂示例；许多开源足式 MPC + 全身控制方案都基于它。
- ⭐ **[OSQP: An Operator Splitting Solver for Quadratic Programs](https://arxiv.org/abs/1711.08013)** (2020) — 基于 ADMM 的快速、鲁棒二次规划求解器，支持热启动与嵌入式 C 代码生成，广泛用于 MPC 与全身控制器。 · [代码](https://github.com/osqp/osqp)
- ⭐ **[Crocoddyl: An Efficient and Versatile Framework for Multi-Contact Optimal Control](https://arxiv.org/abs/1909.04947)** (2019) — 基于 DDP 的开源接触丰富轨迹优化求解器，广泛用于足式与人形机器人的运动生成和 MPC。 · [代码](https://github.com/loco-3d/crocoddyl)
- ⭐ **[MoveIt 2](https://moveit.ai/)** (2019) — ROS 2 的机械臂操作框架：提供运动规划、逆运动学、碰撞检测与实时伺服控制。 · [代码](https://github.com/moveit/moveit2)

**[查看全部 73 条 →](lists/control.zh-CN.md)**

<a id="learning"></a>
### 机器人学习：强化学习与模仿学习

_面向机器人的强化学习、模仿学习与策略后训练方法，不限机器人形态。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/learning.html)

- ⭐⭐⭐ **[Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347)** (2017) — 采用截断目标的策略梯度方法，是大多数 GPU 并行仿真训练（运动控制、灵巧操作）背后的算法。
- ⭐⭐ **[Parallelizing Flows for One-Pass Action Generation](https://arxiv.org/abs/2612.37079)** (2026) — 通用单步并行去噪框架 OneFlow，通过跨重规划步错峰流水线并行推进动作块，无需重训即可加速任意流策略、VLA 与 WAM：单次前向保持多步精度，端到端提速达 30 倍（GR00T N1.7 9.77 ms，Fast-WAM 16.62 ms）。 · [代码](https://github.com/ky-ji/OneFlow) · [项目页](https://ky-ji.github.io/oneflow/)
- ⭐⭐ **[RUA-R1: Scaling Reinforcement Learning across Heterogeneous Simulators for Robot-Use Agents](https://arxiv.org/abs/2612.41437)** (2026) — 基于 DAGPO 跨 7 大仿真器、5 类物理引擎与 10 种本体的 13,890 个场景纯在线 RL 训练 27B RUA：四基准均值达 80.0%（+60.1 pp；LIBERO 89.0%、零样本 LIBERO-PRO 88.3%），零样本迁移 4 款真机且提速 3.1 倍。 · [代码](https://github.com/RLinf/RLinf/tree/reproduce/rua-r1) · [项目页](https://rua-r1.github.io/)
- ⭐⭐ **[Scaling Physical Intelligence through Verifiable Experience](https://arxiv.org/abs/2612.41881)** (2026) — 离线闭环递归自改进（RSI）在物理校准仿真中零演示演化端侧本地策略（部署零云端推理）：LIBERO 达 100.0%、RoboTwin 2.0 94.80%、RoboLab-120 80.08%、RoboDojo 86.6%、NAVSIM v1 95.84 PDMS。 · [项目页](https://www.synthoid.cn/verifiable-experience-rsi/)
- ⭐⭐ **[Scaling in Games: Continued Pre-Training For Embodied Agents In Diverse Virtual Worlds](https://arxiv.org/abs/2610.28698)** (2026) — 针对游戏中的具身智能体做持续预训练的对照研究：120 组配置覆盖 0.8B–27B 模型、50–1600 小时数据和多世界混合；报告数据多样性有助于迁移到相近世界，对差异大的世界帮助有限。 · [代码](https://github.com/THUSI-Lab/GameScaling) · [项目页](https://gamescaling.github.io)
- ⭐⭐ **[Precise and Dexterous Robotic Manipulation via Human-in-the-Loop Reinforcement Learning](https://arxiv.org/abs/2410.21845)** (2024) — HIL-SERL：结合人类纠正的真机强化学习，报告称在精密装配与动态任务上经数小时训练即可接近满分成功率。 · [代码](https://github.com/rail-berkeley/hil-serl)
- ⭐ **[Agent-Guided Reinforcement Learning for Robot Policy Improvement](https://arxiv.org/abs/2612.38679)** (2026) — 异步工具调用基础模型智能体离线诊断失败轨迹并给出动作修正，引导冻结 π0.5 在线 RL 精调；部署期完全去智能体，在 10 项 LIBERO 任务达 88% 成功率，较 DAgger 步数减少 18%。
- ⭐ **[Control-Ready Uncertainty for Trajectory Diffusion](https://arxiv.org/abs/2610.12431)** (2026) — SCOPE 通过蒸馏得分函数曲率，让扩散轨迹模型无需蒙特卡洛采样即可给出校准的不确定性管道；在人群导航和 Franka 操作上测试。 · [项目页](https://zackaxue.github.io/SCOPE-project-page/)
- ⭐ **[Diffusion ReRoll: Revisable Denoising for Robotic Sequential Prediction](https://arxiv.org/abs/2607.19919)** (2026) — CoRL 2026 Spotlight。在扩散序列预测中选择性重新加噪，让时间跨度内的片段可以借助其余片段的上下文再次修正。 · [项目页](https://seonsoo-p1.github.io/DiffusionReRoll/)
- ⭐ **[FedGuide: Diffusion Prior Alignment and Value Baseline Guidance for Heterogeneous Federated Reinforcement Learning](https://arxiv.org/abs/2609.18964)** (2026) — 面向异构客户端的联邦强化学习：不再平均策略，而是用最优传输聚合扩散行为先验，并加入低方差的 DICE 价值基线。
- ⭐ **[Learning from Fleet Experience: Collective Experience Learning Across 96 Robots](https://arxiv.org/abs/2610.25736)** (2026) — 部署中的机器人共享执行经验：用失败片段在机群经验库中检索相似的成功片段来微调策略，无需新增示教或人工纠正。论文报告五个真机任务成功率 93–99%，96 台机器人把手机装盒任务从 79% 提升到 98%。 · [代码](https://github.com/RLinf/RLinf) · [项目页](https://cel-robot-learning.github.io)
- ⭐ **[Levels of Embodied Intelligence: A Vision and Roadmap toward Self-Evolving Robots](https://arxiv.org/abs/2612.05701)** (2026) — 提出“具身智能等级”六级框架，按学习自主程度刻画已部署机器人如何获得并保留能力，并给出带对照组的评测协议与记录人工投入的报告模板；审查 24 个代表系统的公开证据，尚无一个满足持续自主改进的完整标准。 · [代码](https://github.com/Roban-AI/levels-of-embodied-intelligence) · [项目页](https://roban-ai.github.io/blog/levels-of-embodied-intelligence/)

**[查看全部 229 条 →](lists/learning.zh-CN.md)**

<a id="sim"></a>
### 仿真与 Sim-to-Real

_物理仿真器、GPU 并行训练与向真实机器人迁移。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/sim.html)

- ⭐⭐⭐ **[MuJoCo](https://mujoco.org/)** (2012) — 快速准确的接触物理仿真，机器人学习研究的默认仿真器，由 DeepMind 开源。 · [代码](https://github.com/google-deepmind/mujoco)
- ⭐⭐ **[When the Simulator Fails, Not the Policy: Auditing Contact Artifacts in Simulated Robot Benchmarks](https://arxiv.org/abs/2610.41857)** (2026) — 审计仿真基准：不少“策略失败”其实是物理引擎把物体弹飞。SimuGuard 为 LIBERO、RoboTwin、RoboCasa、RoboDojo 提供审计插件，把 RoboTwin 上的问题追溯到碰撞检测的一个常量；仅改动它，异常回合由 100 回合 12 次降到 0，五个容器任务成功率由 89% 升到 98%。 · [代码](https://github.com/ALEXander22568/simuguard)
- ⭐ **[From Parts to Sim: Bottom-Up Autoregressive Generation of Sim-Ready 3D Assets](https://arxiv.org/abs/2612.39800)** (2026) — 自底向上自回归生成仿真就绪铰接 3D 资产（ICLR 2027）：分层解耦精细几何部件与刚体运动学连杆，联合生成几何、铰接结构与关节动力学物理属性，所采轨迹训练的操作策略成功迁移至真实物体。 · [项目页](https://yinoqifu00.github.io/parts-to-sim/)
- ⭐ **[Genie Sim 3.0 : A High-Fidelity Comprehensive Simulation Platform for Humanoid Robot](https://arxiv.org/abs/2601.02078)** (2026) — Genie Sim 3.0：面向操作的仿真平台，用 LLM 工具依自然语言生成场景，并提供基于 LLM 与 VLM 的自动化评测基准。 · [代码](https://github.com/AgibotTech/genie_sim)
- ⭐ **[LitchiCore: A Task-Oriented Physics Engine for Real-to-Sim-to-Real Robot Learning](https://arxiv.org/abs/2612.40699)** (2026) — 任务导向的 Real-to-Sim-to-Real 物理引擎与可追溯开发套件 LitchiCore：随求解器库扩充至 75 项任务，需新增求解器比例由 68% 降至 24%，仿真训练策略在 6 项真机留出测试中取得 99/120 成功。 · [代码](https://github.com/Litchi-AI/LitchiCore)
- ⭐ **[RUA-Arena: Benchmarking Recursive Self-Improvement for Robot-Use Agents](https://arxiv.org/abs/2612.37516)** (2026) — 面向机器人代理递归自改进的评测基准，含 539 个 OpenUSD 实例、4 机器人与 8 场景，采用 Practice→冻结→6 类 OOD 迁移协议评测 4,410 条轨迹（最佳 68.9%）。 · [代码](https://github.com/xwzhang221/RUA-Arena) · [项目页](https://xwzhang221.github.io/RUA-Arena/)
- ⭐ **[Real2SimLab: A Unified Platform for Real-to-Simulation Transfer](https://arxiv.org/abs/2611.34849)** (2026) — 统一平台：运行任意 Real2Sim 方法写出的程序，并用各基准原有打分器评估输出仿真，消除 N×M 集成；已支持 6 个基准上 47 个编码智能体与 5 种非智能体方法，并提供过滤数据污染的参考视频、生成训练数据与奖励标注的流水线，还开放近 300 篇论文的研究地图。 · [代码](https://github.com/Real2SimHub/Real2SimLab) · [项目页](https://real2simhub.github.io/)
- ⭐ **[SpatialRT: Over 200x Acceleration for Photorealistic Embodied Simulation](https://arxiv.org/abs/2612.14607)** (2026) — 把物理与真实感渲染彻底解耦的纯 CUDA 渲染引擎：SpatialRT 在数秒内把静态几何与全局光照编译进一份 O(1) GPU 场景缓存，再按度量深度在 CUDA 寄存器中融合机器人、物体与同伴；可与 UE5、Isaac Lab、RoboLab、MuJoCo 两行 Python 对接。单 GPU 支持 65,535 个并发世界、1.01M FPS（比复杂场景模拟器快 208–2,466 倍），48 卡集群上 378 倍加速。 · [代码](https://github.com/xkqin/SpatialRT) · [项目页](https://www.spatialrt.com/)
- ⭐ **[Isaac Lab: A GPU-Accelerated Simulation Framework for Multi-Modal Robot Learning](https://arxiv.org/abs/2511.04831)** (2025) — Isaac Lab（Orbit 的后继）的正式论文：GPU 并行的物理、渲染与传感器仿真，内置机器人与任务，面向强化学习和模仿学习。 · [代码](https://github.com/isaac-sim/IsaacLab)
- ⭐ **[MuJoCo Playground](https://arxiv.org/abs/2502.08844)** (2025) — 基于 MJX 的 GPU 加速运动与操作环境，几分钟即可训练并迁移到真实机器人。 · [代码](https://github.com/google-deepmind/mujoco_playground)
- ⭐ **[Newton](https://github.com/newton-physics/newton)** (2025) — 基于 NVIDIA Warp 和 OpenUSD 的开源 GPU 物理引擎，支持多种求解器，面向接触丰富的机器人学习；由 Disney Research、Google DeepMind 和 NVIDIA 联合开发，由 Linux 基金会托管。
- ⭐ **[RoboTwin 2.0: A Scalable Data Generator and Benchmark with Strong Domain Randomization for Robust Bimanual Robotic Manipulation](https://arxiv.org/abs/2506.18088)** (2025) — 用多模态大模型自动生成并校验任务代码，在强域随机化（杂物、光照、背景、指令）下批量产出双臂演示数据的仿真管线，同时提供 50 个双臂任务的基准。 · [代码](https://github.com/RoboTwin-Platform/RoboTwin)

**[查看全部 84 条 →](lists/sim.zh-CN.md)**

<a id="datasets"></a>
### 数据集与基准

_大规模机器人数据集、第一视角数据与评测基准。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/datasets.html)

- ⭐⭐⭐ **[Open X-Embodiment: Robotic Learning Datasets and RT-X Models](https://arxiv.org/abs/2310.08864)** (2023) — 30 多个实验室汇集 22 种机器人的 100 多万条轨迹；在其上训练的 RT-X 优于单机器人基线。 · [代码](https://github.com/google-deepmind/open_x_embodiment)
- ⭐⭐ **[BEHAVIOR Humanoid: A Large-scale Loco-manipulation Simulation Benchmark for Whole-body Intelligence](https://arxiv.org/abs/2612.44088)** (2026) — 人形全身 loco-manipulation 仿真基准，含 5 场景 50 项 BHDDL 多阶段日常任务及约 160.5 小时 SONIC 全身遥操作演示（每任务 200 条）；最优多任务视觉运动策略仅完成约 1/3 试验。 · [代码](https://github.com/BEHAVIOR-Humanoid/BEHAVIOR-Humanoid) · [项目页](https://behavior-humanoid.stanford.edu/)
- ⭐⭐ **[COOK-E: Beyond Solo Tasks, Towards Human-Robot Collaboration in Long-Horizon Kitchen Tasks](https://arxiv.org/abs/2612.27404)** (2026) — 面向长程人机协作厨房任务的基准 COOK-E（含自适应 VLM 人类伙伴）：评测前沿具身智能体与 VLA，发现在仿真与真机中因操作误差、规划不足与推理延迟叠加，人机协作整体仍弱于人类单人完成。 · [代码](https://github.com/worv-ai/COOK-E) · [项目页](https://worv-ai.github.io/COOK-E/)
- ⭐⭐ **[Embodied-SafeWorld: A Comprehensive Benchmark for Human-Centric Safety in Embodied AI](https://arxiv.org/abs/2612.21936)** (2026) — 智源研究院推出的以人为中心具身安全基准（ESW-Vista 与 ESW-Arena），含 9 类风险 2.16 万对危险/安全任务与自演化红队模块，评测 4 大类 23 个模型并揭示普遍安全短板。 · [项目页](https://safeai-lab-x.github.io/embodied-safeworld)
- ⭐⭐ **[LeRobot](https://github.com/huggingface/lerobot)** (2024) — PyTorch 机器人学习库，提供数据集、预训练策略（ACT、Diffusion、SmolVLA）与低成本机械臂驱动。
- ⭐⭐ **[LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning](https://arxiv.org/abs/2306.03310)** (2023) — 四个套件共 130 个语言条件任务，现已成为 VLA 论文最常用的仿真基准。 · [代码](https://github.com/Lifelong-Robot-Learning/LIBERO)
- ⭐ **[AIRIS: Benchmarking Social Embodied Intelligence in Egocentric Streaming Videos](https://arxiv.org/abs/2611.34347)** (2026) — 因果流式社交具身基准：357 段第一视角视频上 8,000 个专家标注问题，按“注意-意图-反应-交互”时间锚定，每个查询只给当时可用的观测前缀，决策感知指标奖励恰当的等待与完整反应、惩罚过早表态。评测 45 个模型发现能力碎片化且时间校准差：模型常在证据不足时猜意图，也难以在同一回合内对齐介入时机、动作域与具体执行。 · [代码](https://github.com/AIRIS-bench/AIRIS) · [项目页](https://airis-bench.github.io/)
- ⭐ **[BEAKER: An Expert-Curated Benchmark for Embodied Brains in Self-Driving Chemical Laboratories](https://arxiv.org/abs/2611.06911)** (2026) — 1000 道专家整理的题目、11 种图像和视频任务，检验多模态大模型能否担任自动化化学实验室的“大脑”：可供性、轨迹、仪器搭建、安全与步骤推理。
- ⭐ **[Benchmarking Embodied Fluid Intelligence](https://arxiv.org/abs/2612.29393)** (2026) — Apple 与 Stanford 推出的具身流体智力基准，含 283 个第一视角 3D 物理谜题；前沿模型 6 个月内解题率从 25.6% 跃升至 98.1%（人类平均 92.9%），开源环境与评测代码。 · [代码](https://github.com/apple-aiml-research/ml-flint) · [项目页](https://apple-aiml-research.github.io/ml-flint/)
- ⭐ **[Benchmarking and Improving Robot Policies under Timing Shifts of Uncontrolled Partners](https://arxiv.org/abs/2612.17541)** (2026) — CollaParte 基准评测非受控搭档停顿/变速下的策略鲁棒性，定位 π0.5 成功率暴跌源于 action chunking 动作泄漏；提出 Fermata 三种修复方案将真机 8s 停顿成功率从 22% 提至 50%。 · [代码](https://github.com/worv-ai/collaparte) · [项目页](https://worv-ai.github.io/collaparte/)
- ⭐ **[Mind2Act World: A Diagnostic Benchmark for Embodied Mind, Physical Action, and Mind-Action Composition in Robotic Manipulation](https://arxiv.org/abs/2611.26444)** (2026) — 30 个仿真操作任务、三档难度、Clean/Random 两种场景（180 配置），分为 Mind（决策）、Act（执行）与 Mind2Act（闭环组合）三个视角，并带失败归因诊断。最强 agent 的 Mind 52.7%、Act 39.0%，但 Mind2Act 仅 12.0%——推理与执行的组合是核心开放问题。 · [代码](https://github.com/Mind2Act/Mind2Act_World) · [项目页](https://mind2act-world.com/)
- ⭐ **[PULSE: A Synchronized Five-Modality Dataset for Sensorimotor Coordination in Long-Horizon Daily Activities](https://arxiv.org/abs/2611.39720)** (2026) — 来自 40 名志愿者、8 类日常活动场景的五模态同步数据集：全身动捕（含手指关节）、表面肌电、双目眼动、可穿戴 IMU 与指端压力阵列，统一以 100 Hz 对齐，含 7,300 余个标注动作片段，并提供跨模态基准任务。 · [项目页](https://scut-hai.github.io/PULSE/)

**[查看全部 187 条 →](lists/datasets.zh-CN.md)**

<a id="hardware"></a>
### 硬件与开源机器人

_可自行搭建的低成本机械臂、灵巧手、夹爪与数据采集设备。_ [在网站上查看与最新论文 →](https://embodied-ai-radar.com/topics/hardware.html)

- ⭐⭐⭐ **[LEAP Hand: Low-Cost, Efficient, and Anthropomorphic Hand for Robot Learning](https://arxiv.org/abs/2309.06440)** (2023) — 16 自由度灵巧手，用现成零件约 2000 美元即可搭建。 · [代码](https://github.com/leap-hand/LEAP_Hand_API) · [项目页](https://leaphand.com/)
- ⭐⭐ **[Pixel: A Co-Designed Full-Stack Robot System for Learning General-Purpose Mobile Manipulation](https://arxiv.org/abs/2611.03648)** (2026) — 把硬件、数据和学习放在一起设计：低成本轮式人形、柔顺夹爪，遥操作与免机器人的人类数据采集，统一的全身控制器，以及人类与机器人示范共用的策略学习流程。 · [项目页](https://pixel-robot.com/pixel)
- ⭐ **[Demonstrating Berkeley Humanoid Lite: An Open-source, Accessible, and Customizable 3D-printed Humanoid Robot](https://arxiv.org/abs/2504.17249)** (2025) — 开源人形机器人，采用 3D 打印的模块化减速器，在美国可用不到 5000 美元搭建；硬件设计、嵌入式代码与训练框架均已开源。 · [代码](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite) · [项目页](https://lite.berkeley-humanoid.org)
- ⭐ **[OpenArm](https://github.com/enactic/openarm)** (2025) — 完全开源的 7 自由度人形机械臂，面向接触丰富的研究：CAD、电路、固件、ROS 2/MoveIt 2 以及 MuJoCo/Genesis 模型全部公开，支持主从力反馈遥操作与重力补偿（软件 Apache-2.0，硬件 CERN-OHL-S）。 · [项目页](https://openarm.dev)
- ⭐ **[ALOHA 2: An Enhanced Low-Cost Hardware for Bimanual Teleoperation](https://arxiv.org/abs/2405.02292)** (2024) — ALOHA 双臂平台的升级版（更强夹爪、重力补偿、更稳固的框架），开源硬件设计并提供 MuJoCo 仿真模型。 · [代码](https://github.com/tonyzhaozh/aloha) · [项目页](https://aloha-2.github.io/)
- ⭐ **[Open-TeleVision: Teleoperation with Immersive Active Visual Feedback](https://arxiv.org/abs/2407.01512)** (2024) — 带主动转向立体相机的 VR 遥操作系统，用于采集人形机器人操作数据。 · [代码](https://github.com/OpenTeleVision/TeleVision)
- ⭐ **[SO-ARM100 / SO-101](https://github.com/TheRobotStudio/SO-ARM100)** (2024) — 开源 3D 打印 6 自由度机械臂（主从臂），每只约 100–200 美元，是 LeRobot 的默认入门套件。
- ⭐ **[An Open Torque-Controlled Modular Robot Architecture for Legged Locomotion Research](https://arxiv.org/abs/1910.00093)** (2019) — 开源四足机器人 Solo 及其模块化力矩控制关节，采用现成件和 3D 打印件，便于各实验室复现动态腿式机器人。 · [代码](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware)
- **[A Water-Hydraulic, Electronics-Free Robotic Hand for Remote Manipulation with Adjustable Transmission-path Compliance](https://arxiv.org/abs/2611.39716)** (2026) — 人尺度双指水液压手：远程压力经 50 米细水管驱动手部，手端无电子元件，通过注水上游的气腔调节传动路径柔顺性。报告 7.5 MPa 下指尖力 144 N；在 50 米管上演示螺栓抓取与工具握持，并以柔顺模式夹持被外力移动的鸡蛋。
- **[Brick But Agile: A Compact, Modular Anthropomorphic LEGO Dexterous Hand for Education and Research](https://arxiv.org/abs/2611.39594)** (2026) — 首个乐高积木五指灵巧手：8 个主动输入驱动 18 个关节轴，非拇指手指用被动远端耦合与弹性回位适应接触；配 MuJoCo 模型和手动/序列/视觉遥操作/示教采集界面。报告复现全部 33 种 GRASP 抓取、Kapandji 10/10、指尖力 3.30 N、静态负载 2.35 kg。 · [项目页](https://bba.renjun.one/)
- **[WARM-T: A Whole Arm Teleoperation Framework for Dexterous Manipulation and Robot Learning](https://arxiv.org/abs/2612.03667)** (2026) — 开源整臂遥操作框架：用虚拟模型控制弥合人臂与机械臂的形态差异，同一算法即可驱动需要零空间控制的冗余机械臂并适配不同机型。演示了零空间控制关键的任务，并用采集数据训练自主操作策略。 · [项目页](https://cam-cambridge.github.io/warm-t-website)
- **[Self-Sensing Compliant Anthropomorphic Hand for Speed-Dictated Shared Force Control in Teleoperation](https://arxiv.org/abs/2611.32937)** (2026) — 利用柔顺腱驱手的弹性传动自传感：前臂电机盒内的电位计读取串联弹簧，无需任何外部传感器即估计关节状态与指力。基于此的接触感知共享控制（先跟随人手运动、本体感知检测到接触后切换为以抓取速度定设定点的指级力控）报告脆性与重物抓取成功率高于直接遥操作。 · [项目页](https://huijiang-wang.github.io/selfsensing-hand/)

**[查看全部 59 条 →](lists/hardware.zh-CN.md)**

<!-- radar:end -->

## 相关列表与学习资源

领域内其他优秀的资源整理，以及推荐给新手的课程和文档。本雷达与它们互补：提供搜索、每日论文流和中英双语要点。

<!-- resources:start -->

**相关列表**

- [Embodied-AI-Guide](https://github.com/TianxingChen/Embodied-AI-Guide) `中文` — 中文具身智能入门指南，从基础知识一路讲到各研究方向。
- [Embodied_AI_Paper_List (HCPLab-SYSU)](https://github.com/HCPLab-SYSU/Embodied_AI_Paper_List) — 配合具身智能综述的论文列表，按感知、交互、智能体与 sim-to-real 组织。
- [awesome-humanoid-robot-learning](https://github.com/YanjieZe/awesome-humanoid-robot-learning) — 专注于人形机器人学习的论文列表。
- [Awesome-Robotics-Foundation-Models](https://github.com/robotics-survey/Awesome-Robotics-Foundation-Models) — 机器人基础模型相关论文，来自综述《Foundation Models in Robotics》。
- [awesome-embodied-vla-va-vln](https://github.com/jonyzhang2023/awesome-embodied-vla-va-vln) — 持续更新的视觉-语言-动作（VLA）与视觉-语言导航（VLN）论文列表。

**课程与教材**

- [Robotic Manipulation (MIT 6.4210, Russ Tedrake)](https://manipulation.csail.mit.edu/) — 免费在线教材与课程，涵盖操作中的感知、规划与控制，附 Drake 交互笔记本。
- [Underactuated Robotics (MIT, Russ Tedrake)](https://underactuated.mit.edu/) — 免费在线教材，讲解行走、飞行、游动机器人的非线性动力学、最优控制与轨迹优化。
- [CS 285 Deep Reinforcement Learning (UC Berkeley)](https://rail.eecs.berkeley.edu/deeprlcourse/) — Sergey Levine 的深度强化学习课程，讲座视频与课件公开。
- [蘑菇书 EasyRL (Datawhale)](https://github.com/datawhalechina/easy-rl) `中文` — 广受欢迎的开源中文强化学习教程（从 Q-learning 到 PPO、DDPG、TD3），附代码，可在线阅读。
- [动手学强化学习 (Hands-on RL)](https://github.com/boyu-ai/Hands-on-RL) `中文` — 以可运行的 Jupyter 笔记本组织的中文强化学习教材，在线版见 hrl.boyuai.com。

**工具文档**

- [LeRobot documentation](https://huggingface.co/docs/lerobot) — Hugging Face LeRobot 实操文档：采集数据、训练 ACT/扩散/VLA 策略并在低成本机械臂上运行。
- [Isaac Lab documentation](https://isaac-sim.github.io/IsaacLab/) — NVIDIA GPU 并行机器人学习框架的文档与教程。
- [MuJoCo documentation](https://mujoco.readthedocs.io/) — MuJoCo 物理引擎的参考与建模指南（MJX、MJCF、Python 绑定）。

**社区**

- [古月居 (GuYueHome)](https://www.guyuehome.com/) `中文` — 历史悠久的中文 ROS 与机器人社区，提供教程与论坛。

<!-- resources:end -->

## 参与贡献

发现缺少的好论文、代码库、数据集或机器人，或者发现错误？欢迎 [提交 issue](https://github.com/hu-zlatan/embodied-ai-radar/issues/new)，或提交一个在 `data/curated/<主题>.yaml` 中新增条目的 PR。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

感谢贡献过条目的朋友：[@WhymustIhaveaname](https://github.com/WhymustIhaveaname)（[#1](https://github.com/hu-zlatan/embodied-ai-radar/pull/1)）。

## 项目如何运作

本仓库由 **AI 智能体**（Anthropic 的 Claude）按计划自动构建和维护，并由 [@hu-zlatan](https://github.com/hu-zlatan) 监督。智能体的工作章程见 [AUTOPILOT.md](AUTOPILOT.md)，笔记、决策和运行日志见 [`.autopilot/`](.autopilot)。数据绝不编造：未通过核验的条目会被修正或删除。

## 许可

代码：[MIT](LICENSE)。精选文本与数据：[CC BY 4.0](LICENSE-DATA.md)。arXiv 元数据：CC0，来自 [arXiv API](https://info.arxiv.org/help/api/index.html)。
