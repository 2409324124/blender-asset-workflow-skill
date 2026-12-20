# Provenance and asset boundaries

The repository owner states that the included images and original content are their own creations. This records the owner's authorship statement, not an independent legal warranty. Repository-maintained code, skill instructions and text are GPL-3.0-only; showcase images remain separately scoped in [LICENSING.md](LICENSING.md).

## Workflow and code

- Workflow concepts were generalized from the owner's earlier `blender-svg-refinement` and `cad-vehicle-motion-skills` work: accepted-baseline preservation, semantic reference calibration, articulation and actual-file verification. Historical project models, game integrations and domain-specific executable assets are not included.
- The reusable helpers, minimal-shop example and neutral regression fixtures were authored for this repository. The minimal shop is an author-provided procedural example, not an independent cold-context test.
- External Blender and Python software retain their own licenses. No external models, textures or real-company logos are required by the bundled example. External documentation links are references, not bundled third-party content.

## Showcase images

| File | Origin and meaning |
| --- | --- |
| `docs/showcase/su-24m-flight.jpg` | Owner-supplied Su-24M 07 flight still selected for the README. The aircraft was modeled and refined in Blender using this workflow. A Cycles render of the aircraft was composited with the environment. The supplied 2954 × 1432 JPEG is preserved byte for byte, including its Display P3 color profile. The aircraft project informed the fixed-wing reference. Only this finished still is published. |
| `docs/showcase/rivet-locked-main.png` | Owner-selected RIVET tire-and-repair scene with a teal pickup, tires and a fenced yard. The supplied PNG contains only IHDR/IDAT/IEND chunks and was copied byte-identically. |
| `docs/showcase/morvi-white-v01.png` | Final white preview from the original fictional MORVI café built during the independent frozen-v0.1 functional test. The tester reported procedural geometry and fictional branding without external assets. It is historical v0.1 evidence, not a current-version rerun. |
| `docs/showcase/gunstore-street.png` | Earlier four-store street with the NIGHT SHIFT gun shop, illustrating the historical project that motivated the workflow. It is not an independent generic-skill test output. |

The portable skill excludes the source scenes, models, textures and project-specific builders for these showcases. Ancillary metadata was removed from the café and historical-street copies without altering decoded pixels. The RIVET source required no metadata removal. Image inclusion does not make the images GPL-licensed or grant a standalone image redistribution license; see the separate scope notice.

## Tunguska iteration case

The model-only images under `docs/showcase/tunguska/` were generated during the owner-requested procedural exterior study and uploaded as case evidence, not an accepted realistic showcase. The two PNGs compare v03r1/v04 geometry; one JPEG compares two material iterations, and another shows read-only low-front/side shape diagnostics. No real-reference photo pixels, imported commercial meshes or external textures are bundled. These images follow the existing separately scoped showcase policy in [LICENSING.md](LICENSING.md); no new standalone redistribution license is asserted.

The [case note](docs/cases/tunguska-refinement.md) and [evidence summary](docs/cases/tunguska-evidence.json) record status, artifact hashes, source limitations and unverified photo attribution. The case does not certify dimensions, functionality or whole-vehicle resemblance. Native models/full build scripts and third-party reference photographs remain outside this documentation change.

## Hard-surface transfer experiments

The follow-up audit used a private archive locally. Its authors did not grant an open-source license for that archive. The new experimental text reports measurements and conclusions. The new generic helpers and civilian demonstration assets were authored independently. Private generator source, model binaries, scene-derived render sheets and reference photos stay outside the public experiment package. The pre-existing Tunguska showcase remains subject to its separate image policy. The bench gauge shown in the README comes from the [material transfer experiment](docs/experiments/presentation-transfer.md). Its [procedural fixture](tests/surface_fixture.py) is available for local testing.
