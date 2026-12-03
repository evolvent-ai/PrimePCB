"""Approximate geometry-derived lumped RC model for candidate-board SPICE."""
import math


RHO_CU_OHM_M = 1.72e-8
CU_THICKNESS_M = 35e-6
VIA_RESISTANCE_OHM = 8e-4
CAPACITANCE_F_PER_MM = 0.08e-12
MODEL_STATUS = "ENGINEERING_APPROXIMATION"


def _reference_net(name):
    tail = name.rsplit("/", 1)[-1].strip().upper()
    return tail in {"0", "GND", "AGND", "DGND", "PGND", "VSS", "COM", "RETURN"}


def build_model(layout_measurements, pcb):
    """Estimate per-net series R and shunt C from normalized candidate copper."""
    plane_nets = set(pcb["layout_quality"]["routing"]["plane_nets"])
    model = {}
    for net, row in layout_measurements.get("tracks_by_net", {}).items():
        length_mm = float(row.get("track_length_mm", 0.0))
        length_over_width_mm = float(row.get("length_over_width_mm", 0.0))
        vias = int(row.get("vias", 0))
        if (net in plane_nets or _reference_net(net) or length_mm <= 0
                or not math.isfinite(length_mm) or not math.isfinite(length_over_width_mm)
                or length_over_width_mm < 0 or vias < 0):
            continue
        resistance = (RHO_CU_OHM_M / CU_THICKNESS_M) * length_over_width_mm
        resistance += VIA_RESISTANCE_OHM * vias
        capacitance = CAPACITANCE_F_PER_MM * length_mm
        model[net] = {
            "track_length_mm": round(length_mm, 6),
            "via_count": vias,
            "resistance_ohm": resistance,
            "capacitance_f": capacitance,
            "branching": "equal_resistance_star_at_net_bus",
        }
    return {
        "status": MODEL_STATUS,
        "assumptions": {
            "copper_resistivity_ohm_m": RHO_CU_OHM_M,
            "copper_thickness_m": CU_THICKNESS_M,
            "via_resistance_ohm": VIA_RESISTANCE_OHM,
            "capacitance_f_per_mm": CAPACITANCE_F_PER_MM,
            "scope": "lumped per-net copper R and capacitance to simulator reference",
            "excluded": ["mutual_coupling", "distributed_wave_effects", "dielectric_loss",
                         "copper_roughness", "thermal_effects", "manufacturing_qualification"],
        },
        "nets": model,
    }


def select_cases(spec):
    """Use one deterministic nominal case to bound candidate evaluation cost."""
    cases = spec["cases"]
    ids = [case["id"] for case in cases]
    nominal = next((name for name in ids if "nominal" in name.lower()), ids[0])
    return [nominal]


def apply_to_circuit(source, spec, components, pcb, model):
    """Insert private RC branches into the trusted netlist built from a PCB."""
    lines = source.splitlines()
    if not lines or not lines[0].lower().startswith(".subckt "):
        raise ValueError("Expected a generated DUT subcircuit")
    port_nets = {}
    for port, (ref, pin) in pcb["ports"].items():
        names = set(components[ref]["pads"][pin])
        if len(names) != 1:
            raise ValueError(f"{ref}.{pin}: port requires one PCB net")
        port_nets[port] = next(iter(names))

    terminal_counts = {}
    source_nodes = {net: port for port, net in port_nets.items()}
    device_map = pcb["devices"]
    for raw in lines[1:-1]:
        fields = raw.split()
        ref = fields[0].split("_", 1)[-1]
        if ref not in device_map:
            raise ValueError(f"Generated device is not mapped by the trusted PCB spec: {ref}")
        pins = device_map[ref]["pins"]
        if len(fields) < len(pins) + 2:
            raise ValueError(f"Generated device has too few terminals: {ref}")
        for offset, pin in enumerate(pins, start=1):
            net = next(iter(set(components[ref]["pads"][pin])))
            previous = source_nodes.setdefault(net, fields[offset])
            if previous != fields[offset]:
                raise ValueError(f"Source net {net} has inconsistent SPICE node names")

    for ref, mapping in pcb["devices"].items():
        for pin in mapping["pins"]:
            names = set(components[ref]["pads"][pin])
            if len(names) != 1:
                raise ValueError(f"{ref}.{pin}: simulation pin requires one PCB net")
            net = next(iter(names))
            terminal_counts[net] = terminal_counts.get(net, 0) + 1
    for net in port_nets.values():
        terminal_counts[net] = terminal_counts.get(net, 0) + 1

    net_rows = model["nets"]
    bus_nodes = {}
    branch_r = {}
    for index, net in enumerate(sorted(set(terminal_counts) | set(net_rows))):
        row = net_rows.get(net)
        if row is None:
            continue
        if net in port_nets.values():
            bus_nodes[net] = f"pcb_bus_{index}"
        elif net in source_nodes:
            # Keep trusted bench probe names stable while inserting pad branches.
            bus_nodes[net] = source_nodes[net]
        else:
            continue
        count = max(1, terminal_counts.get(net, 1))
        branch_r[net] = max(1e-6, row["resistance_ohm"] / count)

    additions = []
    for index, (port, net) in enumerate(sorted(port_nets.items())):
        if net in bus_nodes:
            additions.append(f"RPCB_PORT_{index} {port} {bus_nodes[net]} {branch_r[net]:.12g}")
    terminal_index = 0
    rewritten = [lines[0]]
    for raw in lines[1:-1]:
        fields = raw.split()
        ref = fields[0].split("_", 1)[-1]
        if ref not in device_map:
            raise ValueError(f"Generated device is not mapped by the trusted PCB spec: {ref}")
        pins = device_map[ref]["pins"]
        for offset, pin in enumerate(pins, start=1):
            net = next(iter(set(components[ref]["pads"][pin])))
            if net not in bus_nodes:
                continue
            local = f"pcb_pin_{terminal_index}"
            additions.append(f"RPCB_PAD_{terminal_index} {local} {bus_nodes[net]} {branch_r[net]:.12g}")
            fields[offset] = local
            terminal_index += 1
        rewritten.append(" ".join(fields))

    for index, (net, row) in enumerate(sorted(net_rows.items())):
        bus = bus_nodes.get(net)
        capacitance = row["capacitance_f"]
        if bus and capacitance > 0:
            additions.append(f"CPCB_NET_{index} {bus} 0 {capacitance:.12g}")
    rewritten.extend(additions)
    rewritten.append(lines[-1])
    return "\n".join(rewritten) + "\n"
