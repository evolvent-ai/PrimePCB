"""FreeCAD/OpenCascade exact solid intersections, never bounding-box scores.

STEP frame: mm, board absolute X, negative board Y, board top Z=0. Component
models/envelopes: footprint-local right-handed X/Y, mounting face Z=0 and body
above it. Back-side parts rotate 180 degrees about X, then rotate about Z and
translate to the bottom surface. All model alignment is trusted task data.
"""
import os

# CAD kernels size thread pools from CPU affinity, even under a CPU quota.
# Match the two-vCPU task budget before loading FreeCAD/OpenCascade.
if hasattr(os, "sched_getaffinity"):
    available_cpus = sorted(os.sched_getaffinity(0))
    if len(available_cpus) > 2:
        cpu_offset = os.getpid() % len(available_cpus)
        os.sched_setaffinity(0, {
            available_cpus[cpu_offset],
            available_cpus[(cpu_offset + 1) % len(available_cpus)],
        })

import json
import math
from pathlib import Path
import sys

# Debian/Ubuntu package locations; FREECAD_PYTHON can select another runtime.
for directory in ("/usr/lib/freecad-python3/lib", "/usr/lib/freecad/lib"):
    if Path(directory).is_dir():
        sys.path.append(directory)


def inspect(request):
    import FreeCAD as App
    import Part

    config = request["mechanical"]
    tolerance = config["volume_tolerance_mm3"]

    def solid(path):
        shape = Part.read(path)
        if shape.isNull() or not shape.isValid() or not shape.Solids or not math.isfinite(shape.Volume) or shape.Volume <= 0:
            raise ValueError(f"Invalid, empty or non-solid STEP model: {path}")
        # Reject mixed solids plus loose faces/edges, which can hide broken exports.
        if sum(len(s.Faces) for s in shape.Solids) != len(shape.Faces):
            raise ValueError(f"STEP contains non-solid faces: {path}")
        return shape

    def placed(shape, ref):
        fp = request["components"][ref]
        copy = shape.copy()
        if fp["layer"] == "B.Cu":
            copy.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180)
        elif fp["layer"] != "F.Cu":
            raise ValueError(f"Unsupported component mounting layer: {ref}")
        copy.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), fp["orientation"])
        copy.translate(App.Vector(fp["position"][0] / 1e6, -fp["position"][1] / 1e6,
                                  -request["thickness_mm"] if fp["layer"] == "B.Cu" else 0))
        if not copy.isValid():
            raise ValueError(f"Invalid transformed solid: {ref}")
        return copy

    enclosure = solid(config["enclosure"])
    assembly_space = solid(config["assembly_space"])
    board = solid(request["board_step"])
    # KiCad 9's board-only STEP is the substrate (excludes outer Cu/mask).
    # For enclosure checks use the finished nominal thickness, preserving the
    # actual outline and drill/cutout geometry. Only the Z axis is expanded.
    exported_thickness = board.BoundBox.ZLength
    if exported_thickness <= 0 or exported_thickness > request["thickness_mm"] + 1e-5:
        raise ValueError("Exported substrate exceeds the nominal board thickness")
    scale = App.Matrix()
    scale.A33 = request["thickness_mm"] / exported_thickness
    board = board.transformGeometry(scale)
    board.translate(App.Vector(0, 0, -board.BoundBox.ZMax))
    if not board.isValid() or abs(board.BoundBox.ZLength - request["thickness_mm"]) > 1e-5:
        raise ValueError("Invalid nominal PCB thickness envelope")
    board.exportStep(str(Path(request["output"]).with_name("board-envelope.step")))
    parts = {ref: placed(solid(model["file"]), ref) for ref, model in config["components"].items()}
    terminals = {}
    for t in config["terminals"]:
        box = Part.makeBox(*t["size_mm"], App.Vector(*t["min_mm"]))
        terminals[t["id"]] = (t["reference"], placed(box, t["reference"]))
    checks = []

    def containment(name, shape):
        outside = shape.cut(assembly_space)
        if not outside.isNull() and not outside.isValid():
            raise ValueError(f"Invalid containment Boolean: {name}")
        volume = sum(s.Volume for s in outside.Solids)
        if not math.isfinite(volume) or volume < 0:
            raise ValueError(f"Invalid outside volume: {name}")
        checks.append({"pair": name + ":assembly_space", "outside_mm3": volume,
                       "status": "PASS" if volume <= tolerance else "FAIL"})

    def check(name, left, right, clearance=0):
        common = left.common(right)
        if not common.isNull() and not common.isValid():
            # OpenCascade can return an invalid lower-dimensional intersection
            # for coincident faces of otherwise valid solids. Evaluate the
            # identical regularized intersection A \ (A \ B) through cuts.
            # No fuzzy tolerance, displacement, model or acceptance bound is
            # changed; the original validity and measurement checks below apply.
            common = left.cut(left.cut(right))
            receipt = Path(request['output']).with_name('boolean-retries.jsonl')
            with receipt.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(dict(pair=name, method='exact_cut_complement',
                    valid=common.isValid(), null=common.isNull())) + '\n')
        if not common.isNull() and not common.isValid():
            raise ValueError(f"Boolean operation produced invalid geometry: {name}")
        volume = sum(s.Volume for s in common.Solids)
        distance = left.distToShape(right)[0]
        if not all(math.isfinite(v) and v >= 0 for v in (volume, distance)):
            raise ValueError(f"Invalid geometric measurement: {name}")
        checks.append({"pair": name, "intersection_mm3": volume, "distance_mm": distance,
                       "required_clearance_mm": clearance,
                       "status": "PASS" if volume <= tolerance and distance + 1e-7 >= clearance else "FAIL"})

    clearance = config["clearance_mm"]
    check("pcb:enclosure", board, enclosure, clearance)
    containment("pcb", board)
    for ref, part in parts.items():
        containment(ref, part)
        check(f"{ref}:enclosure", part, enclosure, clearance)
        # Models must include real lead shapes and the board must have actual holes.
        check(f"{ref}:pcb", part, board)
    refs = sorted(parts)
    for i, ref in enumerate(refs):
        for other in refs[i + 1:]:
            check(f"{ref}:{other}", parts[ref], parts[other])
    for ident, (ref, envelope) in terminals.items():
        containment("terminal/" + ident, envelope)
        check(f"terminal/{ident}:enclosure", envelope, enclosure, clearance)
        check(f"terminal/{ident}:pcb", envelope, board)
        for other, part in parts.items():
            if other != ref:  # A connector's own mating envelope may overlap its body.
                check(f"terminal/{ident}:{other}", envelope, part, clearance)
    return {"status": "OK", "pcb_model": {"status": "PASS", "board_volume_mm3": board.Volume,
             "exported_substrate_thickness_mm": exported_thickness,
             "nominal_thickness_mm": request["thickness_mm"],
             "component_models": len(parts), "freecad_version": ".".join(App.Version()[:3])},
            "mechanical_fit": {"status": "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL",
                               "checks": checks}}


if __name__ == "__main__":
    request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    try:
        result = inspect(request)
    except Exception as exc:
        result = {"status": "ERROR", "error": str(exc)}
    Path(request["output"]).write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
