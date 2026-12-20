# Local Blender diagnostics

Choose the smallest useful check. The helpers are optional and run independently with stock Blender Python. They have been exercised on Blender 4.5. Use a fresh background process with automatic script execution disabled. The examples run from the skill directory. Substitute absolute paths and place output in a private directory with an existing parent.

These tools open saved files, replace the process scene in memory, and never save or export the source. Existing reports and output directories are rejected. A failed audit exits nonzero with `--python-exit-code 1`. Check both process status and report. Input errors can occur before a report exists. Keep assets, generated images, node names, local notes, hashes and error logs private unless expressly cleared for sharing.

## Part inventory

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P scripts/part_manifest.py -- --source fixture.blend --report parts.json
```

Use a saved BLEND or GLB. The [inventory helper](../scripts/part_manifest.py) includes hidden objects in the active scene. Its mesh counts describe the object's data before modifiers. Reimported GLB counts refer to the imported mesh. Compare evaluated bounds separately with the existing scene inspector.

Optional `--keys fields.json` maps report fields to string custom properties. The defaults are shown below. Override only the keys you need.

```json
{"id":"part_id","label":"part_label","role":"part_role","region":"part_region","owner":"motion_owner","note":"maintenance"}
```

Author a unique stable ID for any part that must survive renaming. Duplicate IDs are rejected. Missing IDs receive a temporary `name:` prefix. A declared owner is the author's own text. The nearest object or ancestor with an action, NLA track, driver or constraint is listed separately as a candidate. Verify motion by sampling. A keyed color, a muted track or a camera animation can otherwise be misleading.

## Rigid hinge

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P scripts/hinge_audit.py -- --source fixture.blend --config hinge.json --report travel.json
```

This example checks an oblique hinge in a moving carrier.

```json
{
  "mount": "Carrier",
  "part": "Chart",
  "axis": [[0.25,0,0],[0.25,1,1]],
  "marker": [0,0,0],
  "samples": [[0,0],[15,35],[30,0],[45,-20],[60,0]],
  "distance_tolerance": 0.0001,
  "angle_tolerance_deg": 0.04
}
```

- Define two distinct axis points **in the mount's local coordinates**. Positive rotation follows the right-hand rule from the first point to the second. Select the visible part, even when an intermediate pivot drives it.
- Use one off-axis point in part-local coordinates, or replace `marker` with `"vertex": 0` for a stable evaluated vertex index. A virtual marker measures object motion. A vertex also samples the visible mesh. Avoid topology-changing modifiers for vertex tracking.
- Sample pairs are [source frame, signed degrees] for BLEND. For GLB supply the imported `clip` name and [time in seconds, signed degrees]. Times increase strictly. Start and finish at relative zero. Include a measurable excursion, both signs where the joint supports them, and intermediate states. Angles are signed offsets from rest within a half-turn in either direction. Multi-turn wheels and guided translation need a different contract.
- The [hinge helper](../scripts/hinge_audit.py) removes mount motion. It checks both axis points, marker radius and axial slide, signed travel and the relative linear transform against the requested rotation. Distances use mount-local Blender units. Select tolerances from the scale and accuracy required by the task. The sample values belong to the synthetic fixture.

## Aligned surface passes

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P scripts/surface_diagnosis.py -- --source fixture.blend --output-dir passes --direction 0 -1 1 --size 480 320
```

The [surface helper](../scripts/surface_diagnosis.py) freezes visible evaluated meshes in a disposable CPU Cycles scene. It considers meshes with both viewport visibility and a render-enabled collection path. It excludes cameras, hidden meshes, curves and instances. Use `--only MeshName` repeatedly for a subset, or `--exclude MeshName` for named set dressing. A large floor can make a valid automatic frame unreadable. Inspect the overview, then exclude only confirmed background objects or choose a fixed crop. Filters are recorded and misspelled names fail. The camera vector points from the center toward the camera. Default framing fits this snapshot. For cross-version comparison hold `--center X Y Z --width W` and the direction and dimensions fixed. Width is the orthographic horizontal span. Optional `--frame F` is a Blender frame after loading or importing. Optional `--samples N` controls cost.

| Output | Evidence |
|---|---|
| `white.png` | Plain diffuse shading under the review lights |
| `base_color.png` | Unlit surface color, including direct base-color inputs |
| `uv.png` | Checker on the active render UV layer. Magenta marks missing UVs. |
| `normal.png` | World-space normal input, or shading normal, remapped to display colors |
| `no_normal.png` | Review lighting with direct Principled normal and coat normal links disconnected |
| `lit.png` | Original materials under the same review lighting |
| `diagnosis.json` | Camera, frame, source and image hashes, missing UVs and material fallbacks |

For best results use a Principled BSDF directly connected to the Cycles material output. Direct Principled alpha is respected in diagnostic replacements. Material groups, mixes and other shaders may fall back to viewport color and shading normals. Check the reported fallbacks. Object-dependent shading, generated coordinates, alternate UV sets, displacement and transparency can require dedicated probes. Images are review aids. See [how to isolate the cause](surface-presentation.md#isolate-a-suspected-shape-or-finish-defect).

## Native and exported motion

```sh
blender -b -Y --factory-startup --python-exit-code 1 -P scripts/export_motion_audit.py -- --source fixture.blend --glb fold.glb --config motion.json --report motion-result.json
```

The [comparison helper](../scripts/export_motion_audit.py) samples the saved native scene first, clears it, then imports the actual GLB in a factory-empty scene. For a named clip it restores the imported local rest transforms before activating that clip's action slots. Blender 4.5 records these transforms when the bundled importer's animation UI option is enabled. The helper toggles that option in the isolated process, restores it and does not save preferences. If the importer cannot supply the rest data, treat the result as unsupported. The following example pairs a 30 fps native scene with a clip starting at time zero at frame 0.

```json
{
  "clip": "Fold",
  "samples": [[0,0],[15,0.5],[30,1],[45,1.5],[60,2]],
  "nodes": [
    {"source":"Pin","space":"local","target_parent":"Carrier"},
    {"source":"Chart","target":"Chart","space":"world"},
    {"source":"Blue","space":"local","motion":"fixed"}
  ],
  "position_tolerance": 0.0001,
  "basis_tolerance": 0.0001
}
```

Replace `Fold` with the exact imported track name. Each pair maps a native frame to **GLB seconds**. Explicit pairs support different frame rates and shifted origins. Use existing object names from each inventory. `target` defaults to `source`. Specify `target_parent` when hierarchy matters, using null for an expected root. World space includes ancestors. Local space compares each object relative to its immediate parent. A local test catches a pin that rides along with the carrier yet never turns.

Position error is Euclidean distance in Blender units. Basis error is the largest length of the differences between corresponding transformed unit vectors, sensitive to rotation, scale and reflection. Every requested sample must match both limits. A moving node must also depart from its initial transform beyond at least one limit on **both** sides. A fixed node must stay within both limits. Use sufficient temporal coverage. Matching endpoints alone can miss an excursion.

For a single pose, replace `clip` and `samples` with `"pose_frame": 0` and omit all `motion` fields. This compares the source frame with imported frame 0 and reports `pose_only`. It makes no animation claim.

When an exporter deliberately rebuilds local axes as well as world coordinates, a world-space contract may declare `"rebase":{"basis":[[0,-1,0],[1,0,0],[0,0,1]],"offset":[0,0,0]}`. The basis must be a proper orthonormal rotation R. The comparison maps native position p to R p + offset and native linear part A to R A Rᵀ. Use only a documented conversion known before testing. Blender's ordinary GLB reimport already handles glTF axis conversion.

These checks cover rigid object transforms. Shape keys, bones, collisions, continuous clearance, input bindings and visual quality require separate evidence. A failed or unsupported check must remain visible in the handoff.
