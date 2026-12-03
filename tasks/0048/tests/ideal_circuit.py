"""Frozen ideal circuit baseline. Not a layout score."""
import re
from spice import EvaluationError, InvalidSubmission, passive_value, validate_netlist

def circuit_from_board(components, spec):
    """Use actual board values and pad nets, with private trusted device mappings.

    DRC independently proves that the net labels correspond to completed physical
    copper connections. A missing track can never pass just because SPICE passes.
    """
    pcb = spec["pcb"]
    if set(components) != set(pcb["devices"]) | set(pcb["non_simulated"]):
        raise EvaluationError("Every trusted component must have an explicit simulation role")
    if not set(pcb.get("fixed_components", [])) <= set(components):
        raise EvaluationError("Unknown fixed component")

    def net(ref, pin):
        try:
            names = set(components[ref]["pads"][pin])
        except KeyError as exc:
            raise EvaluationError(f"Trusted mapping references missing pad {ref}.{pin}") from exc
        if len(names) != 1 or not next(iter(names)):
            raise EvaluationError(f"Mapped pad {ref}.{pin} needs one nonempty net")
        return next(iter(names))

    net_nodes = {}
    for port, (ref, pin) in pcb["ports"].items():
        name = net(ref, pin)
        if name in net_nodes:
            raise EvaluationError("DUT ports map to the same PCB net")
        net_nodes[name] = port
    all_names = sorted({n for fp in components.values() for ns in fp["pads"].values() for n in ns if n})
    for index, name in enumerate(all_names):
        alias=pcb.get('probe_aliases',{}).get(name)
        if not alias:
            raise EvaluationError(f'Missing stable probe binding for {name}')
        net_nodes.setdefault(name, alias)
    lines = [".subckt " + spec["dut"]["name"] + " " + " ".join(spec["dut"]["pins"])]
    for ref, mapping in sorted(pcb["devices"].items()):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", ref):
            raise EvaluationError("Unsupported component reference")
        kind, pins = mapping["kind"], mapping["pins"]
        if len(set(pins)) != len(pins) or set(pins) != {p for p, nets in components[ref]["pads"].items() if any(nets)}:
            raise EvaluationError(f"{ref}: map every connected pad exactly once")
        nodes = [net_nodes[net(ref, pin)] for pin in pins]
        if kind in ("R", "C", "L"):
            if len(pins) != 2:
                raise EvaluationError("Passive devices need two pads")
            tail = passive_value(components[ref]["value"], kind)
        else:
            model = spec.get("models", {}).get(mapping.get("model"))
            if kind not in ("D", "Q", "M", "X") or not model:
                raise EvaluationError(f"{ref}: missing trusted SPICE model")
            tail = mapping["model"]
            for key, value in mapping.get("parameters", {}).items():
                tail += f" {key}={value}"
        lines.append(f"{kind}_{ref} " + " ".join(nodes) + " " + tail)
    lines.append(".ends " + spec["dut"]["name"])
    try:
        return validate_netlist("\n".join(lines), spec)
    except InvalidSubmission as exc:
        raise EvaluationError(f"Invalid trusted PCB simulation mapping: {exc}") from exc
