"""Trusted schematic, task-specific circuit assertions and mechanical contract.

Only the PCB is submitted. The schematic and mechanical assets are public task
requirements, taken from the evaluator's private copy, never candidate siblings.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET

from spice import EvaluationError, InvalidSubmission, command, trusted_path

MANUFACTURING_DEFAULTS = {"silk_clearance_mm": 0.15, "text_height_mm": 0.8, "text_thickness_mm": 0.12}
ASSERTION_FIELDS = {
    "connected": {"pins"}, "isolated": {"pins"},
    "pin_net": {"pin", "net"}, "net_members": {"net", "pins"},
    "value": {"reference", "value"}, "footprint": {"reference", "footprint"},
}


def checked_command(argv, work, timeout):
    try:
        return command(argv, work, timeout, env_overrides={"KICAD_CONFIG_HOME": str(work / "kicad-config")})
    except InvalidSubmission as exc:
        raise EvaluationError(str(exc)) from exc


def finite(value, label, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise EvaluationError(f"{label} must be a finite {'positive' if positive else 'nonnegative'} number")


def vector(value, label, positive=False):
    if not isinstance(value, list) or len(value) != 3 or any(
            type(v) not in (int, float) or not math.isfinite(v) or (positive and v <= 0) for v in value):
        raise EvaluationError(f"{label} must contain three finite {'positive ' if positive else ''}numbers")


def resources(pcb):
    sch, mech = pcb["schematic"], pcb["mechanical"]
    result = {sch["root"], *sch["files"], mech["enclosure"], mech["assembly_space"],
              *(m["file"] for m in mech["components"].values())}
    source=pcb.get('physical_contract',{}).get('parameter_sources',{}).get('file')
    if source: result.add(source)
    return result


def private_resources(pcb):
    """Trusted model implementation/qualification records never enter solver inputs."""
    result=set(resources(pcb))
    physical=pcb.get('physical_contract',{})
    for record in physical.get('qualification',{}).get('records',{}).values():
        result.add(record['file'])
        for raw in record.get('raw_artifacts',[]): result.add(raw['file'])
    for claim in (physical.get('performance_scope') or {}).get('claims',[]):
        for exclusion in claim.get('excluded_effects',{}).values():
            for row in exclusion.get('qualification_evidence',[]):result.add(row['file'])
    extractor=physical.get('extractor') or {}
    if extractor.get('worker'): result.add(extractor['worker'])
    for record in extractor.get('resources',[]): result.add(record['file'])
    return result


def validate(pcb, root):
    if "profile" in pcb:
        raise EvaluationError("Legacy pcb.profile is unsupported; declare versioned object-specific engineering rules")
    try:
        manufacturing = pcb.get("manufacturing", MANUFACTURING_DEFAULTS)
        if set(manufacturing) != set(MANUFACTURING_DEFAULTS):
            raise EvaluationError("Declare all three manufacturing minima: silk clearance, text height and thickness")
        for key, value in manufacturing.items():
            finite(value, key, positive=True)
        sch, mech, assertions = pcb["schematic"], pcb["mechanical"], pcb["netlist_assertions"]
        if set(sch) != {"root", "files"} or sch["root"] not in sch["files"]:
            raise EvaluationError("schematic.files must include the root and every hierarchical sheet")
        if len(set(sch["files"])) != len(sch["files"]) or any(
                not p.startswith("board/") or not p.endswith(".kicad_sch") for p in sch["files"]):
            raise EvaluationError("Schematic resources must be unique board/*.kicad_sch files")
        if not isinstance(assertions, list) or not assertions:
            raise EvaluationError("PCB tasks require a nonempty list of task-specific netlist assertions")
        ids, predicates = set(), set()
        for a in assertions:
            kind = a["kind"]
            if kind not in ASSERTION_FIELDS or set(a) != {"id", "kind"} | ASSERTION_FIELDS[kind]:
                raise EvaluationError("Unknown assertion kind or fields")
            if not isinstance(a["id"], str) or not a["id"].strip() or a["id"] in ids:
                raise EvaluationError("Assertion IDs must be unique and nonempty")
            ids.add(a["id"])
            pins = a.get("pins", [a["pin"]] if "pin" in a else [])
            if any(not isinstance(p, list) or len(p) != 2 or
                   not all(isinstance(x, str) and x for x in p) for p in pins):
                raise EvaluationError("Assertion pins use [reference, pad] pairs")
            if "pins" in a and (len(pins) < (1 if kind == "net_members" else 2) or
                                len({tuple(p) for p in pins}) != len(pins)):
                raise EvaluationError("Pin sets must be nonempty, distinct and nontrivial")
            for key in ("net", "reference", "value", "footprint"):
                if key in a and (not isinstance(a[key], str) or not a[key]):
                    raise EvaluationError(f"Assertion {key} must be nonempty")
            predicate = {k: v for k, v in a.items() if k != "id"}
            if "pins" in predicate:
                predicate["pins"] = sorted(predicate["pins"])
            signature = json.dumps(predicate, sort_keys=True)
            if signature in predicates:
                raise EvaluationError("Netlist assertions must use distinct predicates")
            predicates.add(signature)
        if set(mech) != {"enclosure", "assembly_space", "components", "terminals", "clearance_mm", "volume_tolerance_mm3"}:
            raise EvaluationError("Declare enclosure, assembly_space, components, terminals, clearance_mm and volume_tolerance_mm3")
        finite(mech["clearance_mm"], "Assembly clearance", positive=True)
        finite(mech["volume_tolerance_mm3"], "Boolean volume tolerance")
        if mech["volume_tolerance_mm3"] > 0.001:
            raise EvaluationError("Boolean tolerance must be <= 0.001 mm^3; it is not a collision waiver")
        if not mech["components"] or not mech["terminals"]:
            raise EvaluationError("Mechanical checks need component models and terminal envelopes")
        for m in mech["components"].values():
            if set(m) != {"file"}:
                raise EvaluationError("Component models must be prealigned in the documented footprint-local frame")
        terminal_ids = set()
        for t in mech["terminals"]:
            if set(t) != {"id", "reference", "min_mm", "size_mm"} or not t["id"] or t["id"] in terminal_ids:
                raise EvaluationError("Terminal envelopes need unique IDs, a reference, min_mm and size_mm")
            terminal_ids.add(t["id"])
            if t["reference"] not in mech["components"]:
                raise EvaluationError("Terminal envelope references an unknown component")
            vector(t["min_mm"], "Terminal origin")
            vector(t["size_mm"], "Terminal size", positive=True)
        for p in private_resources(pcb):
            if Path(p).is_absolute() or ".." in Path(p).parts or not p.startswith(("board/", "models/", "physical/")):
                raise EvaluationError("Assets must be relative paths beneath board/, models/ or physical/")
            trusted_path(root, p)
        for p in [mech["enclosure"], mech["assembly_space"], *(m["file"] for m in mech["components"].values())]:
            if Path(p).suffix.lower() not in {".step", ".stp"}:
                raise EvaluationError("Mechanical assets must be solid STEP files")
    except (KeyError, TypeError, AttributeError) as exc:
        raise EvaluationError(f"Incomplete PCB specification: {exc}") from exc


def netlist_assertions(components, assertions):
    def net(pin):
        values = set(components[pin[0]]["pads"][pin[1]])
        if len(values) != 1 or not next(iter(values)):
            raise ValueError("Pin needs one nonempty net")
        return next(iter(values))

    results = []
    for a in assertions:
        try:
            kind = a["kind"]
            if kind in {"connected", "isolated"}:
                nets = [net(p) for p in a["pins"]]
                ok = len(set(nets)) == (1 if kind == "connected" else len(nets))
            elif kind == "pin_net":
                ok = net(a["pin"]) == a["net"]
            elif kind == "net_members":
                members = {(r, p) for r, fp in components.items() for p, ns in fp["pads"].items()
                           if a["net"] in ns}
                ok = members == {tuple(p) for p in a["pins"]} and all(net(p) == a["net"] for p in a["pins"])
            else:
                ok = components[a["reference"]][kind] == a[kind]
            results.append({"id": a["id"], "kind": kind, "status": "PASS" if ok else "FAIL"})
        except (KeyError, ValueError) as exc:
            results.append({"id": a["id"], "kind": a["kind"], "status": "FAIL", "error": str(exc)})
    return {"status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL", "checks": results}


def schematic_inventory(xml):
    """Full exported component/pin membership, including intentionally NC pins."""
    root = ET.fromstring(xml)
    libraries = {}
    for lib in root.findall("./libparts/libpart"):
        libraries[(lib.attrib["lib"], lib.attrib["part"])] = {
            p.attrib["num"] for p in lib.findall("./pins/pin")}
    components = {}
    for c in root.findall("./components/comp"):
        ref, lib = c.attrib["ref"], c.find("libsource")
        if ref in components or lib is None:
            raise EvaluationError("Duplicate schematic reference or missing library source")
        pins = libraries[(lib.attrib["lib"], lib.attrib["part"])]
        components[ref] = {"value": c.findtext("value", ""), "footprint": c.findtext("footprint", ""),
                           "pads": {p: [""] for p in pins}}
    seen = set()
    for n in root.findall("./nets/net"):
        for pin in n.findall("node"):
            ref, num = pin.attrib["ref"], pin.attrib["pin"]
            if (ref, num) in seen or ref not in components or num not in components[ref]["pads"]:
                raise EvaluationError("Duplicate or unknown pin in schematic net export")
            seen.add((ref, num))
            # KiCad may name explicit NC nets; preserve that name for board parity.
            components[ref]["pads"][num] = [n.attrib["name"]]
    if not components:
        raise EvaluationError("Empty trusted schematic export")
    return components


def parity(actual, expected):
    issues = []
    if set(actual) != set(expected):
        issues.append({"check": "references", "missing": sorted(set(expected) - set(actual)),
                       "extra": sorted(set(actual) - set(expected))})
    for ref in sorted(set(actual) & set(expected)):
        for field in ("value", "footprint"):
            if actual[ref][field] != expected[ref][field]:
                issues.append({"check": field, "reference": ref})
        # Repeated physical pads with the same number are legal if their net agrees.
        pads = {p: sorted(set(ns)) for p, ns in actual[ref]["pads"].items() if p}
        if pads != expected[ref]["pads"]:
            issues.append({"check": "pins_and_nets", "reference": ref})
    return {"status": "FAIL" if issues else "PASS", "issues": issues}


def parse_erc(data):
    if not isinstance(data.get("sheets"), list) or not data["sheets"]:
        raise EvaluationError("Incomplete ERC JSON report")
    violations = []
    for sheet in data["sheets"]:
        if not isinstance(sheet.get("violations"), list):
            raise EvaluationError("ERC sheet lacks a violations list")
        for v in sheet["violations"]:
            if v.get("severity") not in {"error", "warning"} or not v.get("type"):
                raise EvaluationError("Unknown/excluded ERC violation")
            violations.append(v)
    return {"status": "FAIL" if violations else "PASS", "violations": violations}


def check_schematic(pcb, root, work, components, run_erc=False):
    # Preserve hierarchy paths, but never copy a project, exclusions or user config.
    for relative in pcb["schematic"]["files"]:
        dest = work / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(trusted_path(root, relative), dest)
    schematic = work / pcb["schematic"]["root"]
    schematic.with_suffix(".kicad_pro").write_text(json.dumps({"meta": {"version": 1}}))
    # A headless KiCad installation has no first-run global library tables.
    # Use the installed, versioned library tables, never the user's project ones.
    table_root = Path(os.environ.get("KICAD_LIBRARY_TEMPLATE_DIR", "/usr/share/kicad/template"))
    for name in ("sym-lib-table", "fp-lib-table"):
        table = table_root / name
        if not table.is_file():
            raise EvaluationError(f"Missing installed KiCad library table: {table}")
        contents = table.read_text(encoding="utf-8")
        for kind, folder in (("SYMBOL", "symbols"), ("FOOTPRINT", "footprints")):
            contents = re.sub(r"\$\{KICAD\d+_" + kind + r"_DIR\}",
                              (table_root.parent / folder).as_posix(), contents)
        (schematic.parent / name).write_text(contents, encoding="utf-8")
    # Resolve every sheet resource before invoking the CLI; disallow external sheets.
    from pcb_sexpr import sexpr
    allowed = {(work / p).resolve() for p in pcb["schematic"]["files"]}
    for path in allowed:
        tree = sexpr(path.read_text(encoding="utf-8"))
        for sheet in (n for n in tree if isinstance(n, list) and n[0] == "sheet"):
            names = [p[2] for p in sheet if isinstance(p, list) and p[:2] == ["property", "Sheetfile"]]
            if len(names) != 1 or (path.parent / names[0]).resolve() not in allowed:
                raise EvaluationError("Missing/unsafe hierarchical schematic sheet")
    erc = None
    if run_erc:
        erc_path = work / "erc.json"
        result = checked_command(["kicad-cli", "sch", "erc", "--format", "json", "--severity-all",
                          "--exit-code-violations", "--output", str(erc_path), str(schematic)], work, 90)
        if result.returncode not in (0, 5) or not erc_path.is_file():
            raise EvaluationError("ERC requires a working KiCad CLI; see commands.jsonl")
        erc = parse_erc(json.loads(erc_path.read_text(encoding="utf-8")))
        if (result.returncode == 5) != (erc["status"] == "FAIL"):
            raise EvaluationError("ERC exit code disagrees with report")
    net_path = work / "schematic.xml"
    result = checked_command(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                      "--output", str(net_path), str(schematic)], work, 90)
    if result.returncode or not net_path.is_file():
        raise EvaluationError("Cannot export trusted schematic netlist")
    expected = schematic_inventory(net_path.read_text(encoding="utf-8"))
    return erc, parity(components, expected)


def check_mechanical(pcb, root, work, native):
    config = json.loads(json.dumps(pcb["mechanical"]))
    if set(config["components"]) != set(native["components"]):
        raise EvaluationError("Every board component needs exactly one trusted mechanical model")
    config["enclosure"] = str(trusted_path(root, config["enclosure"]))
    config["assembly_space"] = str(trusted_path(root, config["assembly_space"]))
    for model in config["components"].values():
        model["file"] = str(trusted_path(root, model["file"]))
    step = work / "board.step"
    result = checked_command(["kicad-cli", "pcb", "export", "step", "--board-only", "--force",
                      "--user-origin", "0x0mm", "--output", str(step), str(work / "candidate.kicad_pcb")], work, 360)
    if result.returncode or not step.is_file() or step.stat().st_size == 0:
        raise EvaluationError("Cannot generate PCB solid from submitted board")
    request = {"mechanical": config, "board_step": str(step), "components": native["components"],
               "thickness_mm": native["thickness_mm"], "output": str(work / "mechanical.json")}
    path = work / "mechanical-request.json"
    path.write_text(json.dumps(request), encoding="utf-8")
    result = checked_command([os.environ.get("FREECAD_PYTHON", "/usr/bin/python3"),
                      str(Path(__file__).with_name("pcb_mechanical.py")), str(path)], work, 360)
    output = work / "mechanical.json"
    if result.returncode or not output.is_file():
        raise EvaluationError("FreeCAD solid verification failed; see commands.jsonl")
    report = json.loads(output.read_text(encoding="utf-8"))
    if report.get("status") != "OK":
        raise EvaluationError(report.get("error", "Invalid mechanical worker report"))
    return report["pcb_model"], report["mechanical_fit"]
