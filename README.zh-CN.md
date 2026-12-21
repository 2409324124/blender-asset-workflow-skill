# Blender Asset Workflow

**从这里开始。** 把下面这句话发给本机的 Codex、Claude Code 或 DeepSeek Harness。 · [English](README.md)

```text
请安装或复用 GitHub 仓库
2409324124/blender-asset-workflow-skill
里的建模 Skill，做一辆低多边形皮卡，
另存为新的 .blend 文件，给我看
尾门打开和关闭时的两张渲染图。
```

**Blender Asset Workflow** 是一套开源的 AI 建模 Skill。你描述想做的东西，智能体就在本机运行 Blender，建立可编辑的三维模型，再根据预览逐件精修。你可以让它导出游戏引擎用的 `.glb`，也可以继续打磨过场动画里的特写镜头。

![Su-24M 07 号机掠过雪山云海，近侧机翼的扰流板抬起，双发动机喷口发亮](docs/showcase/su-24m-flight.jpg)

*Su-24M 07 号机 · 使用 Blender Asset Workflow 建模并逐步精修。飞机由 Cycles 渲染，再与云海、山体合成。这里仅展示[成片截图](docs/showcase/su-24m-flight.jpg)，模型和贴图保留在私有工程中。*

[安装](#安装) · [示例指令](#示例指令) · [建模路线图](docs/ROADMAP.md) · [验收](#验收) · [许可](#许可)

## 安装

准备一个可以执行本机命令、查看图片的智能体。基础环境包括 **Blender、Python 3 和可调用的 Blender 命令行**，无需额外插件。若未发现 Blender，Skill 会在安装前询问你。

首次使用可以直接复制开头的指令。已经安装过，可以跳到[示例指令](#示例指令)。手动安装时，只需将 [`skills/blender-asset-workflow`](skills/blender-asset-workflow) 整个目录复制到项目中的对应位置，保留里面的 `scripts/` 和 `references/`。

| 本机智能体 | 项目内安装位置 | 详细说明 |
|---|---|---|
| Codex | `.agents/skills/blender-asset-workflow/` | [Windows 操作指南](docs/windows-codex.md) |
| Claude Code | `.claude/skills/blender-asset-workflow/` | [项目级与个人安装](docs/setup.md#install-the-skill) |
| DeepSeek Harness | `.dsh/skills/blender-asset-workflow/` | [DSH 配置](docs/dsh.md) |

**第一次怎么验收？** 打开新生成的 `.blend`，选中尾门，检查它能否绕下沿转动，同时保持货斗不动。智能体找不到 Skill 或 Blender 时，可以查看[安装与排障指南](docs/setup.md)。

## 从低多边形到游戏 CG 近景

我们从低多边形街景、店铺和皮卡起步。随着模型理解渲染图和局部修改几何体的能力提升，工作流逐步扩展到履带车辆、可动机械和航空器。对近景镜头反复打磨外形、材质和动作，成品已经可以接近游戏过场 CG 的视觉效果。

| 低多边形场景 | 精细硬表面道具 |
|:---:|:---:|
| ![RIVET 修理铺和一辆青绿色皮卡](docs/showcase/rivet-locked-main.png) | ![带玻璃、表盘和旋钮的涂装仪表](docs/experiments/presentation-transfer/06-final-native.png) |
| [学习场景布局和比例检查](examples/minimal-shop/README.md) | [对比 Blender 和 GLB 中的材质](docs/experiments/presentation-transfer.md) |

| 阶段 | 能做什么 | 参考 |
|---|---|---|
| 低多边形场景 | 用白模检查尺寸、剪影和空间布局。 | [小店示例](examples/minimal-shop/README.md) |
| 轮式车辆 | 车身、车轮和活动门板分开建模，检查部件相对安装座的运动。 | [部件与转轴](skills/blender-asset-workflow/references/assembly.md) |
| 履带车辆 | 核对轮组外形和履带间隙，在相同灯光下比较漆面与明暗。 | [载具建模](skills/blender-asset-workflow/references/armored-vehicles.md) · [T-90M 与通古斯卡对照](docs/experiments/surface-ablation.md) |
| 固定翼航空器 | 按截面构造机身，对齐蒙皮标识，检查操纵面是否沿铰链转动。 | [航空建模专项](skills/blender-asset-workflow/references/aircraft-exteriors.md) |
| 游戏 CG 近景 | 精修镜头能看见的部位，用固定机位检查动作，单独验证实时版导出件。 | [表面诊断](skills/blender-asset-workflow/references/surface-presentation.md) · [动作检查](skills/blender-asset-workflow/references/asset-diagnostics.md) |

各专项按任务需要加载。[后续路线图](docs/ROADMAP.md)还包括运动间隙检查、预览提速和实时 Blender 交互。

## 示例指令

**精修已有载具**

> 保留已确认的车体和轮心位置，调整回程履带与侧裙装甲之间的间隙。另存一个版本，用同一机位给我看调整前后的侧视图。

**制作航空部件**

> 给一段机翼做可动襟翼。用同一个机位展示收起和放下两个姿态，检查跨越接缝的涂装是否跟随各自的翼面。

**排查表面问题**

> 座舱下面的色带看着像弯了。先对比白模、无光照底色和 UV 棋盘，再判断是否需要改网格。修好后给我看机身两侧的对比。

## 验收

让智能体重新打开保存好的文件，并展示实际预览。对于可动游戏资产，再把 GLB 导回空场景，逐项比较需要的动作。游戏内的操作响应还要进入目标引擎检查。

[四个诊断工具](skills/blender-asset-workflow/references/asset-diagnostics.md)分别检查部件归属、铰链行程、材质分层和导出动作。[审查规范](skills/blender-asset-workflow/references/independent-qa.md)说明了自检和独立审阅的区别。

<details>
<summary>运行回归测试</summary>

在完整仓库的根目录执行。将 Blender 加入 `PATH`，或将 `BLENDER` 设为可执行文件路径。找不到 Blender 时，依赖它的集成测试会跳过。

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

[平台与测试记录](tests/RESULTS.md) · [建模实验](docs/experiments/agent-comparison.md) · [版本记录](RELEASE-NOTES.md)

</details>

## 许可

代码、Skill 和仓库维护的文字使用 [GPL-3.0-only](LICENSE)。[展示目录](docs/showcase)中的图片适用[单独的许可说明](LICENSING.md)，各案例的来源和展示范围见[图片来源记录](PROVENANCE.md)。
