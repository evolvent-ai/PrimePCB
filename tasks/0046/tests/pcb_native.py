"""Native KiCad worker. Run with the system Python that provides pcbnew.

Loads only a board copied into a fresh evaluator directory. Candidate project
settings, exclusions, custom rules and cached zone fills are never authoritative.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

import pcbnew as k
from pcb_sexpr import sexpr


# Embedded footprint geometry is checked against the trusted template.
LIBRARY_DRC = {"lib_footprint_issues", "lib_footprint_mismatch"}
# Routing policy judges dangling copper with a real removal/DRC witness.
LAYOUT_JUDGED_DRC = {"track_dangling", "via_dangling"}


def canonical(node):
    """Ignore identity/annotation metadata; retain physical geometry and overrides."""
    if not isinstance(node, list):
        return node
    if node and node[0] in {"uuid", "tstamp", "path", "tedit", "fp_text", "property",
                            "descr", "tags", "sheetname", "sheetfile"}:
        return None
    atoms, children = [], []
    for item in node:
        value = canonical(item)
        if value is not None:
            (children if isinstance(value, list) else atoms).append(value)
    return atoms + sorted(children, key=lambda x: json.dumps(x, sort_keys=True))


def footprint_geometry(fp, work):
    # A clone on a temporary board ensures rotations and back-side mirroring are
    # removed by KiCad itself, including custom pad geometry and copper graphics.
    board = k.BOARD()
    # KiCad 10's SWIG binding requires the parent-group argument while older
    # supported builds expose a no-argument overload.  Keep the same detached
    # copy semantics across both bindings.
    try:
        duplicate = fp.Duplicate(False)
    except TypeError:
        duplicate = fp.Duplicate()
    clone = k.Cast_to_FOOTPRINT(duplicate)
    board.Add(clone)
    if clone.IsFlipped():
        clone.Flip(clone.GetPosition(), False)
    clone.SetOrientationDegrees(0)
    clone.SetPosition(k.VECTOR2I(0, 0))
    for pad in clone.Pads():
        pad.SetNetCode(0)
    path = work / "geometry.kicad_pcb"
    k.SaveBoard(str(path), board)
    tree = sexpr(path.read_text())
    footprint = next(x for x in tree if isinstance(x, list) and x[0] == "footprint")
    return canonical(footprint)


def xy(position):
    return [position.x, position.y]


def inventory(board, work):
    result = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref in result:
            raise ValueError(f"Duplicate footprint reference: {ref}")
        pads = {}
        for p in fp.Pads():
            pads.setdefault(p.GetNumber(), []).append(p.GetNetname())
        result[ref] = {
            "value": fp.GetValue(), "footprint": fp.GetFPIDAsString(),
            "pads": {p: sorted(names) for p, names in pads.items()},
            "position": xy(fp.GetPosition()), "orientation": fp.GetOrientationDegrees(),
            "layer": fp.GetLayerName(), "geometry": footprint_geometry(fp, work),
        }
    return result


def _number(atom):
    """Numeric S-expression atoms compare by value, rounded to KiCad's 1 nm unit."""
    if isinstance(atom, str) and re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", atom):
        return round(float(atom), 6)
    return atom


def _numbers(node):
    if isinstance(node, list):
        return [_numbers(x) for x in node]
    return _number(node)


def numeric_canonical(node):
    """canonical() after numeric atoms are normalised, so number formatting does
    not change the result (also the sort order of children)."""
    return canonical(_numbers(node))


def _ring(chain):
    """Canonical closed ring of a SHAPE_LINE_CHAIN in nm: repeated and collinear
    points removed (so a rectangle, four segments or a collinearly subdivided
    edge give the same ring), independent of start point and winding."""
    pts = [(int(chain.CPoint(i).x), int(chain.CPoint(i).y)) for i in range(chain.PointCount())]
    changed = True
    while changed and len(pts) >= 3:
        changed = False
        out = []
        for i, b in enumerate(pts):
            a, c = pts[i - 1], pts[(i + 1) % len(pts)]
            if b == a:
                changed = True
                continue
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            span = max(abs(c[0] - a[0]), abs(c[1] - a[1]), 1)
            dot = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
            # b lies on the straight line a-c (within KiCad's 1 nm grid) and between them.
            if abs(cross) <= span and dot >= 0 and c != a:
                changed = True
                continue
            out.append(b)
        pts = out
    variants = []
    for seq in (pts, pts[::-1]):
        variants += [tuple(seq[i:] + seq[:i]) for i in range(len(seq))]
    return min(variants) if variants else ()


def board_polygon_outlines(board, polygons):
    """Bridge KiCad bindings that added the explicit infer-outline flag."""
    try:
        return board.GetBoardPolygonOutlines(polygons, False)
    except TypeError:
        return board.GetBoardPolygonOutlines(polygons)


def outline(board):
    """KiCad-native geometric signature of the closed board outline.

    The board-level Edge.Cuts graphics are assembled by KiCad itself into closed
    outlines with holes; the signature is the set of normalised closed rings in
    KiCad internal units. Equivalent representations of the same frozen boundary
    (gr_rect, closed gr_line chains, collinear subdivision, number formatting,
    start point or direction) compare equal. A real size/position change, an
    open or non-closable outline, an additional outline or cut-out, and any
    non-shape item (e.g. text) on Edge.Cuts compare different. Returns None when
    KiCad cannot build a closed outline."""
    shapes, extras = [], []
    for item in board.GetDrawings():
        if item.GetLayer() != k.Edge_Cuts:
            continue
        shape = item.Cast()
        if isinstance(shape, k.PCB_SHAPE):
            shapes.append(shape)
        else:  # e.g. text on Edge.Cuts: any addition/removal/move is a change.
            pos = shape.GetPosition()
            extras.append((shape.GetClass(), int(pos.x), int(pos.y)))
    if not shapes:
        return None
    polys = k.SHAPE_POLY_SET()
    if not board_polygon_outlines(board, polys):
        return None  # open, self-intersecting or otherwise invalid outline
    rings = []
    for o in range(polys.OutlineCount()):
        holes = sorted(_ring(polys.Hole(o, h)) for h in range(polys.HoleCount(o)))
        rings.append((_ring(polys.Outline(o)), tuple(holes)))
    # Every Edge.Cuts stroke must lie on the assembled boundary: a stray or
    # dangling edge that KiCad silently ignores is still an extra boundary.
    edges = set()
    for ring, holes in rings:
        for r in (ring, *holes):
            edges.update(frozenset((r[i - 1], r[i])) for i in range(len(r)))
    for shape in shapes:
        if shape.GetShape() == k.SHAPE_T_SEGMENT:
            a, b = shape.GetStart(), shape.GetEnd()
            if not any(_on_edge((int(a.x), int(a.y)), e) and _on_edge((int(b.x), int(b.y)), e)
                       for e in edges):
                return None
    return (sorted(rings), sorted(extras))


def _on_edge(p, edge):
    a, b = tuple(edge) if len(edge) == 2 else (next(iter(edge)),) * 2
    cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    span = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return (abs(cross) <= span and min(a[0], b[0]) - 1 <= p[0] <= max(a[0], b[0]) + 1
            and min(a[1], b[1]) - 1 <= p[1] <= max(a[1], b[1]) + 1)


def edge_records(board):
    """Exact board-level boundary records, independent of object identities."""
    tree = sexpr(Path(board.GetFileName()).read_text())
    records = []
    for node in tree:
        if not isinstance(node, list):
            continue
        if not any(isinstance(x, list) and x[:2] == ["layer", "Edge.Cuts"] for x in node):
            continue
        record = [x for x in node if not (isinstance(x, list) and x and x[0] in {"uuid", "tstamp"})]
        records.append(json.dumps(_numbers(record), sort_keys=True))
    return sorted(records)


def keepouts(board):
    tree = sexpr(Path(board.GetFileName()).read_text())
    return sorted([numeric_canonical(x) for x in tree if isinstance(x, list) and x[0] == "zone"
                   and any(isinstance(v, list) and v[0] == "keepout" for v in x)],
                  key=lambda x: json.dumps(x))


def stackup(board):
    tree = sexpr(Path(board.GetFileName()).read_text())
    setup = next((n for n in tree if isinstance(n, list) and n[0] == "setup"), [])
    return next((numeric_canonical(n) for n in setup if isinstance(n, list) and n[0] == "stackup"), None)


def project_config(rules):
    # Fresh project: never copy the submission's .kicad_pro or exclusions.
    return {"meta": {"version": 1}, "board": {"design_settings": {
        "meta": {"version": 2},
        "drc_exclusions": [], "rule_severities": {
            "unconnected_items": "error", "shorting_items": "error",
            "clearance": "error", "track_width": "error", "via_diameter": "error",
            "drill_out_of_range": "error", "annular_width": "error",
            "copper_edge_clearance": "error", "hole_clearance": "error",
            "tracks_crossing": "error", "board_edge": "error",
            "courtyards_overlap": "error", "solder_mask_bridge": "error",
        }, "rules": {
            "min_clearance": rules["clearance_mm"],
            "min_track_width": rules["track_width_mm"],
            "min_via_diameter": rules["via_diameter_mm"],
            "min_through_hole_diameter": rules["drill_mm"],
            "min_via_annular_width": rules["annular_width_mm"],
            "min_copper_edge_clearance": rules["edge_clearance_mm"],
            "min_hole_clearance": rules["hole_clearance_mm"],
            "min_hole_to_hole": rules["hole_clearance_mm"],
        }}}, "net_settings": {"meta": {"version": 2}, "classes": [{
            "name": "Default", "clearance": rules["clearance_mm"],
            "track_width": rules["track_width_mm"],
            "via_diameter": rules["via_diameter_mm"], "via_drill": rules["drill_mm"],
        }]}}


def custom_rules(rules):
    keys = {"clearance": "clearance_mm", "track_width": "track_width_mm",
            "via_diameter": "via_diameter_mm", "hole_size": "drill_mm",
            "annular_width": "annular_width_mm", "edge_clearance": "edge_clearance_mm",
            "hole_clearance": "hole_clearance_mm"}
    return '(version 1)\n(rule "Published evaluator minima"\n' + "\n".join(
        f'  (constraint {name} (min {rules[key]}mm))' for name, key in keys.items()) + ')\n'


def parse_drc(text):
    # Fail closed if KiCad's report contract changes or the report is truncated.
    counts = [int(n) for n in re.findall(r"^\*\* Found (\d+) .+ \*\*$", text, re.M)]
    entries = []
    for match in re.finditer(r"^\[([^\]]+)\]: (.*?)(?=^\[|^\*\*|\Z)", text, re.M | re.S):
        severity = re.search(r"Severity: (\w+)", match[2])
        if severity is None:  # KiCad 9 uses a rule line ending in '; warning'.
            severity = re.search(r"; (error|warning)\s*$", match[2], re.M)
        if not severity or severity[1] not in {"error", "warning"}:
            raise RuntimeError("Unrecognized or excluded DRC severity")
        entries.append({"type": match[1], "severity": severity[1], "detail": match[2].strip(),
                        "blocking": match[1] not in LIBRARY_DRC | LAYOUT_JUDGED_DRC})
    if len(counts) != 3 or sum(counts) != len(entries) or "** End of Report **" not in text:
        raise RuntimeError("Incomplete/unrecognized native DRC report")
    return entries


def inspect(candidate, template, pcb, work):
    config = project_config(pcb["rules"])
    from pcb_contract import MANUFACTURING_DEFAULTS
    config["meta"]["version"] = 3
    config["net_settings"]["meta"]["version"] = 4
    manufacturing = pcb.get("manufacturing", MANUFACTURING_DEFAULTS)
    config["board"]["design_settings"]["rules"].update({
        "min_silk_clearance": manufacturing["silk_clearance_mm"],
        "min_text_height": manufacturing["text_height_mm"],
        "min_text_thickness": manufacturing["text_thickness_mm"],
    })
    config["board"]["design_settings"]["rule_severities"].update({
        name: "error" for name in ("missing_courtyard", "silk_over_copper", "silk_overlap",
                                   "silk_edge_clearance", "text_height", "text_thickness")})
    candidate.with_suffix(".kicad_pro").write_text(json.dumps(config))
    candidate.with_suffix(".kicad_dru").write_text(custom_rules(pcb["rules"]))
    trusted = k.LoadBoard(str(template))
    if not trusted or not list(trusted.GetFootprints()):
        raise RuntimeError("Invalid trusted template")
    reference = inventory(trusted, work)
    try:
        tree = sexpr(candidate.read_text())
        if tree[0] != "kicad_pcb":
            raise ValueError("Expected a native KiCad board")
        board = k.LoadBoard(str(candidate))
        if not board:
            raise ValueError("KiCad cannot load board")
        actual = inventory(board, work)
    except Exception as exc:
        return {"status": "INVALID", "error": str(exc)}
    issues = []
    if set(actual) != set(reference):
        issues.append({"check": "components", "missing": sorted(set(reference) - set(actual)),
                       "extra": sorted(set(actual) - set(reference))})
    for ref in sorted(set(actual) & set(reference)):
        for field in ("value", "footprint", "pads", "geometry"):
            if actual[ref][field] != reference[ref][field]:
                issues.append({"check": field, "reference": ref})
        if ref in pcb.get("fixed_components", []):
            for field in ("position", "orientation", "layer"):
                if actual[ref][field] != reference[ref][field]:
                    issues.append({"check": "fixed_" + field, "reference": ref})
    trusted_outline, candidate_outline = outline(trusted), outline(board)
    # Native arc tessellation can vary with object traversal order. Identical
    # physical boundary records are conclusive only when both outlines close.
    if (trusted_outline is None or candidate_outline is None
            or (candidate_outline != trusted_outline and edge_records(board) != edge_records(trusted))):
        issues.append({"check": "board_outline"})
    allowed_layers = pcb.get('placement_constraints', {}).get('allowed_component_layers', {})
    for ref, layers in allowed_layers.items():
        if ref in actual and actual[ref]['layer'] not in layers:
            issues.append({'check': 'component_side', 'reference': ref, 'allowed_layers': layers})
    if keepouts(board) != keepouts(trusted):
        issues.append({"check": "keepouts"})
    if (board.GetCopperLayerCount() != trusted.GetCopperLayerCount()
            or board.GetEnabledLayers().FmtHex() != trusted.GetEnabledLayers().FmtHex()):
        issues.append({"check": "layers"})
    if board.GetDesignSettings().GetBoardThickness() != trusted.GetDesignSettings().GetBoardThickness():
        issues.append({"check": "board_thickness"})
    if stackup(board) != stackup(trusted):
        issues.append({"check": "stackup"})
    # Graphic copper is not an alternate submission channel for tracks/zones.
    if any(k.IsCopperLayer(d.GetLayer()) for d in board.GetDrawings()):
        issues.append({"check": "unsupported_board_copper_graphics"})
    expected_names = {n for fp in reference.values() for names in fp["pads"].values() for n in names if n}
    if any(t.GetNetname() not in expected_names for t in board.GetTracks()):
        issues.append({"check": "undeclared_track_network"})
    if any(not z.GetIsRuleArea() and z.GetNetname() not in expected_names for z in board.Zones()):
        issues.append({"check": "undeclared_zone_network"})
    if issues:
        return {"status": "OK", "integrity_issues": issues,
                "components": actual, "drc": None, "kicad_version": k.GetBuildVersion()}
    # Refill every submitted zone; cached fills are not evidence of connectivity.
    for zone in board.Zones():
        zone.UnFill()
    board.BuildConnectivity()
    if board.Zones() and not k.ZONE_FILLER(board).Fill(board.Zones()):
        raise RuntimeError("KiCad zone refill failed")
    k.SaveBoard(str(candidate), board)
    # Reload so connectivity and project settings are both reconstructed.
    board = k.LoadBoard(str(candidate))
    board.BuildConnectivity()
    from copper_export import export_filled_copper_geometry
    export_filled_copper_geometry(board, candidate, work / 'copper.json')
    report_path = work / "drc.txt"
    # pcbnew.SaveBoard may rewrite an adjacent project from its in-memory
    # defaults. Reinstall the authoritative configuration after board saves.
    candidate.with_suffix(".kicad_pro").write_text(json.dumps(config))
    candidate.with_suffix(".kicad_dru").write_text(custom_rules(pcb["rules"]))
    # KiCad 9 LoadBoard/WriteDRCReport does not reliably load project severity
    # overrides. The CLI loads our isolated project, including missing-courtyard.
    from spice import command
    result = command(["kicad-cli", "pcb", "drc", "--format", "report", "--all-track-errors",
                      "--severity-all", "--exit-code-violations", "--output", str(report_path),
                      str(candidate)], work, 120)
    if result.returncode not in (0, 5) or not report_path.is_file():
        raise RuntimeError("Native KiCad CLI DRC did not finish")
    entries = parse_drc(report_path.read_text())
    boundary = k.SHAPE_POLY_SET()
    if not board_polygon_outlines(board, boundary):
        entries.append({"type": "invalid_outline", "severity": "error", "blocking": True,
                        "detail": "Cannot construct a closed board boundary"})
    else:
        # DRC edge clearance alone may not reject copper entirely outside the
        # outline. This adds containment, not a placement optimization objective.
        outside = [f"{fp.GetReference()}.{p.GetNumber()}" for fp in board.GetFootprints()
                   for p in fp.Pads() if not boundary.Contains(p.GetPosition())]
        if outside:
            entries.append({"type": "pads_outside_board", "severity": "error", "blocking": True,
                            "detail": "Pad centres outside board: " + ", ".join(outside)})
    return {"status": "OK", "integrity_issues": [], "components": actual,
            "drc": entries, "thickness_mm": k.ToMM(board.GetDesignSettings().GetBoardThickness()), "kicad_version": k.GetBuildVersion()}


def main():
    request = json.loads(Path(sys.argv[1]).read_text())
    work = Path(request["work"])
    try:
        result = inspect(Path(request["candidate"]), Path(request["template"]), request["pcb"], work)
    except Exception as exc:
        result = {"status": "ERROR", "error": str(exc)}
    # Geometry is compared internally; keep the persistent diagnostic compact.
    for fp in result.get("components", {}).values():
        fp.pop("geometry", None)
    (work / "native.json").write_text(json.dumps(result, indent=2))
    return 2 if result["status"] == "ERROR" else 0


if __name__ == "__main__":
    raise SystemExit(main())
