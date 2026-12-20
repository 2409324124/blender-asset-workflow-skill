# Blender Asset Workflow roadmap

[Try the skill](../README.md) · [中文快速开始](../README.zh-CN.md) · [Setup](setup.md) · [Test records](../tests/RESULTS.md)

## How the modeling workflow evolved

The first projects were low-poly scenes. An agent could turn a short description into a room or storefront, then use a render to find mistakes in the layout. More capable models made it practical to review smaller details, revise a single assembly and check the result again from the same viewpoint. That same process now reaches from a simple pickup to aircraft close-ups for game cinematics.

### 1. Low-poly scenes and props

Start with scale, silhouette and a few named parts. The [minimal shop](../examples/minimal-shop/README.md) saves a scene, a GLB and three views. An overhead cutaway reveals interior layout problems that the exterior hides. The [RIVET repair shop](showcase/rivet-locked-main.png) illustrates a separate finished low-poly scene.

### 2. Vehicles and mechanisms

As models gained moving parts, parent transforms and clearance became important. A tailgate rotates about its lower hinge. A tracked vehicle adds wheels, a return run and moving assemblies that need room to travel. The [vehicle guide](../skills/blender-asset-workflow/references/armored-vehicles.md) and [running-gear reference](../skills/blender-asset-workflow/references/tracked-running-gear.md) cover these relationships.

The [Tunguska study](cases/tunguska-refinement.md) records a useful failure. Local geometry improved and the files passed structural checks, but the overall finish was still rejected. A [controlled study of two tracked vehicles](experiments/surface-ablation.md) separates geometry, shading and lighting changes.

### 3. Aircraft and surface detail

[Fixed-wing guidance](../skills/blender-asset-workflow/references/aircraft-exteriors.md) adds fuselage sections, wing profiles, livery placement and control-surface hinges. Start with the specific configuration and viewing distance. If paint makes a straight nose look bent, compare the plain surface, unlit color and UVs from the same camera before editing the mesh.

The [four diagnostics](../skills/blender-asset-workflow/references/asset-diagnostics.md) from [PR #15](https://github.com/2409324124/blender-asset-workflow-skill/pull/15) also apply to other rigid assets. They report part ownership, sample hinge motion, isolate six surface views and compare native or exported poses. Their public tests use synthetic geometry.

### 4. Game-cinematic close-ups

The [Su-24M flight still](showcase/su-24m-flight.jpg) is a production example of this workflow. The project used successive passes on the aircraft silhouette, cockpit, markings, materials and moving surfaces. A body-fixed camera made the motion visible independently of the tracking shot. The finished shot also used lighting and compositing.

A real-time model has its own geometry budget, materials and animation targets. Reimport its actual GLB, check each requested motion and confirm input behavior in the engine. A cinematic render alone cannot answer those questions.

## Execution routes

| Route | Current evidence | Next check |
|---|---|---|
| Blender CLI and Python | The default, plug-in-free path. [Recorded tests](../tests/RESULTS.md) cover several Blender versions and platforms. | Measure startup, rebuild and preview costs on the same asset. |
| BlenderMCP | A [macOS smoke test](../tests/RESULTS.md#parametric-exterior-modeling-and-presentation--2026-11-24) covered reading and editing a local scene. | Build, edit, inspect, save and reopen an asset end to end. |
| DSH real-time bridge | [PR #10](https://github.com/2409324124/blender-asset-workflow-skill/pull/10) tested a persistent scene with a third-party plug-in and an isolated skill snapshot. | Repeat on clean installations, record discovery and verify recovery from failures. |

Choose a route based on the host's capabilities. The [setup guide](setup.md#tested-combinations) distinguishes tested agent and OS combinations from documented installation paths. Headless Blender can render previews. The reviewer still needs image access to inspect them.

## Milestones and acceptance criteria

| Priority | Workstream | How to check it |
|---|---|---|
| P0 | Local repairs and clearance | Check the changed part and its neighbors, including evaluated curves and modifiers. Preserve failing audit results and stop at the agreed repair limit. |
| P0 | BlenderMCP delivery | Complete the full scene cycle listed above in a documented agent, Blender and service configuration. Include failure handling. |
| P0 | DSH installation portability | Test a clean setup, skill selection, plug-in version, port conflicts, preview and teardown on each claimed platform. |
| P1 | Short user requests | Turn a brief into explicit constraints and labeled assumptions. Ask only about decisions that materially change the result. |
| P1 | Backend discovery | Detect CLI, bridge, image input and independent reviewer availability. Report any coverage lost when changing routes. |
| P1 | Comparable benchmarks | Hold the prompt and acceptance criteria fixed. Record agent, Blender, OS, startup, calls, time, tokens, image reads and outstanding defects. |
| P2 | Faster headless feedback | Measure the effect of partial edits and structured reports before committing to a persistent worker. Include recovery costs. |

## A repeatable next experiment

Revisit configuration C from the [DSH bridge report](../repro/dsh-forced-bridge/REPORT.md). Keep the prompt and bridge fixed, vary only the QA instructions and rebuild from an empty scene. Compare curtain and window-frame clearance, the arrangement of the soft furnishings, post-transform checks and handling of failed audits. The original targeted check flagged 15 of 16 pairs. Inspect each pair visually before counting it as a defect.

Further evidence includes the [geometry audit](experiments/asset-audit.md), [section loft](experiments/geometry-transfer.md), [material transfer](experiments/presentation-transfer.md), [36 isolated trials](experiments/agent-comparison.md) and [render feedback experiment](experiments/agent-feedback.md).
