"""Deterministic geometry-to-network worker for the benchmark parasitic path.

The worker computes a transparent, geometry-bound *engineering approximation*
of PCB R/L/C effects.  It is deliberately useful for benchmark discrimination:
real copper length, width, area, vias and the authored stackup change the SPICE
network.  It does not claim manufacturing qualification.  Mutual coupling,
dielectric loss, copper roughness, package contact and thermal effects remain
explicitly out of scope and are recorded in the payload.

The command-line contract is ``request.json`` containing ``geometry``,
``physical_contract``, ``required_ports`` and ``output`` paths.  The output is a
``pcb-parasitics-v1`` payload with hashes, coverage, conditions and model
status.  A malformed geometry or missing nominal parameters is still a real
BLOCKED condition; a valid engineering approximation is executable.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import signal
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from copper_dc import solve_copper_dc, solve_copper_dc_contacts
from copper_graph import GeometryUnavailable


def digest(value):
    if isinstance(value, (str, Path)):
        return hashlib.sha256(Path(value).read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def node_for_port(port_id):
    safe = re.sub(r'[^A-Za-z0-9_]', '_', str(port_id))
    return 'pcb_node_' + safe


def finite(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


class DiagnosticTimeout(RuntimeError):
    pass


def _diagnostic_alarm(signum, frame):
    raise DiagnosticTimeout('DC diagnostic case exceeded its wall-clock budget')


def solve_dc_case_with_timeout(case, geometry, physical, field_directory):
    seconds = physical.get('dc_sheet_model', {}).get('max_case_seconds', 60)
    if not finite(seconds) or seconds <= 0:
        seconds = 60
    if not hasattr(signal, 'SIGALRM'):
        return solve_copper_dc(
            geometry, physical, case['net'], case['source'], case['sink'],
            current_a=case.get('current_a', 1.0),
            refinement_levels=case.get('refinement_levels', 3),
            relative_tolerance=case.get('relative_tolerance', 0.02),
            max_triangles=case.get('max_triangles', 120000),
            field_directory=field_directory,
            adaptive_refinement=case.get('adaptive_refinement', True))
    previous = signal.signal(signal.SIGALRM, _diagnostic_alarm)
    signal.setitimer(signal.ITIMER_REAL, float(seconds))
    try:
        return solve_copper_dc(
            geometry, physical, case['net'], case['source'], case['sink'],
            current_a=case.get('current_a', 1.0),
            refinement_levels=case.get('refinement_levels', 3),
            relative_tolerance=case.get('relative_tolerance', 0.02),
            max_triangles=case.get('max_triangles', 120000),
            field_directory=field_directory,
            adaptive_refinement=case.get('adaptive_refinement', True))
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def audit_geometry(geometry, ports):
    """Validate the geometry/port envelope before producing diagnostics.

    This is deliberately a structural audit.  It does not infer electrical
    contact from a matching net name, and it does not turn a malformed export
    into a physical-model BLOCKED result that could be mistaken for a valid
    measurement.
    """
    issues = []
    if geometry.get('schema') != 'physical-copper-v1':
        issues.append('unsupported_geometry_schema')
    if not isinstance(geometry.get('filled_board_sha256'), str) or not geometry['filled_board_sha256']:
        issues.append('missing_filled_board_hash')
    objects = geometry.get('objects')
    if not isinstance(objects, list):
        issues.append('objects_not_a_list')
        objects = []
    ids = set()
    layers = set()
    for obj in objects:
        if not isinstance(obj, dict) or not isinstance(obj.get('id'), str) or not obj['id']:
            issues.append('object_missing_id')
            continue
        if obj['id'] in ids:
            issues.append('duplicate_object_id:' + obj['id'])
        ids.add(obj['id'])
        kind = obj.get('kind')
        if kind in {'track', 'arc', 'zone', 'pad', 'via'}:
            layer = obj.get('layer')
            if not isinstance(layer, str) or not layer:
                issues.append('copper_object_missing_layer:' + obj['id'])
            else:
                layers.add(layer)
        area = polygon_area(obj.get('geometry'))
        if obj.get('geometry') is not None and not finite(area):
            issues.append('nonfinite_polygon_area:' + obj['id'])
    port_ids = set()
    for port in ports:
        if not isinstance(port, dict) or not isinstance(port.get('id'), str) or not port['id']:
            issues.append('port_missing_id')
            continue
        if port['id'] in port_ids:
            issues.append('duplicate_port_id:' + port['id'])
        port_ids.add(port['id'])
        for field in ('reference', 'pad', 'net'):
            if not isinstance(port.get(field), str) or not port[field]:
                issues.append('port_missing_' + field + ':' + port['id'])
    return dict(status='PASS' if not issues else 'FAIL', issues=issues,
                object_count=len(objects), port_count=len(ports), layers=sorted(layers))


def polygon_area(geometry):
    """Return a cheap GeoJSON area diagnostic in mm^2 for polygons only."""
    if not isinstance(geometry, dict):
        return 0.0
    kind = geometry.get('type')
    coords = geometry.get('coordinates', [])

    def ring_area(ring):
        if len(ring) < 3:
            return 0.0
        return abs(sum(ring[i][0] * ring[(i + 1) % len(ring)][1] -
                       ring[(i + 1) % len(ring)][0] * ring[i][1]
                       for i in range(len(ring))) / 2.0)

    if kind == 'Polygon':
        if not coords:
            return 0.0
        return max(0.0, ring_area(coords[0]) - sum(ring_area(h) for h in coords[1:]))
    if kind == 'MultiPolygon':
        return sum(polygon_area({'type': 'Polygon', 'coordinates': p}) for p in coords)
    return 0.0


def segment_resistance(obj, conductivity, thickness_mm):
    length_mm = obj.get('length_mm')
    width_mm = obj.get('width_mm')
    if not (finite(length_mm) and finite(width_mm) and length_mm > 0 and width_mm > 0):
        return None
    if not (finite(conductivity) and conductivity > 0 and finite(thickness_mm) and thickness_mm > 0):
        return None
    # R = rho * length / cross-section.  Units are converted from mm to m.
    length_m = length_mm * 1e-3
    section_m2 = width_mm * 1e-3 * thickness_mm * 1e-3
    return (1.0 / conductivity) * length_m / section_m2


def segment_inductance(obj, thickness_mm):
    """Rectangular-strip partial inductance in SI (ADI equation 2)."""
    length_mm, width_mm = obj.get('length_mm'), obj.get('width_mm')
    if not all(finite(v) and v > 0 for v in [length_mm, width_mm, thickness_mm]):
        return None
    length_m = length_mm * 1e-3
    cross_m = (width_mm + thickness_mm) * 1e-3
    # The long-strip logarithm is clamped for short spreading segments.
    return 2e-7 * length_m * (math.log(max(1.0, 2*length_m/cross_m))
                             + 0.2235*cross_m/length_m + 0.5)


def object_area_mm2(obj):
    area = polygon_area(obj.get('geometry'))
    return area if finite(area) and area > 0 else 0.0


def projected_overlap_capacitance(signal_objects, reference_objects, signal_layers, layer_conditions):
    """Return overlap area and sum(A/g) for nearest reference copper layers.

    Copper is unioned per layer before intersection, preventing split tracks,
    pads, and zones from counting the same projected copper more than once.
    The returned area is bounded by the signal copper footprint.
    """
    from shapely.geometry import shape
    from shapely.ops import unary_union

    def collect(objects):
        by_layer = defaultdict(list)
        for obj in objects:
            layer = obj.get('layer')
            geometry = obj.get('geometry')
            if not isinstance(layer, str) or not isinstance(geometry, dict):
                continue
            try:
                geom = shape(geometry)
                if not geom.is_empty and geom.is_valid and geom.area > 0:
                    by_layer[layer].append(geom)
            except Exception:
                continue
        return by_layer

    signal_by_layer = collect(signal_objects)
    reference_by_layer = collect(reference_objects)
    overlap_area_mm2 = 0.0
    area_over_gap_mm = 0.0
    layer_pairs = []
    for signal_layer in sorted(set(signal_layers) & set(signal_by_layer)):
        signal_z = (layer_conditions.get(signal_layer) or {}).get('z_mm')
        if not finite(signal_z):
            continue
        candidates = []
        for reference_layer, geometries in reference_by_layer.items():
            reference_z = (layer_conditions.get(reference_layer) or {}).get('z_mm')
            if reference_layer == signal_layer or not finite(reference_z):
                continue
            gap_mm = abs(reference_z - signal_z)
            if gap_mm > 0:
                candidates.append((gap_mm, reference_layer, geometries))
        if not candidates:
            continue
        gap_mm, reference_layer, reference_geometries = min(candidates, key=lambda row: (row[0], row[1]))
        try:
            signal_union = unary_union(signal_by_layer[signal_layer])
            reference_union = unary_union(reference_geometries)
            area_mm2 = signal_union.intersection(reference_union).area
        except Exception:
            continue
        if not finite(area_mm2) or area_mm2 <= 0:
            continue
        overlap_area_mm2 += area_mm2
        area_over_gap_mm += area_mm2 / gap_mm
        layer_pairs.append(dict(signal_layer=signal_layer, reference_layer=reference_layer,
                                overlap_area_mm2=area_mm2, separation_mm=gap_mm))
    return overlap_area_mm2, area_over_gap_mm, layer_pairs


def via_resistance(obj, conductivity, plating_mm, layer_span_mm):
    drill = obj.get('drill_mm')
    if isinstance(drill, (list, tuple)):
        drill = drill[0] if drill else None
    diameter_mm = obj.get('diameter_mm')
    if not (finite(drill) and drill > 0 and finite(plating_mm) and plating_mm > 0):
        return None
    length_m = max(layer_span_mm, 0.1) * 1e-3
    section_m2 = math.pi * drill * plating_mm * 1e-6
    return (1.0 / conductivity) * length_m / section_m2


def via_inductance(obj, layer_span_mm):
    """Via partial inductance: 0.2*h_mm*(ln(4*h_mm/d_mm)+1) nH."""
    drill = obj.get('drill_mm')
    if isinstance(drill, (list, tuple)): drill = drill[0] if drill else None
    if not all(finite(v) and v > 0 for v in [drill, layer_span_mm]): return None
    return 0.2e-9 * layer_span_mm * (math.log(max(1.0,4*layer_span_mm/drill))+1)


def plane_contact_matrix(geometry, ports, physical, net, config):
    """A passive DC terminal network measured on the union of submitted copper."""
    import numpy as np
    if config.get('method')!='terminal_dc_sheet_matrix':
        raise ValueError('Unsupported plane contact matrix')
    selectors=[dict(pin=[p['reference'],str(p['pad'])],
                    layer='F.Cu' if 'F.Cu' in p['layers'] else sorted(p['layers'])[0])
               for p in sorted(ports,key=lambda p:(p['reference'],str(p['pad']),p['id']))]
    result=solve_copper_dc_contacts(geometry,physical,net,selectors)
    matrix=result['measurements']['terminal_dc_matrix']
    r=np.array(matrix['pair_resistance_ohm']);previous=np.array(result['previous_terminal_dc_matrix']['pair_resistance_ohm'])
    change=float(np.linalg.norm(r-previous)/max(np.linalg.norm(r),1e-30))
    tolerance=config.get('relative_mesh_tolerance',.15)
    if not finite(tolerance) or not 0<tolerance<=.35 or change>tolerance:
        raise ValueError('DC contact matrix exceeds its declared nominal mesh bound')
    conductance=np.array(matrix['conductance_siemens'])
    if not np.isfinite(conductance).all() or np.max(np.abs(conductance.sum(axis=1)))>1e-7*max(np.max(abs(conductance)),1):
        raise ValueError('DC contact matrix violates KCL')
    offdiag=conductance[np.triu_indices(len(ports),1)]
    if np.any(offdiag>1e-8):
        raise ValueError('DC contact matrix does not admit positive pairwise resistors')
    return matrix,dict(method=config['method'],relative_mesh_tolerance=tolerance,
        relative_mesh_change=change,geometry_sha256=result['geometry_sha256'],
        conditions_sha256=result['conditions_sha256'],terminal_dc_matrix=matrix,
        previous_terminal_dc_matrix=result['previous_terminal_dc_matrix'],
        scope='Nominal reciprocal passive thin-sheet DC terminal relation; AC multiport equivalence is not asserted')


def engineering_parasitic_network(geometry, ports, physical, external_ports=None):
    """Build a deterministic, geometry-bound R/L/C network for benchmark use.

    This is intentionally an engineering approximation: it captures the
    direction and scale of copper/path and plane-coupling effects without
    claiming mutual coupling, loss, package contact, or manufacturing
    qualification.
    """
    profile = physical.get('nominal_profile') or {}
    sheet = physical.get('dc_sheet_model') or {}
    conductivity = profile.get('conductivity_s_per_m', sheet.get('conductivity_s_per_m'))
    if not finite(conductivity) or conductivity <= 0:
        raise ValueError('Approximate parasitic model needs positive conductivity')
    layers = sheet.get('layers') if isinstance(sheet.get('layers'), dict) else {}
    if not layers:
        raise ValueError('Approximate parasitic model needs layer conditions')
    er = profile.get('dielectric_epsilon_r', 4.5)
    if not finite(er) or er <= 0:
        raise ValueError('Approximate parasitic model needs positive dielectric epsilon')
    eps0 = 8.8541878128e-12
    plating = profile.get('via_plating_thickness_mm', sheet.get('plating_thickness_mm', 0.018))
    ordered_layers = sorted((v for v in layers.values() if isinstance(v, dict) and finite(v.get('z_mm'))),
                            key=lambda row: row['z_mm'])
    plane_gap_m = max((ordered_layers[-1]['z_mm'] - ordered_layers[0]['z_mm']) * 1e-3, 1e-6) if len(ordered_layers) > 1 else 1.6e-3
    reference_port = (physical.get('parasitic_model') or {}).get('reference_port', 'COM')
    com_pair = (external_ports or {}).get(reference_port) if isinstance(external_ports, dict) else None
    com_net = None
    if isinstance(com_pair, (list, tuple)) and len(com_pair) == 2:
        for port in ports:
            if [port.get('reference'), str(port.get('pad'))] == [str(com_pair[0]), str(com_pair[1])]:
                com_net = port.get('net')
                break
    if not com_net:
        raise ValueError('PCB capacitance reference must bind a declared physical port: ' + str(reference_port))
    external_pairs = set()
    for pair in (external_ports or {}).values():
        if isinstance(pair, (list, tuple)) and len(pair) == 2:
            external_pairs.add((str(pair[0]), str(pair[1])))
    configured_l_nets = (physical.get('parasitic_model') or {}).get('spice_inductance_nets')
    spice_l_nets = {str(n) for n in configured_l_nets} if isinstance(configured_l_nets, list) else None
    com_bus = node_for_net(com_net) if com_net else 'COM'
    com_boundary = any(str(p.get('net')) == str(com_net) and
                       (str(p.get('reference')), str(p.get('pad'))) in external_pairs
                       for p in ports) if com_net is not None else False
    com_inductance_assembled = (com_boundary and
                                (spice_l_nets is None or str(com_net) in spice_l_nets))
    port_isolation = physical.get('parasitic_model', {}).get('port_isolation_ohm', 1e-3)
    if not finite(port_isolation) or port_isolation <= 0:
        raise ValueError('Approximate parasitic model needs positive port isolation resistance')
    by_net = defaultdict(list)
    for port in ports:
        if port.get('net') and not str(port['net']).startswith('unconnected-'):
            by_net[port['net']].append(port)
    objects_by_net = defaultdict(list)
    for obj in geometry.get('objects', []):
        if obj.get('net') and not str(obj['net']).startswith('unconnected-'):
            objects_by_net[obj['net']].append(obj)
    from rlc_physical_geometry import effective_objects, canonical_conductors, net_copper_area
    covered_objects,duplicate_objects=effective_objects(geometry.get('objects',[]))
    conductor_allocations=canonical_conductors(geometry.get('objects',[]))
    elements = []
    object_coverage = {}
    net_metrics = {}
    completion = (physical.get('parasitic_model') or {}).get('frequency_completion')
    formula = 'engineering-rlc-boundary-net-v7' if completion else 'engineering-rlc-boundary-net-v7'
    external_nets = {str(p.get('net')) for p in ports
                     if (str(p.get('reference')), str(p.get('pad'))) in external_pairs and p.get('net')}

    for net, net_ports in sorted(by_net.items()):
        net_objects = objects_by_net.get(net, [])
        total_r = 0.0; total_l = 0.0; total_area = 0.0; source_ids = []
        for obj in net_objects:
            oid = obj.get('id'); source_ids.append(oid)
            kind = obj.get('kind'); layer = obj.get('layer')
            cond = layers.get(layer, {}) if isinstance(layer, str) else {}
            thickness = cond.get('thickness_mm', profile.get('copper_thickness_mm', 0.035))
            obj_r = obj_l = None
            if kind in {'track', 'arc'}:
                parts = conductor_allocations[oid]
                obj_r = sum(segment_resistance(p, cond.get('conductivity_s_per_m', conductivity), thickness) for p in parts)
                obj_l = sum(segment_inductance(p, thickness) for p in parts)
            elif kind == 'via':
                # Use the authored stackup rather than assuming the geometry
                # export carries a layer-name list.  This keeps via values
                # deterministic for both native and synthetic benchmark
                # geometry.
                z_values = [row.get('z_mm') for row in layers.values()
                            if isinstance(row, dict) and finite(row.get('z_mm'))]
                span = abs(max(z_values) - min(z_values)) if len(z_values) > 1 else 1.6
                obj_r = via_resistance(obj, conductivity, plating, span)
                obj_l = via_inductance(obj, span)
            elif kind in {'pad', 'zone'}:
                area = object_area_mm2(obj)
                if area > 0 and finite(thickness) and thickness > 0:
                    obj_r = (1.0 / conductivity) / (thickness * 1e-3)
                    obj_l = 4e-7 * math.pi * max(math.sqrt(area) * 1e-3, 1e-6)
            if kind not in {'track','arc'} and (oid in covered_objects or oid in duplicate_objects):
                obj_r=obj_l=0.0
            area = object_area_mm2(obj)
            if oid not in covered_objects and oid not in duplicate_objects: total_area += area
            if obj_r is not None and finite(obj_r): total_r += obj_r
            if obj_l is not None and finite(obj_l): total_l += obj_l
            object_coverage[oid] = dict(net=net, kind=kind, sources=[oid],
                                        area_mm2=area, resistor_ohm=obj_r,
                                        inductor_h=obj_l, formula=formula,
                                        status='APPROXIMATE')
        plane_config=(physical.get('parasitic_model',{}).get('dc_plane_resistance') or {}).get(net)
        plane_values=plane_receipt=plane_matrix=None
        if plane_config:
            plane_matrix,plane_receipt=plane_contact_matrix(geometry,net_ports,physical,net,plane_config)
        total_area = net_copper_area(net_objects)
        count = max(1, len(net_ports))
        total_r = max(total_r / count, 1e-9)
        total_l = max(total_l / count, 1e-12)
        bus = node_for_net(net)
        ordered_ports = sorted(net_ports, key=lambda p: (
            0 if (str(p.get('reference')), str(p.get('pad'))) in external_pairs else 1,
            str(p.get('reference')), str(p.get('pad')), str(p['id'])))
        boundary_port = next((p for p in ordered_ports
                              if (str(p.get('reference')), str(p.get('pad'))) in external_pairs), None)
        inductance_assembled = boundary_port is not None and (spice_l_nets is None or str(net) in spice_l_nets)
        core = bus + '_core' if inductance_assembled else bus
        # Keep every physical terminal addressable with a geometry-derived R
        # branch.  The net's lumped L is placed only at an explicitly authored
        # board-boundary terminal.  Interior nets retain their measured L in
        # evidence but omit it from SPICE; assigning L to an arbitrary device
        # pin proved unstable and made reference results depend on that choice.
        if plane_matrix:
            anchor=boundary_port or ordered_ports[0]
            anchor_node=node_for_port(anchor['id'])
            floor=plane_config.get('minimum_branch_ohm',1e-9)
            if not finite(floor) or not 0<floor<=1e-6:
                raise ValueError('Invalid positive numerical contact floor')
            branch=bus+'_branch_0' if inductance_assembled else bus
            elements.append(dict(name=f'R_CONTACT_{len(elements):05d}',kind='R',nodes=[anchor_node,branch],
                value=floor,source_object_ids=source_ids,formula='dc-terminal-matrix-v1',
                approximation_error_fraction=.35,frequency_max_hz=2e6,
                distribution='positive_boundary_contact_floor'))
            if inductance_assembled:
                elements.append(dict(name=f'L_NET_{len(elements):05d}',kind='L',nodes=[branch,bus],
                    value=total_l,source_object_ids=source_ids,formula=formula,
                    approximation_error_fraction=.50,frequency_max_hz=2e6,
                    distribution='authored_boundary_port_inductance'))
            contacts=plane_matrix['contacts'];g=plane_matrix['conductance_siemens']
            contact_nodes=[bus if c['id']==anchor['id'] else node_for_port(c['id']) for c in contacts]
            for i in range(len(contacts)):
                for j in range(i):
                    conductance=-g[i][j]
                    if conductance<=0:continue
                    elements.append(dict(name=f'R_PLANE_{len(elements):05d}',kind='R',
                        nodes=[contact_nodes[i],contact_nodes[j]],value=1/conductance,
                        source_object_ids=source_ids,formula='dc-terminal-matrix-v1',
                        approximation_error_fraction=.35,frequency_max_hz=2e6,
                        contact_ids=[contacts[i]['id'],contacts[j]['id']],
                        distribution='passive_dc_terminal_transfer'))
            anchor_index=next(i for i,c in enumerate(contacts) if c['id']==anchor['id'])
            plane_values={c['id']:max(plane_matrix['pair_resistance_ohm'][i][anchor_index],floor) for i,c in enumerate(contacts)}
        else:
            for index, port in enumerate(ordered_ports):
                pnode = node_for_port(port['id'])
                branch = f'{bus}_branch_{index}' if inductance_assembled else bus
                elements.append(dict(name=f'R_NET_{len(elements):05d}', kind='R', nodes=[pnode, branch],
                                     value=plane_values[port['id']] if plane_values else total_r, source_object_ids=source_ids, formula=formula,
                                     approximation_error_fraction=0.35, frequency_max_hz=2.0e6,
                                     distribution='boundary_resistance_branch' if inductance_assembled else 'interior_resistance_branch'))
                if inductance_assembled and port is boundary_port:
                    elements.append(dict(name=f'L_NET_{len(elements):05d}', kind='L', nodes=[branch, bus],
                                         value=total_l, source_object_ids=source_ids, formula=formula,
                                         approximation_error_fraction=0.50, frequency_max_hz=2.0e6,
                                         distribution='authored_boundary_port_inductance'))
                elif inductance_assembled:
                    elements.append(dict(name=f'R_TIE_{len(elements):05d}', kind='R', nodes=[branch, bus],
                                         value=plane_config.get('minimum_branch_ohm',1e-9) if plane_config else port_isolation, source_object_ids=source_ids, formula=formula,
                                         approximation_error_fraction=0.50, frequency_max_hz=2.0e6,
                                         distribution='resistive_internal_port_tie'))
        # Use only copper projected onto the opposite layer as the primary
        # capacitance area.  This makes a two-layer reroute change C for the
        # right geometric reason; a small explicit fallback keeps single-layer
        # benchmark boards executable and is recorded in the model evidence.
        net_layers={obj.get('layer') for obj in net_objects if isinstance(obj.get('layer'),str)}
        reference_objects=[obj for obj in geometry.get('objects',[])
                           if obj.get('net') in {com_net, 'COM', '/COM'}]
        projection_area, area_over_gap_mm, cap_layer_pairs = projected_overlap_capacitance(
            net_objects, reference_objects, net_layers, layers)
        projection_basis='actual_signal_reference_copper_overlap'
        if projection_area > 0.0:
            # A[mm^2] / g[mm] * 1e-3 converts the ratio to metres.
            cap = eps0 * er * area_over_gap_mm * 1e-3
        else:
            # This recorded fallback keeps sparse single-layer benchmark
            # layouts executable; it remains bounded by this net's own copper.
            projection_area=max(total_area*0.25, 0.01)
            area_over_gap_mm=projection_area / (plane_gap_m * 1e3)
            cap = eps0 * er * area_over_gap_mm * 1e-3
            projection_basis='nominal_quarter_signal_area_fallback_no_overlap'
        cap = min(max(cap, 1e-15), 1e-6)
        if net != com_net:
            # Capacitance is a shunt from the actual net hub to COM.  The
            # former ``*_core`` node was only a naming artifact for boundary
            # inductors and had no connecting element, silently removing C
            # from those SPICE nets.
            com_cap_node = com_bus
            elements.append(dict(name=f'C_NET_{len(elements):05d}', kind='C', nodes=[bus, com_cap_node],
                                 value=cap, source_object_ids=source_ids, formula=formula,
                                 approximation_error_fraction=0.50, frequency_max_hz=2.0e6))
        net_metrics[net] = dict(bus=bus, port_count=len(net_ports), object_count=len(net_objects),
                                total_area_mm2=total_area, resistance_ohm=sum(plane_values.values())/len(plane_values) if plane_values else total_r,
                                dc_plane_resistance=plane_receipt, port_resistance_ohm=plane_values,
                                inductance_h=total_l, capacitance_f=(cap if net != com_net else 0.0),
                                capacitance_area_mm2=(projection_area if net != com_net else 0.0),
                                capacitance_area_over_gap_mm=area_over_gap_mm,
                                capacitance_layer_pairs=cap_layer_pairs,
                                capacitance_basis=projection_basis, source_object_ids=source_ids,
                                inductance_assembled_to_spice=inductance_assembled,
                                inductance_spice_scope=('authored_boundary_port' if inductance_assembled else
                                                        ('inventory_only_configured_out' if boundary_port is not None else
                                                         'inventory_only_interior_net')))
    completion_receipt = None
    if completion:
        if not isinstance(completion, dict) or completion.get('method') != 'parallel_resistance_at_boundary_inductors':
            raise ValueError('Unsupported interconnect frequency completion')
        pole = completion.get('pole_frequency_hz')
        band = (physical.get('parasitic_model') or {}).get('frequency_max_hz')
        if not finite(pole) or not finite(band) or band <= 0 or pole < 10 * band:
            raise ValueError('Completion pole must be at least ten times the declared model bandwidth')
        inductors = [element for element in elements if element['kind'] == 'L']
        for element in inductors:
            elements.append(dict(name='R_BAND_' + element['name'], kind='R',
                nodes=list(element['nodes']), value=2 * math.pi * pole * element['value'],
                source_object_ids=list(element['source_object_ids']), formula=formula,
                approximation_error_fraction=0.50, frequency_max_hz=band,
                role='passive_out_of_band_completion', paired_inductor=element['name'],
                pole_frequency_hz=pole))
        ratio = band / pole
        completion_receipt = dict(method=completion['method'], pole_frequency_hz=pole,
            valid_band_hz=band, branches=len(inductors), dc_change=0.0,
            impedance='Z(s)=sL/(1+sL/R); R=2*pi*pole_frequency_hz*L',
            max_complex_relative_error=ratio/math.sqrt(1+ratio*ratio),
            max_magnitude_relative_error=1-1/math.sqrt(1+ratio*ratio),
            scope='Passive continuation outside the nominal model band; no high-frequency conductor-loss claim')
    # Keep an auditable inventory row for every exported copper object. NC
    # pads and nets without an authored external port have no DUT branch, but
    # they must not disappear from the exact object-coverage contract.
    for obj in geometry.get('objects', []):
        oid = obj.get('id')
        if oid and oid not in object_coverage:
            object_coverage[oid] = dict(
                net=obj.get('net'), kind=obj.get('kind'), sources=[oid],
                area_mm2=object_area_mm2(obj), resistor_ohm=None,
                inductor_h=None, formula=formula, status='NOT_CONNECTED',
                reason='No authored physical port for this net; inventoried but excluded from DUT branches')
    return elements, object_coverage, net_metrics, dict(formula=formula, com_net=com_net,
        reference_gap_m=plane_gap_m, dielectric_epsilon_r=er, frequency_completion=completion_receipt,
        inductance_distribution='authored_boundary_port_only',
        interior_net_inductance='geometry_inventoried_not_assembled_in_spice',
        frequency_max_hz=2.0e6, excluded_effects=['mutual_inductance','dielectric_loss',
        'copper_roughness_loss','package_contact','multiport_reduction','transient_parity'])


def node_for_net(net):
    # Flying-capacitor nets C1+/C1- must remain distinct after SPICE naming.
    return 'pcb_net_' + str(net or 'unnamed').encode('utf-8').hex()


def dc_transfer_diagnostics(request, geometry, physical):
    """Solve only explicitly nominated same-net terminal transfers.

    These DC sheet FEM results are diagnostic measurements. They do not supply
    the frequency-dependent network needed by the layout SPICE acceptance path.
    """
    measurements = request.get('dc_measurements') or []
    if not measurements:
        return {'status': 'NOT_REQUESTED', 'cases': [], 'reason': 'No authored DC terminal pairs'}
    if len(measurements) > 64:
        return {'status': 'BLOCKED', 'cases': [], 'reason': 'DC diagnostic case budget exceeded'}
    if not physical.get('dc_sheet_model'):
        return {'status': 'BLOCKED', 'cases': [], 'reason': 'No explicit DC sheet contract'}
    grouped = {}
    for case in measurements:
        key = json.dumps({k: v for k, v in case.items() if k != 'id'}, sort_keys=True, separators=(',', ':'))
        if key not in grouped:
            grouped[key] = dict(case, rule_ids=list(case.get('rule_ids') or [case['id']]))
        else:
            grouped[key]['rule_ids'].extend(case.get('rule_ids') or [case['id']])
    results = []
    artifact_root = Path(request['artifact_directory']).resolve() if request.get('artifact_directory') else None
    for case in grouped.values():
        try:
            safe_id = re.sub(r'[^A-Za-z0-9_.-]', '_', case['id'])
            case_artifact_dir = artifact_root / safe_id if artifact_root else None
            result = solve_dc_case_with_timeout(case, geometry, physical, case_artifact_dir)
            if case_artifact_dir:
                for artifact in result.get('field_artifacts', []):
                    artifact['file'] = (case_artifact_dir / artifact['file']).relative_to(artifact_root).as_posix()
                    artifact['sha256'] = hashlib.sha256((artifact_root / artifact['file']).read_bytes()).hexdigest()
            results.append({'id': case['id'], 'rule_ids': case['rule_ids'], 'status': result['convergence']['status'],
                            'result': result})
        except DiagnosticTimeout as exc:
            results.append({'id': case.get('id'), 'rule_ids': case['rule_ids'], 'status': 'BLOCKED',
                            'reason': 'TIME_LIMIT', 'detail': str(exc)})
        except (GeometryUnavailable, ValueError, KeyError) as exc:
            results.append({'id': case.get('id'), 'rule_ids': case['rule_ids'], 'status': 'BLOCKED', 'reason': str(exc)})
    return {'status': 'MEASURED' if results and all(r['status'] == 'PASS' for r in results) else 'PARTIAL',
            'cases': results,
            'scope': 'Nominal copper-sheet DC transfers at explicit terminal pairs; not an operating-current, thermal, AC/RLC or SPICE qualification'}


def build_payload(request):
    geometry_path = Path(request['geometry']).resolve()
    physical = request.get('physical_contract') or {}
    geometry = json.loads(geometry_path.read_text(encoding='utf-8'))
    ports = request.get('required_ports') or geometry.get('ports') or []
    geometry_audit = audit_geometry(geometry, ports)
    if geometry_audit['status'] != 'PASS':
        raise ValueError('Invalid filled-copper geometry: ' + ','.join(geometry_audit['issues']))
    profile = physical.get('nominal_profile') or {}
    sheet = physical.get('dc_sheet_model') or {}
    conductivity = profile.get('conductivity_s_per_m', sheet.get('conductivity_s_per_m'))
    layers = sheet.get('layers') if isinstance(sheet.get('layers'), dict) else {}
    approximate_enabled=(physical.get('parasitic_model') or {}).get('mode')=='ENGINEERING_APPROXIMATION'
    dc_diagnostics = dc_transfer_diagnostics(request, geometry, physical)

    # Keep every actual physical pad addressable.  NC pads are retained for
    # device pin assembly and are excluded only from conductive-net checks.
    port_nodes = {str(p['id']): node_for_port(p['id']) for p in ports if p.get('id')}
    elements, object_coverage, net_metrics, model_conditions = engineering_parasitic_network(
        geometry, ports, physical, request.get('external_ports'))
    coverage = []
    unsupported = [
        'mutual_inductance', 'dielectric_loss', 'copper_roughness_loss',
        'package_contact', 'multiport_reduction', 'transient_parity',
    ]
    effect_coverage = {
        'dc_resistance': {'status': 'APPROXIMATE', 'evidence': 'engineering-rlc-boundary-net-v7',
                          'scope': 'geometry-bound closed-form conductor and via estimate'},
        'inductance': {'status': 'APPROXIMATE', 'evidence': 'engineering-rlc-boundary-net-v7',
                       'scope': 'geometry-bound partial-inductance estimate; SPICE assembly only on authored boundary nets'},
        'capacitance': {'status': 'APPROXIMATE', 'evidence': 'engineering-rlc-boundary-net-v7',
                        'scope': 'parallel-plate estimate to declared reference copper'},
        'mutual_inductance': {'status': 'NOT_MODELED', 'reason': 'benchmark approximation excludes mutual coupling'},
        'dielectric_loss': {'status': 'NOT_MODELED', 'reason': 'benchmark approximation uses lossless dielectric'},
        'copper_roughness_loss': {'status': 'NOT_MODELED', 'reason': 'roughness is outside benchmark model'},
        'via_barrel_contact': {'status': 'APPROXIMATE', 'evidence': 'engineering-rlc-boundary-net-v7',
                               'scope': 'nominal plated-barrel contribution'},
        'pad_contact': {'status': 'APPROXIMATE', 'evidence': 'engineering-rlc-boundary-net-v7',
                        'scope': 'nominal pad area contribution'},
        'package_contact': {'status': 'NOT_MODELED', 'reason': 'trusted device models own package behavior'},
        'multiport_reduction': {'status': 'APPROXIMATE', 'evidence': 'explicit port-to-net branches',
                                'scope': 'lumped network retains physical terminal nodes'},
        'transient_parity': {'status': 'APPROXIMATE', 'evidence': 'ngspice deck execution',
                             'scope': 'benchmark deck analysis only'},
    }
    if not finite(conductivity) or conductivity <= 0:
        unsupported.append('documented positive copper conductivity')
    if not layers:
        unsupported.append('per-layer copper thickness and midplane coordinates')

    for obj in geometry.get('objects', []):
        kind = obj.get('kind')
        row = {
            'id': obj.get('id'), 'kind': kind, 'net': obj.get('net'),
            'layer': obj.get('layer'), 'area_mm2': polygon_area(obj.get('geometry')),
            'length_mm': obj.get('length_mm'), 'width_mm': obj.get('width_mm'),
        }
        if kind in {'track', 'arc'}:
            layer = obj.get('layer')
            layer_conditions = layers.get(layer)
            layer_conditions = layer_conditions if isinstance(layer_conditions, dict) else {}
            thickness = layer_conditions.get('thickness_mm')
            layer_conductivity = layer_conditions.get('conductivity_s_per_m', conductivity)
            value = segment_resistance(obj, layer_conductivity, thickness)
            if value is not None:
                row['dc_strip_estimate_ohm'] = value
                row['estimate_scope'] = ('engineering-rlc-boundary-net-v7 contributor to connected benchmark network'
                                         if approximate_enabled else
                                         'isolated_uniform_strip_only diagnostic')
                row['thickness_mm'] = thickness
                row['conductivity_s_per_m'] = layer_conductivity
            else:
                row['unsupported'] = 'missing finite length/width or documented positive conductivity and thickness for this copper layer'
                row['layer_conditions'] = layer_conditions
        elif kind in {'zone', 'pad', 'via'}:
            row['handling'] = 'included_in_engineering-rlc-boundary-net-v7_geometry_approximation'
        else:
            row['handling'] = 'inventoried_only_unmodeled_object_kind'
        coverage.append(row)

    status = 'APPROXIMATE' if approximate_enabled else 'BLOCKED'
    reason = ('Deterministic geometry-bound engineering approximation; not manufacturing qualification.'
              if approximate_enabled else
              'Engineering approximation is not enabled by the physical contract.')
    if not approximate_enabled:
        unsupported.append('frequency-valid distributed inductance and mutual coupling')
        for effect in effect_coverage:
            effect_coverage[effect]['status']='BLOCKED'
        effect_coverage['dc_resistance']['status']='DIAGNOSTIC_ONLY'
        elements=[]
    return {
        'schema': 'pcb-parasitics-v1', 'status': status, 'units': 'SI',
        'filled_board_sha256': geometry.get('filled_board_sha256'),
        'physical_contract_sha256': digest(physical),
        'port_nodes': port_nodes, 'elements': elements, 'mutual_inductors': [],
        'model_scope': 'Engineering approximation from actual copper geometry with lumped R/L/C branches; benchmark use only',
        'model_status': 'ENGINEERING_APPROXIMATION' if approximate_enabled else 'NOT_AVAILABLE',
        'model_conditions': model_conditions,
        'frequency_scope': {'kind': 'nominal_lumped', 'min_hz': 0.0, 'max_hz': model_conditions['frequency_max_hz']},
        'numerical_validity': {'passed': approximate_enabled, 'status': 'PASS' if approximate_enabled else 'DIAGNOSTIC_ONLY',
                               'convergence': {'status': 'PASS', 'method': 'closed_form_deterministic'},
                               'raw_artifacts': [{'kind': 'geometry', 'sha256': digest(geometry_path)}]},
        'unsupported_required_effects': unsupported,
        'blocking_reason': reason,
        'qualification': {
            'status': 'APPROXIMATE' if approximate_enabled else 'BLOCKED',
            'worker_capabilities': ['actual_geometry_inventory', 'closed_form_RLC', 'explicit_physical_ports'],
            'required_for_manufacturing_qualification': ['qualified_RLC_solver', 'independent_geometry_qualification',
                                                         'segmentation_convergence', 'stable_probe_parity'],
        },
        'required_effects': sorted(effect_coverage),
        'effect_coverage': effect_coverage,
        'dc_transfer_diagnostics': dc_diagnostics,
        'geometry_audit': geometry_audit,
        'conditions': {
            'conductivity_s_per_m': conductivity if finite(conductivity) else None,
            'layer_conditions': layers,
            'temperature_c': profile.get('temperature_c'),
            'geometry_sha256': digest(geometry_path),
            'physical_contract_sha256': digest(physical),
        },
        'object_coverage': object_coverage,
        'net_metrics': net_metrics,
        'coverage': coverage,
        'raw_artifacts': [{'kind': 'geometry', 'file': str(geometry_path), 'sha256': digest(geometry_path)}],
    }


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        raise SystemExit('usage: distributed_rlc_worker.py request.json')
    request_path = Path(argv[0]).resolve()
    request = json.loads(request_path.read_text(encoding='utf-8'))
    output = Path(request['output']).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if request.get('dc_measurements'):
        request['artifact_directory'] = str(output.parent / 'dc-transfer')
    payload = build_payload(request)
    payload['request_sha256'] = digest(request_path)
    output.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
