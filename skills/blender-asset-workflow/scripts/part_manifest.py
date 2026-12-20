"""Inventory semantic parts, parent links and evidence for motion ownership."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_common as audit

DEFAULTS = {"id": "part_id", "label": "part_label", "role": "part_role",
            "region": "part_region", "owner": "motion_owner", "note": "maintenance"}


def property_text(obj, key):
    value = obj.get(key)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{obj.name}: {key} needs a nonempty string")
    return value


def hints(obj):
    """Potential drivers only. A keyed custom property need not move an object."""
    sources = []
    data = obj.animation_data
    if data:
        if data.action:
            sources.append("action")
        if data.nla_tracks:
            sources.append("nla")
        if data.drivers:
            sources.append("driver")
    if obj.constraints:
        sources.append("constraint")
    return sources


def inventory(scene, keys):
    audit.fields(keys, [], DEFAULTS)
    keys = {**DEFAULTS, **keys}
    if any(not isinstance(p, str) or not p.strip() for p in keys.values()):
        raise ValueError("property keys must be nonempty strings")
    objects = sorted(scene.objects, key=lambda obj: obj.name)
    if not objects:
        raise ValueError("empty scene")
    ids, rows, seen = {}, [], set()
    for obj in objects:
        explicit = property_text(obj, keys["id"])
        identity = explicit or "name:" + obj.name
        if identity in seen:
            raise ValueError(f"duplicate part ID: {identity}")
        seen.add(identity)
        ids[obj] = identity
    signals = {obj: hints(obj) for obj in objects}
    for obj in objects:
        owner = property_text(obj, keys["owner"])
        driver = obj
        while driver is not None and not signals.get(driver):
            driver = driver.parent
        row = {"id": ids[obj], "id_source": "authored" if obj.get(keys["id"]) else "name",
               "name": obj.name, "type": obj.type, "parent_id": ids.get(obj.parent),
               "parent_name": obj.parent.name if obj.parent else None,
               "declared_owner": owner, "motion_candidate_id": ids.get(driver),
               "candidate_evidence": signals.get(driver, [])}
        for field in ("label", "role", "region", "note"):
            row[field] = property_text(obj, keys[field])
        if obj.type == "MESH":
            mesh = obj.data
            row["authored"] = {"vertices": len(mesh.vertices), "polygons": len(mesh.polygons),
                               "quads": sum(len(p.vertices) == 4 for p in mesh.polygons),
                               "uv_layers": len(mesh.uv_layers)}
        rows.append(row)
    return rows


def main():
    parser = audit.arguments(__doc__)
    parser.add_argument("--keys", type=Path, help="JSON mapping of fields to custom property keys")
    args = audit.parse(parser)
    keys = audit.config(args.keys) if args.keys else {}
    scene = audit.load(args.source)
    rows = inventory(scene, keys)
    audit.write_json(args.report, {
        "source": audit.evidence(args.source), "parts": rows,
        "scope": "Active scene objects. Name IDs change on rename. Candidate drivers are unverified.",
        "counts": {"parts": len(rows), "authored_ids": sum(r["id_source"] == "authored" for r in rows),
                   "declared_owners": sum(bool(r["declared_owner"]) for r in rows)}})


if __name__ == "__main__":
    main()
