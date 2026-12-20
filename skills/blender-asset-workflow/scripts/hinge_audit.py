"""Check a rigid hinge against a specified line and signed poses in the mount frame."""
import math
from pathlib import Path
import sys

from mathutils import Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_common as audit


def marker_at(obj, deps, contract):
    if "marker" in contract:
        return audit.vector(contract["marker"])
    index = contract["vertex"]
    if obj.type != "MESH" or type(index) is not int or index < 0:
        raise ValueError("vertex requires a mesh and a nonnegative integer index")
    mesh = obj.evaluated_get(deps).data
    if index >= len(mesh.vertices):
        raise ValueError("marker vertex missing from evaluated mesh")
    return audit.vector(list(mesh.vertices[index].co))


def check(scene, spec, glb):
    audit.fields(spec, ["part", "mount", "axis", "samples", "distance_tolerance",
                        "angle_tolerance_deg"], ["vertex", "marker", "clip"])
    if ("marker" in spec) == ("vertex" in spec):
        raise ValueError("choose one local marker or evaluated vertex")
    if glb != ("clip" in spec):
        raise ValueError("specify clip for GLB only")
    span = audit.select_clip(scene, spec["clip"]) if glb else None
    rate = scene.render.fps / scene.render.fps_base if glb else 1
    part, mount = (audit.find(scene, spec[k]) for k in ("part", "mount"))
    if part == mount:
        raise ValueError("part and mount must be distinct")
    tol = audit.number(spec["distance_tolerance"], positive=True)
    deg_tol = audit.number(spec["angle_tolerance_deg"], positive=True)
    start, end = map(audit.vector, spec["axis"])
    axis = end - start
    if axis.length <= tol:
        raise ValueError("hinge endpoints must be distinct beyond the distance tolerance")
    axis.normalize()
    poses = list(audit.samples(spec["samples"]))
    if poses[0][1] != 0 or poses[-1][1] != 0:
        raise ValueError("start and finish at neutral")
    if not any(abs(d) > deg_tol for _, d in poses) or any(abs(d) >= 180 for _, d in poses):
        raise ValueError("include a measurable excursion, with signed angles inside (-180, 180)")

    results = []
    for sample, (time, expected) in enumerate(poses):
        deps = audit.set_frame(scene, time * rate, span)
        local = audit.world(mount, deps).inverted() @ audit.world(part, deps)
        point = local @ marker_at(part, deps, spec)
        arm = point - start
        signed_depth = axis.dot(arm)
        radial = arm - signed_depth * axis
        if sample == 0:
            inverse_rest = local.inverted()
            zero_radius, zero_depth = radial.copy(), signed_depth
            if zero_radius.length <= tol:
                raise ValueError("select an off-axis marker beyond the distance tolerance")
        delta = local @ inverse_rest
        drift = max((delta @ p - p).length for p in (start, end))
        angle = math.degrees(math.atan2(axis.dot(zero_radius.cross(radial)), zero_radius.dot(radial)))
        angular_error = abs((angle - expected + 180) % 360 - 180)
        rotation = Matrix.Rotation(math.radians(expected), 3, axis)
        linear = delta.to_3x3() - rotation
        basis_error = max(col.length for col in linear.col)
        # A rigid angular error of theta displaces any unit vector by at most this chord.
        basis_limit = 2 * math.sin(math.radians(deg_tol) / 2)
        radius_error = abs(radial.length - zero_radius.length)
        depth_error = abs(signed_depth - zero_depth)
        expected_point = start + zero_depth * axis + rotation @ zero_radius
        point_error = (point - expected_point).length
        limits = {"axis_drift": (drift, tol), "radius_error": (radius_error, tol),
                  "axial_slide": (depth_error, tol), "angle_error_deg": (angular_error, deg_tol),
                  "basis_error": (basis_error, basis_limit),
                  "marker_error": (point_error, tol + zero_radius.length * basis_limit)}
        failed = [k for k, (value, limit) in limits.items() if not value <= limit]
        results.append({"time": time, "expected_deg": expected, "measured_deg": angle,
                        **{k: value for k, (value, _) in limits.items()}, "failures": failed})
    return results


def main():
    args = audit.parse(audit.arguments(__doc__, config=True))
    spec = audit.config(args.config)
    glb = args.source.suffix.lower() == ".glb"
    report = {"source": audit.evidence(args.source), "contract_sha256": audit.sha256(args.config),
              "passed": False, "time_unit": "seconds" if glb else "frame",
              "scope": "Sampled rigid hinge only. Clearance untested."}
    try:
        results = check(audit.load(args.source, reset_pose=glb), spec, glb)
    except (RuntimeError, ValueError) as exc:
        report["error"] = str(exc)
        audit.write_json(args.report, report)
        raise
    report.update(part=spec["part"], mount=spec["mount"], clip=spec.get("clip"),
                  distance_tolerance=spec["distance_tolerance"],
                  angle_tolerance_deg=spec["angle_tolerance_deg"],
                  samples=results, passed=all(not r["failures"] for r in results))
    audit.write_json(args.report, report)
    if not report["passed"]:
        raise RuntimeError("hinge travel differs from contract, see report")


if __name__ == "__main__":
    main()
