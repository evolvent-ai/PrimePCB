"""Explicit geometric spacing/exposure budgets, independent of track subdivision.

These measurements do not predict coupling, noise or reference-current flow.
"""
import math
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from copper_graph import GeometryUnavailable


VERSION = "sensitive-copper-v2"


def positive_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError("Invalid sensitive-geometry parameter: " + name)
    return float(value)


def route_centerline(obj, chord_tolerance):
    """Keep straight and curved traces in the same physical-length measurement."""
    width = positive_number(obj.get("width_mm"), "trace width")
    try:
        start, end = tuple(obj["start_mm"]), tuple(obj["end_mm"])
        coordinates = [*start, *end]
        if len(start) != 2 or len(end) != 2 or not all(math.isfinite(x) for x in coordinates):
            raise ValueError("Invalid route coordinates")
        if obj["kind"] == "track":
            # A zero-length KiCad track still has physical disk copper. Its
            # centreline has zero measure; spacing still uses the full polygon.
            return (Point(start) if start == end else LineString([start, end])), width
        if obj["kind"] != "arc":
            raise ValueError("Unsupported physical route kind")
        mid = tuple(obj["mid_mm"])
        if len(mid) != 2 or not all(math.isfinite(x) for x in mid):
            raise ValueError("Invalid arc midpoint")
        # Translate first to avoid cancellation on short arcs at large board
        # coordinates. This changes neither the circle nor chord tolerance.
        origin=start
        ax, ay = 0.,0.
        bx, by = mid[0]-start[0],mid[1]-start[1]
        cx, cy = end[0]-start[0],end[1]-start[1]
        if start == mid == end:
            return Point(start),width
        determinant = 2 * (bx * cy - by * cx)
        if determinant == 0:
            # KiCad can serialize a collinear zero-sweep arc. Its exported
            # native length must prove the same straight centreline.
            if math.isclose(obj.get('length_mm',math.inf),math.dist(start,end),rel_tol=1e-9,abs_tol=1e-9):
                return LineString([start,end]),width
            raise ValueError("Degenerate arc with nonzero curvature")
        aa, bb, cc = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
        ox = (aa * (by - cy) + bb * (cy - ay) + cc * (ay - by)) / determinant
        oy = (aa * (cx - bx) + bb * (ax - cx) + cc * (bx - ax)) / determinant
        radius = math.hypot(ax - ox, ay - oy)
        positive_number(radius, "arc radius")
        ox,oy=ox+origin[0],oy+origin[1]
        ax,ay=start;bx,by=mid;cx,cy=end
        angle0 = math.atan2(ay - oy, ax - ox)
        angle_mid = math.atan2(by - oy, bx - ox)
        angle_end = math.atan2(cy - oy, cx - ox)
        ccw = (angle_end - angle0) % math.tau
        sweep = ccw if (angle_mid - angle0) % math.tau <= ccw else ccw - math.tau
        step = 2 * math.acos(max(-1.0, min(1.0, 1 - chord_tolerance / radius)))
        count = max(8, math.ceil(abs(sweep) / max(step, 1e-12)))
        if count > 4096:
            raise ValueError("Arc exceeds sensitive-geometry tessellation budget")
        points = [(ox + radius * math.cos(angle0 + sweep * i / count), oy + radius * math.sin(angle0 + sweep * i / count)) for i in range(count + 1)]
        points[0], points[-1] = start, end
        return LineString(points), width
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise GeometryUnavailable("Sensitive route geometry: " + str(exc)) from exc


def exposure_metrics(graph, victim, aggressor, policy):
    if policy.get("version") != VERSION:
        raise ValueError("Unsupported sensitive-geometry policy version")
    minimum_gap = positive_number(policy.get("minimum_same_layer_gap_mm"), "minimum gap")
    adjacency_gap = positive_number(policy.get("adjacency_gap_mm"), "adjacency gap")
    tolerance = positive_number(policy.get("arc_chord_tolerance_mm"), "arc chord tolerance")
    if tolerance > .01:
        raise ValueError("Sensitive arc chord tolerance cannot exceed 0.01 mm")
    if victim == aggressor or not graph.by_net.get(victim) or not graph.by_net.get(aggressor):
        raise ValueError("Unknown or identical sensitive/aggressor net")
    exceptions = {}
    for entry in policy.get("native_package_pad_pairs", []):
        a, b = (tuple(port) for port in entry["pads"])
        if a[0] != b[0] or a == b:
            raise ValueError("Package exception must name distinct pads on one footprint")
        exceptions[frozenset((a, b))] = positive_number(entry["minimum_gap_mm"], "package pad gap")
    applied_exceptions = []
    layers = graph.data["layers"]
    same_gaps, overlap_shapes, overlap_witnesses = [], [], []
    nearby_by_layer = {layer: [] for layer in layers}
    adjacent_zones_by_layer = {layer: [] for layer in layers}
    nearby_witnesses = []
    for layer in layers:
        left = graph.layer_geometry(victim, layer)
        right = graph.layer_geometry(aggressor, layer)
        if not left.is_empty and not right.is_empty:
            gap = left.distance(right)
            shortfall = max(0.0, minimum_gap - gap)
            if exceptions:
                shortfall = 0.0
                for i in graph.by_net[victim]:
                    a = graph.objects[i]
                    if a["layer"] != layer:
                        continue
                    for j in graph.by_net[aggressor]:
                        b = graph.objects[j]
                        if b["layer"] != layer:
                            continue
                        required = minimum_gap
                        if a["kind"] == b["kind"] == "pad":
                            pair = frozenset(((a.get("reference"), a.get("pad")), (b.get("reference"), b.get("pad"))))
                            if pair in exceptions:
                                required = exceptions[pair]
                                applied_exceptions.append({"layer": layer, "pads": [list(port) for port in sorted(pair)], "minimum_gap_mm": required, "actual_gap_mm": graph.shapes[i].distance(graph.shapes[j])})
                        shortfall = max(shortfall, required - graph.shapes[i].distance(graph.shapes[j]))
            same_gaps.append({"layer": layer, "gap_mm": gap, "clearance_shortfall_mm": shortfall})
        for other in layers:
            if layer == other:
                continue
            overlap = left.intersection(graph.layer_geometry(aggressor, other))
            if overlap.area > 0:
                overlap_shapes.append(overlap)
                overlap_witnesses.append({"victim_layer": layer, "aggressor_layer": other, "projected_area_mm2": overlap.area, "geometry_wkt": overlap.wkt})
        if right.is_empty:
            continue
        for index in graph.by_net[victim]:
            obj = graph.objects[index]
            if obj["layer"] != layer:
                continue
            if obj["kind"] == "zone":
                adjacent_zones_by_layer[layer].append(graph.shapes[index].intersection(right.buffer(adjacency_gap, quad_segs=32)))
                continue
            if obj["kind"] not in {"track", "arc"}:
                continue
            line, width = route_centerline(obj, tolerance)
            # Copper-edge spacing: include the victim trace's own half width.
            near = line.intersection(right.buffer(adjacency_gap + width / 2, quad_segs=32))
            if near.length > 0:
                nearby_by_layer[layer].append(near)
                nearby_witnesses.append({"victim_object_id": obj["id"], "layer": layer, "length_mm": near.length, "geometry_wkt": near.wkt})
    nearest = min((r["gap_mm"] for r in same_gaps), default=None)
    # Union physical route portions so repeated/subdivided objects cannot
    # either dilute the metric or count the same exposed line repeatedly.
    adjacent_lengths = {layer: unary_union(parts).length for layer, parts in nearby_by_layer.items()}
    adjacent_zone_areas = {layer: unary_union(parts).area for layer, parts in adjacent_zones_by_layer.items()}
    return {
        "algorithm": VERSION, "minimum_same_layer_gap_mm": nearest,
        "same_layer_clearance_shortfall_mm": max((r["clearance_shortfall_mm"] for r in same_gaps), default=0.0),
        "native_package_pad_pairs": applied_exceptions,
        "cross_layer_overlap_area_mm2": unary_union(overlap_shapes).area,
        "adjacent_route_length_mm": sum(adjacent_lengths.values()),
        "adjacent_zone_area_mm2": sum(adjacent_zone_areas.values()),
        "adjacent_zone_area_by_layer_mm2": adjacent_zone_areas,
        "same_layer_gap_witnesses": same_gaps,
        "cross_layer_overlap_witnesses": overlap_witnesses,
        "adjacent_route_witnesses": nearby_witnesses,
        "adjacent_route_length_by_layer_mm": adjacent_lengths,
        "exposure_geometry_policy": dict(policy),
        "acceptance_scope": "Author structural budget: full pad/track/arc/via/zone copper spacing, union of projected cross-layer overlap, union of adjacent victim route centerlines, and adjacent victim-zone copper area per layer. No field coupling, noise, stability, shield effectiveness or medical qualification claim.",
    }
