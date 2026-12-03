"""Pure geometry budget for complete multi-terminal copper networks."""
import math


def pad_tree_length(points):
    points = sorted(set(points))
    if len(points) < 2:
        return None
    parent = list(range(len(points)))

    def root(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    candidates = sorted((math.dist(points[left], points[right]), left, right)
        for left in range(len(points)) for right in range(left + 1, len(points)))
    total = 0.0
    chosen = 0
    for distance, left, right in candidates:
        a, b = root(left), root(right)
        if a == b:
            continue
        parent[a] = b
        total += distance
        chosen += 1
        if chosen == len(points) - 1:
            break
    return total


def evaluate_route_efficiency(pad_positions, by_net, plane_nets, protected_nets, budget):
    plane = set(plane_nets)
    critical = set(protected_nets) - plane
    general_violations = []
    critical_violations = []
    measurements = []
    for net, positions in sorted(pad_positions.items()):
        if net in plane:
            continue
        lower = pad_tree_length(positions)
        if lower is None:
            continue
        row = by_net.get(net, {})
        track_length = float(row.get("track_length_mm", 0.0))
        vias = int(row.get("vias", 0))
        effective = track_length + budget["via_equivalent_mm"] * vias
        is_critical = net in critical
        ratio = budget["critical_ratio"] if is_critical else budget["general_ratio"]
        allowance = (budget["critical_allowance_mm"] if is_critical
                     else budget["general_allowance_mm"])
        limit = ratio * lower + allowance
        result = {
            "net": net,
            "critical": is_critical,
            "pad_tree_mm": round(lower, 4),
            "track_length_mm": round(track_length, 4),
            "via_count": vias,
            "via_equivalent_mm": budget["via_equivalent_mm"],
            "effective_route_mm": round(effective, 4),
            "budget_mm": round(limit, 4),
            "min_width_mm": row.get("min_width_mm"),
            "layers": row.get("layers", []),
            "segments": row.get("segments", 0),
            "length_over_width_mm": round(float(row.get("length_over_width_mm", 0.0)), 4),
            "status": "FAIL" if effective > limit + 2e-6 else "PASS",
        }
        measurements.append(result)
        if result["status"] == "FAIL":
            (critical_violations if is_critical else general_violations).append(result)
    return {
        "general": {
            "status": "FAIL" if general_violations else "PASS",
            "method": "track_union_plus_via_equivalent_vs_euclidean_pad_MST",
            "checked_nets": sum(not row["critical"] for row in measurements),
            "violations": general_violations,
        },
        "critical": {
            "status": "FAIL" if critical_violations else "PASS",
            "method": "task_declared_protected_nets_vs_euclidean_pad_MST",
            "checked_nets": sum(row["critical"] for row in measurements),
            "violations": critical_violations,
        },
        "measurements": measurements,
    }
