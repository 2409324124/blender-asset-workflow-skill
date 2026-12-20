# Set up Blender Asset Workflow

[English quick start](../README.md) · [中文快速开始](../README.zh-CN.md) · [Windows and Codex](windows-codex.md) · [DSH](dsh.md)

Use an agent session on a machine where it can read and write project files, run Blender and inspect images. A remote session needs its own Blender installation. The agent writes task-specific Blender Python using the [skill instructions](../skills/blender-asset-workflow/SKILL.md), reference guides and optional helper scripts.

## Install the skill

For a manual install, copy the whole [`skills/blender-asset-workflow`](../skills/blender-asset-workflow) folder from the checkout. Choose one destination. Keep an existing copy intact until you decide how to update it.

| Host | Project destination | Personal destination |
|---|---|---|
| Codex | `.agents/skills/blender-asset-workflow` | `~/.agents/skills/blender-asset-workflow` |
| Claude Code | `.claude/skills/blender-asset-workflow` | `~/.claude/skills/blender-asset-workflow` |
| DeepSeek Harness (DSH) | `.dsh/skills/blender-asset-workflow` at the project root | Use the [project setup guide](dsh.md) |

The installed directory should contain `SKILL.md`, `references/` and `scripts/`. Keep examples, showcase images and private models outside this directory.

### Prefer a setup-only message?

Copy the request for your host into a local session. These requests check the installation without building a model.

**Codex**

```text
Install skills/blender-asset-workflow from
https://github.com/2409324124/blender-asset-workflow-skill
in ~/.agents/skills/ without overwriting an existing copy.
Confirm the loaded SKILL.md path, check Python and run the
isolated Blender probe. Ask before installing Blender.
```

On Windows the corresponding user folder is `%USERPROFILE%\.agents\skills\blender-asset-workflow`. The [Windows guide](windows-codex.md) includes PowerShell steps and a bounded probe.

**Claude Code**

```text
Install skills/blender-asset-workflow from
https://github.com/2409324124/blender-asset-workflow-skill
in ~/.claude/skills/ without overwriting an existing copy.
Confirm the loaded SKILL.md path, check Python and run the
isolated Blender probe. Ask before installing Blender.
```

**DeepSeek Harness**

```text
Install skills/blender-asset-workflow from
https://github.com/2409324124/blender-asset-workflow-skill
in this project's .dsh/skills/ without overwriting an existing copy.
Confirm dsh can load it, run the isolated Blender probe and
check image input and reviewer access. Ask before installing Blender.
```

For Windows, start with [Windows DSH](../skills/blender-asset-workflow/references/windows-dsh.md). Configure credentials using the [authentication guide](../skills/blender-asset-workflow/references/dsh-authentication.md).

## Confirm discovery and Blender access

1. Ask the agent to locate `blender-asset-workflow`, load `SKILL.md` and show the actual path. Restart or reload its skill catalog if the entry is missing. Check whether a different installation shadows the one you intended to use.
2. Check Python 3 and run one isolated Blender background probe with a 30-second timeout. Use the same executable you plan to model with. This probe prints the version and exits without loading a user project.

   ```sh
   blender -b -Y --factory-startup --python-exit-code 1 --python-expr "import bpy; print(bpy.app.version_string)"
   ```

3. If the executable exists but the probe fails, retain the startup error. If Blender is absent, follow the [installation guide](../skills/blender-asset-workflow/references/blender-install.md) and confirm the location and permissions before installing.
4. Try the first build in the [README](../README.md). Reopen the new file, check the individual parts and compare the requested views. An agent without image input should report that visual review remains open.

On macOS also check `/Applications/Blender.app/Contents/MacOS/Blender` and `~/Applications/Blender.app/Contents/MacOS/Blender`. For repository tests, set `BLENDER` to the executable path only. An invalid explicit value is an error.

## Try the included scene

The [minimal shop](../examples/minimal-shop/README.md) is a complete procedural example. Run it from a full checkout on Linux.

```sh
git clone https://github.com/2409324124/blender-asset-workflow-skill.git
cd blender-asset-workflow-skill
python3 examples/minimal-shop/run_example.py --output ./runs/shop-001 --max-rss-mib 2048
```

Use a new output directory and choose a memory budget appropriate to your machine. The example saves BLEND and GLB files, three previews and verification reports. Its runner uses Linux-specific sampled memory monitoring. Windows users can follow the [direct Blender steps](../examples/minimal-shop/README.md#windows-direct-blender-route) without that guard. Arrange [independent review](../skills/blender-asset-workflow/references/independent-qa.md) separately.

## Tested combinations

| Agent | Windows | Linux | macOS |
|---|---|---|---|
| DSH | Tested with Blender 5.2.3 | Tested with Blender 4.3.2 | Documented |
| Codex | Tested | Documented | Documented |
| Claude Code | Documented | Documented | Documented |

“Documented” means setup instructions are available. A full run for that particular agent and OS is still unconfirmed in the project records. [Platform tests](../tests/RESULTS.md) include separate Blender CLI checks on macOS. [PR #15](https://github.com/2409324124/blender-asset-workflow-skill/pull/15) records the four diagnostic helpers on Blender 4.5.16 LTS. See also the [Windows test log](../tests/WINDOWS-DSH.md).

## Optional interactive routes

The default route uses Blender's Python API and command line. For a persistent scene, the [DSH bridge experiment](../repro/dsh-forced-bridge/REPORT.md) tested a third-party plug-in with an isolated skill snapshot. Use the [exact reproduction instructions](../repro/dsh-forced-bridge/REPRODUCE.md) for that combination. The portable bundle does not include the plug-in.

The [BlenderMCP smoke test](../tests/RESULTS.md#parametric-exterior-modeling-and-presentation--2026-11-24) covers a local scene read and geometry edits. Full end-to-end delivery remains on the [roadmap](ROADMAP.md).
