# Blender Asset Workflow

**Start here.** Paste this into a local Codex, Claude Code or DeepSeek Harness session. · [简体中文](README.zh-CN.md)

```text
Install or reuse the Blender skill in
2409324124/blender-asset-workflow-skill
on GitHub, then save a low-poly pickup
as a new .blend and render its tailgate
open and closed.
```

**Blender Asset Workflow** is an open-source skill that helps an AI agent turn a description into an editable Blender model. The agent runs Blender locally, inspects previews and refines individual parts. You can ask for a `.glb` export for a game engine or work on a detailed cinematic shot.

![Su-24M 07 banking over a mountain range, with a raised wing spoiler and twin glowing exhausts](docs/showcase/su-24m-flight.jpg)

*Su-24M 07 · Modeled and refined with Blender Asset Workflow. The aircraft was rendered in Cycles and composited over clouds and mountains. Only the [finished still](docs/showcase/su-24m-flight.jpg) is shared. The model and textures stay private.*

[Setup](#setup) · [Example prompts](#example-prompts) · [Modeling roadmap](docs/ROADMAP.md) · [Tests](#verify-the-result) · [License](#license)

## Setup

Use an agent that can run local commands and inspect images. The standard route uses **Blender, Python 3 and the Blender CLI**. No plug-in is required. If Blender is missing, the skill asks before installing it.

Already installed? Try an [example](#example-prompts). To install manually, copy only [`skills/blender-asset-workflow`](skills/blender-asset-workflow) into your project at the path below. Keep its `scripts/` and `references/` together.

| Local agent | Project path | Guide |
|---|---|---|
| Codex | `.agents/skills/blender-asset-workflow/` | [Windows walkthrough](docs/windows-codex.md) |
| Claude Code | `.claude/skills/blender-asset-workflow/` | [Project or personal install](docs/setup.md#install-the-skill) |
| DeepSeek Harness | `.dsh/skills/blender-asset-workflow/` | [DSH setup](docs/dsh.md) |

**Check the first result.** Open the new `.blend`, select the tailgate and check that it swings about the lower edge while the truck bed stays put. If the agent cannot find the skill or Blender, follow the [setup and troubleshooting guide](docs/setup.md).

## From low-poly models to game cinematics

We started with low-poly streets, shops and pickups. As agents got better at reading renders and revising geometry, we took on tracked vehicles, articulated assemblies and aircraft. For a close shot, repeated modeling, material and motion reviews can bring an asset close to game-cinematic quality.

| Low-poly scene | Detailed hard-surface prop |
|:---:|:---:|
| ![RIVET repair shop with a teal pickup](docs/showcase/rivet-locked-main.png) | ![Painted inspection gauge with glass, dial and controls](docs/experiments/presentation-transfer/06-final-native.png) |
| [Plan a scene and check its proportions](examples/minimal-shop/README.md) | [Compare the Blender and GLB finishes](docs/experiments/presentation-transfer.md) |

| Stage | What changed | Explore |
|---|---|---|
| Low-poly scenes | Check scale, silhouette and layout in simple white previews. | [Small shop example](examples/minimal-shop/README.md) |
| Wheeled vehicles | Keep the body, wheels and hinged panels editable. Check moving parts relative to their mounts. | [Part and pivot guide](skills/blender-asset-workflow/references/assembly.md) |
| Tracked vehicles | Check wheel profiles and track clearance, then compare paint and shading under matched lights. | [Vehicle guide](skills/blender-asset-workflow/references/armored-vehicles.md) · [T-90M and Tunguska study](docs/experiments/surface-ablation.md) |
| Fixed-wing aircraft | Shape the fuselage from sections, align markings and check control surfaces about their hinges. | [Aircraft guide](skills/blender-asset-workflow/references/aircraft-exteriors.md) |
| Cinematic close-ups | Refine the parts visible in the shot. Review the motion from a fixed camera and check the real-time export separately. | [Surface review](skills/blender-asset-workflow/references/surface-presentation.md) · [Motion checks](skills/blender-asset-workflow/references/asset-diagnostics.md) |

The skill loads specialist references as needed. [The roadmap](docs/ROADMAP.md) tracks further work on clearances, faster previews and interactive Blender sessions.

## Example prompts

**Refine an existing vehicle**

> Keep the hull and wheel centers unchanged. Refine the track return run and check the clearance under the side skirts. Save a new version and show me matching side views.

**Build an aircraft part**

> Model a small aircraft wing with a hinged flap. Show neutral and deployed poses from the same camera. Keep the markings attached to the right surfaces.

**Diagnose a surface problem**

> The stripe below the cockpit looks bent. Compare the white model, unlit paint and UV checker before editing the mesh. Show what changed from both sides.

## Verify the result

Ask the agent to reopen the saved file and show the actual previews. For a moving game asset, ask it to reimport the GLB and compare the requested motion with the source. Check the controls in your engine separately.

The [four diagnostic tools](skills/blender-asset-workflow/references/asset-diagnostics.md) inspect part ownership, hinge travel, surface layers and exported motion. The [review protocol](skills/blender-asset-workflow/references/independent-qa.md) distinguishes self-checks from independent review.

<details>
<summary>Run the regression suite</summary>

From a repository checkout, put Blender on `PATH` or set `BLENDER` to its executable. Without Blender the integration tests are skipped.

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

[Platform and test records](tests/RESULTS.md) · [Modeling experiments](docs/experiments/agent-comparison.md) · [Release notes](RELEASE-NOTES.md)

</details>

## License

[GPL-3.0-only](LICENSE) covers the code, skill and maintained text. Images in [`docs/showcase/`](docs/showcase) have a separate [license notice](LICENSING.md). See [image provenance](PROVENANCE.md) for the scope of each example.
