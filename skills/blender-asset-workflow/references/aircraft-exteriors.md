# Fixed-wing aircraft exteriors and visible mechanisms

Use the sections relevant to the requested exterior, revision or animation. Keep the model's assumed dimensions, deflections and timing separate from measured aircraft data. An exterior review establishes visual plausibility and behavior in the requested deliverable. Aerodynamic performance and control laws require separate evidence.

## Establish the configuration before comparing outlines

- Identify the variant, period, side, flight or ground state, gear position, wing configuration and any removable fittings that affect the disputed area. For an original design, record the intended visual and mechanical behavior.
- Define forward, port and up in the asset frame, a reference plane and an origin. State whether quoted length includes nose probes, whether span includes tip fittings and which sweep position the span refers to. A parked aircraft's height may depend on gear compression and ground attitude.
- Register each view to shared landmarks with uniform scale. Useful landmarks include the windshield foot, intake lip, wing root break, tail root and nozzle plane. Reserve another view for a cross-check. Treat perspective, lens and obscured contours as sources of uncertainty. Record observed, inferred and art-directed details separately.
- If references disagree, resolve the configuration or leave a dimension provisional. Preserve a known-good baseline while the ambiguity remains.

## Construct the visible shape

Use [section lofting](parametric-surfaces.md) where sections have corresponding landmarks.

**Fuselage.** Lay out stations along a common longitudinal datum. At a change in contour, record the vertical offset, width, crown, belly and shoulder or chine. Connect homologous features from one station to the next. Check the paths of these landmarks along the body. Preserve a deliberate crease and look for accidental kinks across the intervening smooth skin. Add control sections where the shape demands them. Do not add rings merely to hide poor correspondence. [NASA OpenVSP modeling introduction](https://www.nasa.gov/reference/openvsp-modeling-introduction/) and [surface continuity](https://www.nasa.gov/reference/openvsp-skinning/).

**Wing and tail.** Specify each root, break and tip section by span station, chord, leading-edge position, section height and thickness profile. State the chord fraction used to measure sweep, the axis used for twist and the reference for dihedral. A leading-edge sweep angle and a quarter-chord sweep angle can differ on a tapered wing. Keep built-in twist distinct from whole-panel articulation. Inspect the planform from above, elevation and tip height from the front, then the profile and root fairing in a grazing view. [NASA OpenVSP wings](https://www.nasa.gov/reference/openvsp-wings/).

**Local details.** Match the layers visible at the intended viewing distance.

| Region | Model and inspect | Failure worth isolating |
|---|---|---|
| Canopy | Sill, pressure shell, glazing, seal and frame. Compare the bow in side and oblique views. | A misplaced paint line or a floating frame changes the apparent nose slope. |
| Inlet and exhaust | Outer profile, lip radius, throat, visible inside wall and fairing. Look into the opening and across its edge. | A thin rim reads as a tube. A shared generator may accidentally change the opposite end of a nacelle. |
| Probe or antenna | Mount, sleeve, taper and tip relative to the local skin. | A mirrored fitting duplicates an asymmetric feature or changes measured length. |
| Wing root | Fixed glove, moving panel and any real covering. Compare the swept envelope with the fixed shell. | A visible construction guide is mistaken for a mechanical bearing or vice versa. |

Use editable loops where section shape, a split line or an opening may change. Compare authored polygons, evaluated geometry and exported triangles as separate counts. Choose topology for the feature and target distance. A global quad percentage says little about the continuity of one critical highlight.

## Livery and perceived shape

If a painted feature makes a straight structure look bent, use the [registered surface checks](surface-presentation.md#isolate-a-suspected-shape-or-finish-defect) before editing the body.

For a stripe intended to track a body datum, a local normalized section height can move the stripe as the shell tapers. Try a datum-based projection on a copy. A stripe that follows a real curved seam should retain that curvature. Inspect both sides, the underside transition, texel distortion and new UV inversions. Verify that approved geometry and motion stayed intact.

Build panel lines, paint, service labels, staining and micro-relief as separable layers where revision cost warrants it. Distinguish mirrored geometry from readable text. Verify each marking's location, orientation and physical owner with the panel both closed and displaced. Keep fictional identifiers in the asset's own livery specification.

## Establish the mechanism before posing

Identify fixed skin, movable skin, covers and linkage from variant-specific evidence. A fixed stabilizer with a hinged elevator and an all-moving stabilator have different boundaries. A seam alone is weak evidence for an extra joint. Confirm the role of ailerons, spoilers, flaps and slats individually when relevant. [NASA stabilator comparison](https://www.nasa.gov/aeronautics/aeronautics-stem/bga/stabilator-simulator/).

For each requested motion, apply the [assembly checks](assembly.md#moving-assemblies-and-maintenance). Distinguish the rest transform, physical boundary and source of any limit.

- **Hinge.** Identify two separated points on the physical hinge line in one named coordinate space. A tilted hinge needs an oriented local frame. The fixed mount owns the axis. The animated pivot owns moving skin and attached markings.
- **Nested motion.** A flap attached to a sweeping panel inherits the panel transform before local deployment. Paint crossing a moving boundary needs a corresponding split or a material assignment on each owner.
- **Guided mechanism.** If the surface translates as it rotates, represent its path or bake the visible movement. A single fixed hinge may be insufficient. Keep a separate record for sliding rails and linkage endpoints.
- **Maintenance.** Classify a visible cap, a diagnostic guide and a functional pivot separately. Before removing one, check animated descendants, constraints and exported node targets. Confirm the remaining motion in a reopened copy.

## Test what the viewer should see

1. Compare neutral, both relevant directions, at least one intermediate state and return to neutral. For a hinge, express measurements in the mount's frame. Points on the axis should remain fixed there. Track a point away from the axis to test the sign and visible travel. Test paired surfaces for the intended same or opposite motion, including mirrored parents.
2. Inspect supported combinations, especially near closest approach. Include any carried rails, edge seals, labels and fairings. Report sampled coverage and model-relative tolerances. A few clean frames cannot prove clearance throughout continuous motion.
3. For a flight shot, replay the same control samples from a body-fixed camera. Check entry, hold, reversal and recovery. Select the participating surfaces from the design or reference. Keep a separate deployment demonstration when the main shot calls for a clean wing.
4. [Check each deliverable separately](verification.md#state-precisely-where-motion-exists). Compare the same landmark in a shared frame after conversion.

Preserve the relevant observations, confidence and unverified states. Keep machine-specific paths, aircraft-specific values, runtime budgets and aesthetic approval in the project record.
