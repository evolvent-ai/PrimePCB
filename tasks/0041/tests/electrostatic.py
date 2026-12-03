"""Finite-foil/barrel electrostatic diagnostics, deliberately separate from RLC.

Piecewise prismatic solids are partitioned at every physical z boundary. Only
exposed interfaces are panelled: overlapping pads/tracks/planes and barrel/foil
contacts never create duplicate internal faces. Electrically disconnected
pieces retain different conductors even when their KiCad net names match.
FastCap's Maxwell matrix describes static equipotential *bodies*, not physical
terminal transfer impedances, and must not be assembled as a distributed DUT.
"""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import time

import numpy as np
from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import Polygon, shape
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from copper_dc import conditions, positive, _parts
from copper_graph import GeometryUnavailable


PRECISION_MM = 1e-6


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _geometry(raw):
    g = shape(raw)
    if not g.is_valid or g.is_empty:
        raise GeometryUnavailable('Invalid/empty electrostatic solid polygon')
    result = set_precision(g, PRECISION_MM)
    if result.is_empty or len(_parts(result)) != len(_parts(g)) or sum(len(p.interiors) for p in _parts(result)) != sum(len(p.interiors) for p in _parts(g)):
        raise GeometryUnavailable('Electrostatic precision changes polygon topology')
    return result


def nominal_core_regions(data, physical):
    """Explicit CAD gap epsilon takes priority. No invented soldermask material."""
    _, _, _, layers = conditions(physical, data['layers'])
    ordered = sorted(layers, key=lambda l: layers[l]['z_mm'])
    if len(ordered) != 2:
        raise GeometryUnavailable('Nominal dielectric author supports two copper layers only')
    low, high = (layers[l] for l in ordered)
    lo = low['z_mm']+low['thickness_mm']/2
    hi = high['z_mm']-high['thickness_mm']/2
    if hi <= lo:
        raise GeometryUnavailable('No positive dielectric core separation')
    explicit = physical.get('existing_stackup')
    if explicit:
        # The current DC mapping puts its first copper outer face at z=0.
        z = 0.; regions = []
        for entry in explicit[0][1:]:
            if not isinstance(entry, list) or not entry or entry[0] != 'layer':
                continue
            attrs = {a[0]:a[1:] for a in entry[2:] if isinstance(a, list) and a}
            kind = attrs.get('type', [''])[0]
            if kind not in {'copper', 'core', 'prepreg'}:
                continue
            thickness = positive(float(attrs['thickness'][0]), 'CAD thickness')
            if kind != 'copper':
                if 'epsilon_r' not in attrs:
                    raise GeometryUnavailable('Explicit dielectric layer lacks epsilon_r')
                regions.append(dict(id=entry[1], z_min_mm=z, z_max_mm=z+thickness,
                    epsilon_r=positive(float(attrs['epsilon_r'][0]), 'CAD epsilon'), basis='EXPLICIT_CAD_STACKUP'))
            z += thickness
        if not regions:
            raise GeometryUnavailable('Explicit stackup has no dielectric regions')
        return regions
    epsilon = positive(physical.get('nominal_profile', {}).get('dielectric_epsilon_r'), 'nominal core epsilon')
    return [dict(id='nominal-core', z_min_mm=lo, z_max_mm=hi, epsilon_r=epsilon,
        basis='SOURCED_NOMINAL_TASK_CONDITIONS')]


def build_solids(data, physical, dielectric_regions=(), curve_tolerance_mm=0.):
    if data.get('units') != 'mm' or data.get('schema') != 'physical-copper-v1':
        raise GeometryUnavailable('Electrostatic geometry requires physical-copper-v1 in mm')
    _, _, plating, layers = conditions(physical, data['layers'])
    holes = data.get('drilled_holes')
    if holes is None:
        raise GeometryUnavailable('Explicit drilled-hole inventory is required')
    required = {o['via_id'] for o in data['objects'] if o['kind'] == 'via'}
    required.update(p['id'] for p in data['ports'] if p.get('plated'))
    if not required <= {h['id'] for h in holes}:
        raise GeometryUnavailable('Missing electrostatic via/PTH drill geometry')
    if not isinstance(curve_tolerance_mm, (int, float)) or not math.isfinite(curve_tolerance_mm) or curve_tolerance_mm < 0:
        raise ValueError('Invalid electrostatic curve approximation tolerance')
    approximation_records = []
    def approximate(g, kind, identifier):
        if g.is_empty or not curve_tolerance_mm:
            return g
        topology = lambda x:(len(_parts(x)), sum(len(p.interiors) for p in _parts(x)))
        chosen = curve_tolerance_mm; backoff = []
        for _ in range(9):
            result = set_precision(g.simplify(chosen, preserve_topology=True), PRECISION_MM)
            displacement = g.boundary.hausdorff_distance(result.boundary)
            if topology(g) == topology(result) and displacement <= chosen+2*PRECISION_MM:
                break
            backoff.append(chosen); chosen /= 2
        else:
            # A difficult narrow polygon may keep its exact source geometry.
            # Do not erase a hole/neck merely to meet a field-solver budget.
            result = g; displacement = 0.; chosen = 0.
        approximation_records.append(dict(kind=kind, id=identifier, tolerance_mm=curve_tolerance_mm,
            actual_tolerance_mm=chosen, rejected_tolerances_mm=backoff,
            boundary_hausdorff_mm=displacement, symmetric_difference_area_mm2=g.symmetric_difference(result).area,
            original_area_mm2=g.area, approximation_area_mm2=result.area))
        return result
    hole_shapes = {h['id']:approximate(_geometry(h['geometry']), 'finished-drill', h['id']) for h in holes}
    prisms = []
    for layer, params in layers.items():
        cut = unary_union([hole_shapes[h['id']] for h in holes if layer in h['layers']])
        nets = sorted({o['net'] for o in data['objects'] if o['layer'] == layer})
        for net in nets:
            # Unnamed metal is still a real floating conductor; it is never dropped.
            union = unary_union([_geometry(o['geometry']) for o in data['objects'] if o['layer'] == layer and o['net'] == net])
            # Union before decimation preserves continuous pad/track contacts.
            g = approximate(union, 'foil-union', layer+':'+net).difference(cut)
            if not g.is_empty:
                prisms.append(dict(net=net, geometry=g, lo=params['z_mm']-params['thickness_mm']/2,
                    hi=params['z_mm']+params['thickness_mm']/2, kind='foil'))
    for h in holes:
        if not h.get('plated'):
            continue
        ds = h.get('drill_mm', [])
        if len(ds) != 2 or abs(ds[0]-ds[1]) > 1e-9:
            raise GeometryUnavailable('Slotted plating needs an authored barrel surface model')
        positive(ds[0], 'finished drill')
        touched = [layers[l] for l in h['layers']]
        if not touched:
            raise GeometryUnavailable('Plated drill has no explicit layer span')
        lo = min(r['z_mm']-r['thickness_mm']/2 for r in touched)
        hi = max(r['z_mm']+r['thickness_mm']/2 for r in touched)
        # Exported finished void + outward nominal plating, with circular-buffer
        # polygon error retained as a model approximation, never solid via fill.
        hole = hole_shapes[h['id']]
        outer = approximate(hole.buffer(plating, quad_segs=16), 'barrel-outer', h['id'])
        annulus = set_precision(outer.difference(hole), PRECISION_MM)
        prisms.append(dict(net=h['net'], geometry=annulus, lo=lo, hi=hi, kind='barrel'))
    regions = []
    if dielectric_regions:
        if not data.get('board_boundary'):
            raise GeometryUnavailable('Actual board boundary/cutouts required for dielectric interfaces')
        board = approximate(_geometry(data['board_boundary']), 'board-boundary', 'outline')
        for region in dielectric_regions:
            lo = float(region['z_min_mm']); hi = float(region['z_max_mm'])
            er = positive(region['epsilon_r'], 'dielectric epsilon')
            if not math.isfinite(lo) or not math.isfinite(hi) or hi <= lo:
                raise ValueError('Invalid dielectric z range')
            # A drill void occupies only its actual through/blind layer span.
            cut = []
            for h in holes:
                span = [layers[l] for l in h['layers']]
                if span and max(r['z_mm']+r['thickness_mm']/2 for r in span) > lo and min(r['z_mm']-r['thickness_mm']/2 for r in span) < hi:
                    cut.append(hole_shapes[h['id']])
            regions.append(dict(label='d'+str(len(regions)), epsilon=er, lo=lo, hi=hi,
                geometry=board.difference(unary_union(cut)), declaration=region))
    zs = sorted({round(p[k], 12) for p in prisms+regions for k in ('lo', 'hi')})
    if len(zs) < 2:
        raise GeometryUnavailable('No finite electrostatic solids')
    slabs = []; body_nodes = []; parents = []
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]; i = parents[i]
        return i
    for lo, hi in zip(zs, zs[1:]):
        z = (lo+hi)/2; groups = defaultdict(list)
        for p in prisms:
            if p['lo'] < z < p['hi']:
                groups[p['net']].append(p['geometry'])
        cells = []
        for net, gs in sorted(groups.items()):
            for polygon in _parts(unary_union(gs)):
                for other in cells:
                    if polygon.intersects(other['geometry']):
                        raise GeometryUnavailable('Touching/shorted distinct electrostatic conductors')
                node = len(parents); parents.append(node)
                cell = dict(net=net, geometry=polygon, node=node)
                cells.append(cell); body_nodes.append(cell)
        if slabs:
            for a in slabs[-1]['copper']:
                for b in cells:
                    if not a['geometry'].intersects(b['geometry']):
                        continue
                    area = a['geometry'].intersection(b['geometry']).area
                    if a['net'] != b['net']:
                        if area > 0:
                            raise GeometryUnavailable('Cross-layer electrostatic conductor short')
                    elif area > 0:
                        parents[find(b['node'])] = find(a['node'])
                    elif a['geometry'].distance(b['geometry']) == 0:
                        raise GeometryUnavailable('Zero-area inter-slab contact is not a qualified conductor')
        slabs.append(dict(lo=lo, hi=hi, copper=cells, materials=[]))
    roots = sorted({find(i) for i in range(len(parents))})
    ids = {root:'c'+str(i+1) for i, root in enumerate(roots)}
    bodies = {}
    for cell in body_nodes:
        cell['label'] = ids[find(cell['node'])]
        bodies[cell['label']] = dict(net=cell['net'], equipotential_assumption='ONE_CONNECTED_IDEAL_STATIC_BODY')
    for slab in slabs:
        z = (slab['lo']+slab['hi'])/2
        copper = unary_union([c['geometry'] for c in slab['copper']])
        for region in regions:
            if region['lo'] < z < region['hi']:
                g = region['geometry'].difference(copper)
                for other in slab['materials']:
                    if g.intersection(other['geometry']).area > 0:
                        raise GeometryUnavailable('Overlapping dielectric declarations')
                if not g.is_empty:
                    slab['materials'].append(dict(label=region['label'], geometry=g, epsilon=region['epsilon']))
    port_bodies = {}
    for port in data['ports']:
        ids = set()
        for layer in port['layers']:
            pads = [_geometry(o['geometry']) for o in data['objects']
                if o['kind'] == 'pad' and o.get('port_id') == port['id'] and o['layer'] == layer]
            pad = unary_union(pads)
            z = layers[layer]['z_mm']
            for slab in slabs:
                if slab['lo'] <= z <= slab['hi']:
                    ids.update(c['label'] for c in slab['copper'] if c['net'] == port['net'] and c['geometry'].intersection(pad).area > 0)
        port_bodies[port['id']] = dict(reference=port['reference'], pad=port['pad'], net=port['net'], body_ids=sorted(ids))
    return dict(slabs=slabs, bodies=bodies, port_bodies=port_bodies, dielectric_regions=dielectric_regions,
        approximation_records=approximation_records,
        approximations=['KiCad exported curve polygons plus declared 1 nm planar numerical precision.',
            'Finite straight prismatic copper foils; no etch taper or surface roughness.',
            'Finished hole polygon with nominal outward plating; barrel/pad union preserves void.',
            'Static perfect conductors. No losses, magnetic coupling, package or mask material.'])


def align_body_identities(approximation, reference):
    """A refined body must overlap exactly one original body, bidirectionally.

    This checks full 3D connectivity, not merely equal net/body counts. It also
    preserves floating-body matrix identity across GEOS component reorderings.
    """
    if [(s['lo'], s['hi']) for s in approximation['slabs']] != [(s['lo'], s['hi']) for s in reference['slabs']]:
        raise GeometryUnavailable('Approximation changes physical z partition')
    overlaps = defaultdict(set)
    for a_slab, r_slab in zip(approximation['slabs'], reference['slabs']):
        for a in a_slab['copper']:
            for r in r_slab['copper']:
                if a['net'] == r['net'] and a['geometry'].intersection(r['geometry']).area > 0:
                    overlaps[a['label']].add(r['label'])
    if set(overlaps) != set(approximation['bodies']) or any(len(ids) != 1 for ids in overlaps.values()):
        raise GeometryUnavailable('Approximation merges/creates/disconnects physical copper bodies')
    rename = {label:next(iter(ids)) for label, ids in overlaps.items()}
    if len(set(rename.values())) != len(rename) or set(rename.values()) != set(reference['bodies']):
        raise GeometryUnavailable('Approximation splits/removes physical copper bodies')
    for slab in approximation['slabs']:
        for c in slab['copper']:
            c['label'] = rename[c['label']]
    approximation['bodies'] = {rename[k]:v for k,v in approximation['bodies'].items()}
    for record in approximation['port_bodies'].values():
        record['body_ids'] = sorted(rename[label] for label in record['body_ids'])
    if approximation['port_bodies'] != reference['port_bodies']:
        raise GeometryUnavailable('Approximation changes physical pad/body contact coverage')


def _lines(g):
    if g.is_empty:
        return []
    if g.geom_type in {'LineString', 'LinearRing'}:
        return [g]
    if hasattr(g, 'geoms'):
        return [line for part in g.geoms for line in _lines(part)]
    return []


def surfaces(solid):
    """Yield outward-oriented planar patches and their actual adjacent material."""
    slabs = solid['slabs']
    air = dict(label='air', epsilon=1.)
    def cells(slab):
        return slab['copper']+slab['materials'] if slab else []
    for i in range(len(slabs)+1):
        lower = cells(slabs[i-1]) if i else []
        upper = cells(slabs[i]) if i < len(slabs) else []
        z = slabs[i]['lo'] if i < len(slabs) else slabs[-1]['hi']
        lower_union = unary_union([c['geometry'] for c in lower])
        upper_union = unary_union([c['geometry'] for c in upper])
        for a in lower:
            for b in upper:
                if a['label'] == b['label']:
                    continue
                g = a['geometry'].intersection(b['geometry'])
                if g.area > 0:
                    yield dict(a=a, b=b, geometry=g, z=z, normal=(0., 0., 1.))
            g = a['geometry'].difference(upper_union)
            if g.area > 0:
                yield dict(a=a, b=air, geometry=g, z=z, normal=(0., 0., 1.))
        for b in upper:
            g = b['geometry'].difference(lower_union)
            if g.area > 0:
                yield dict(a=b, b=air, geometry=g, z=z, normal=(0., 0., -1.))
    for slab in slabs:
        all_cells = cells(slab)
        for cell in all_cells:
            for polygon in _parts(cell['geometry']):
                polygon = orient(polygon, sign=1.)
                for ring in [polygon.exterior, *polygon.interiors]:
                    coords = list(ring.coords)
                    from shapely.geometry import LineString
                    for a, b in zip(coords, coords[1:]):
                        edge = LineString([a, b]); length = edge.length
                        if not length:
                            continue
                        normal = ((b[1]-a[1])/length, (a[0]-b[0])/length, 0.)
                        shared = []
                        for other in all_cells:
                            if other['label'] == cell['label']:
                                continue
                            intersection = edge.intersection(other['geometry'].boundary)
                            if intersection.length:
                                shared.append(intersection)
                                if cell['label'] < other['label']:
                                    yield dict(a=cell, b=other, lines=_lines(intersection),
                                        lo=slab['lo'], hi=slab['hi'], normal=normal)
                        remainder = edge.difference(unary_union(shared))
                        if remainder.length:
                            yield dict(a=cell, b=air, lines=_lines(remainder),
                                lo=slab['lo'], hi=slab['hi'], normal=normal)


def panelize(solid, max_edge_mm=1., max_panels=100000):
    positive(max_edge_mm, 'panel edge'); panels = []; integrals = defaultdict(lambda:dict(area_mm2=0., volume_mm3=0., normal_area=np.zeros(3)))
    def emit(vertices, patch):
        vertices = np.asarray(vertices, dtype=float); normal = np.asarray(patch['normal'])
        a, b = patch['a'], patch['b']
        av = np.cross(vertices[1]-vertices[0], vertices[2]-vertices[0])
        if np.dot(av, normal) < 0:
            vertices = vertices[::-1]
        area = sum(np.linalg.norm(np.cross(vertices[i]-vertices[0], vertices[i+1]-vertices[0]))/2 for i in range(1, len(vertices)-1))
        if area <= 1e-20:
            raise GeometryUnavailable('Degenerate electrostatic panel')
        if a['label'].startswith('c') and b['label'].startswith('c'):
            raise GeometryUnavailable('Unresolved touching conductors')
        conductor = a if a['label'].startswith('c') else b if b['label'].startswith('c') else None
        for region, n in ((a, normal), (b, -normal)):
            if region['label'] == 'air':
                continue
            row = integrals[region['label']]
            row['area_mm2'] += area
            row['normal_area'] += n*area
            row['volume_mm3'] += area*float(np.dot(vertices.mean(axis=0), n))/3
        if conductor:
            outside = b if conductor is a else a
            n = normal if conductor is a else -normal
            if conductor is b:
                vertices = vertices[::-1]
            group = ('C', conductor['label'], outside['epsilon'])
        else:
            if a['epsilon'] == b['epsilon']:
                return
            # One plane per interface group: this reference point lies on the
            # outperm side of every panel, including nonconvex board boundaries.
            offset = float(np.dot(normal, vertices[0]))
            plane = tuple(round(float(x), 10) for x in [*normal, offset])
            group = ('D', a['epsilon'], b['epsilon'], *plane)
        panels.append((group, vertices.tolist()))
        if len(panels) > max_panels:
            raise GeometryUnavailable('Electrostatic panel budget exceeded')
    for patch in surfaces(solid):
        if 'geometry' in patch:
            for polygon in _parts(patch['geometry']):
                triangulated = constrained_delaunay_triangles(polygon)
                if abs(sum(t.area for t in triangulated.geoms)-polygon.area) > max(1e-9, polygon.area*1e-10):
                    raise GeometryUnavailable('Electrostatic face triangulation loses area')
                queue = [np.array([(x, y, patch['z']) for x, y in list(t.exterior.coords)[:3]]) for t in triangulated.geoms]
                while queue:
                    triangle = queue.pop()
                    lengths = [np.linalg.norm(triangle[(i+1)%3]-triangle[i]) for i in range(3)]
                    i = int(np.argmax(lengths))
                    if lengths[i] <= max_edge_mm*(1+1e-12):
                        emit(triangle, patch)
                    else:
                        a, b, c = triangle[i], triangle[(i+1)%3], triangle[(i+2)%3]
                        mid = (a+b)/2
                        queue.extend([np.array([a, mid, c]), np.array([mid, b, c])])
                        if len(queue)+len(panels) > max_panels:
                            raise GeometryUnavailable('Electrostatic panel refinement budget exceeded')
        else:
            for line in patch['lines']:
                coords = list(line.coords)
                for a, b in zip(coords, coords[1:]):
                    a = np.array(a); b = np.array(b)
                    nx = max(1, math.ceil(np.linalg.norm(b-a)/max_edge_mm))
                    nz = max(1, math.ceil((patch['hi']-patch['lo'])/max_edge_mm))
                    for x in range(nx):
                        p = a+(b-a)*x/nx; q = a+(b-a)*(x+1)/nx
                        for k in range(nz):
                            z0 = patch['lo']+(patch['hi']-patch['lo'])*k/nz
                            z1 = patch['lo']+(patch['hi']-patch['lo'])*(k+1)/nz
                            emit([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], patch)
    volumes = defaultdict(float)
    for slab in solid['slabs']:
        for c in slab['copper']+slab['materials']:
            volumes[c['label']] += c['geometry'].area*(slab['hi']-slab['lo'])
    checks = {}
    for label, volume in volumes.items():
        row = integrals[label]; error = abs(row['volume_mm3']-volume)/volume
        residual = float(np.linalg.norm(row['normal_area']))/row['area_mm2']
        if error > 1e-6 or residual > 1e-8:
            raise GeometryUnavailable('Electrostatic surface closure/volume check failed: '+label)
        checks[label] = dict(area_mm2=row['area_mm2'], volume_mm3=volume,
            region_type='conductor' if label.startswith('c') else 'dielectric',
            signed_surface_volume_mm3=row['volume_mm3'], relative_volume_error=error, relative_normal_residual=residual)
    return panels, checks


def write_fastcap(panels, folder):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for group, vertices in panels:
        groups[group].append(vertices)
    conductors = sorted((g for g in groups if g[0] == 'C'), key=lambda g:(int(g[1][1:]), g[2]))
    dielectrics = sorted(g for g in groups if g[0] == 'D')
    lines = ['* Actual finite copper surfaces, coordinates in metres.']
    for idx, group in enumerate(conductors+dielectrics):
        name = 'surface-'+str(idx)+'.qui'
        source = ['0 Finite copper / dielectric planar patches, SI metres']
        for vertices in groups[group]:
            source.append(('T' if len(vertices) == 3 else 'Q')+' '+(group[1] if group[0] == 'C' else 'interface')+' '+
                ' '.join(format(x*1e-3, '.15g') for vertex in vertices for x in vertex))
        (folder/name).write_text('\n'.join(source)+'\n', encoding='ascii')
        if group[0] == 'C':
            # A single conductor-name namespace spans all conductor/medium files.
            lines.append(f'C {name} {group[2]:.15g} 0 0 0'+(' +' if idx < len(conductors)-1 else ''))
        else:
            _, inside, outside, nx, ny, nz, d = group
            reference = np.array([nx, ny, nz])*(d+.001)*1e-3
            lines.append(f'D {name} {outside:.15g} {inside:.15g} 0 0 0 '+' '.join(format(v, '.15g') for v in reference))
    (folder/'board.lst').write_text('\n'.join(lines)+'\n', encoding='ascii')
    return folder/'board.lst'


def audit_operator_residuals(stdout, body_count, tolerance):
    """Require one actual-operator residual per excited conductor column.

    An estimated Krylov residual or a symmetrized capacitance matrix cannot
    substitute for this check. It still audits the selected multipole operator,
    not an independent exact boundary-element operator or model qualification.
    """
    columns = []; rows = []; errors = []; current = None
    fields = ('estimated_l2', 'operator_l2', 'operator_linf', 'conductor_max_v',
              'dielectric_max_per_m', 'tolerance')
    for line in stdout.splitlines():
        match = re.search(r'^Starting on column (\d+)\s', line)
        if match:
            current = int(match[1]); columns.append(current)
        if not line.startswith('GMRES_CERTIFICATE '):
            continue
        values = dict(re.findall(r'(\w+)=([^\s]+)', line))
        try:
            row = dict(column=current, iterations=int(values['iterations']),
                       **{key:float(values[key]) for key in fields})
            if current is None or row['iterations'] < 0 or any(not math.isfinite(row[k]) or row[k] < 0 for k in fields):
                raise ValueError('Nonfinite, negative or unbound residual certificate')
            if not math.isclose(row['tolerance'], tolerance, rel_tol=1e-12, abs_tol=0):
                errors.append('Solver residual tolerance differs from declared command')
            limit = tolerance*(1+1e-8)
            if row['estimated_l2'] > limit or row['operator_l2'] > limit:
                errors.append('Actual or estimated operator residual exceeds tolerance')
            rounding = max(row['operator_l2'], 1e-30)*1e-10
            if (row['operator_linf'] > row['operator_l2']+rounding or
                max(row['conductor_max_v'], row['dielectric_max_per_m']) > row['operator_linf']+rounding):
                errors.append('Residual certificate norms are inconsistent')
            rows.append(row)
        except (KeyError, ValueError, OverflowError) as exc:
            errors.append('Malformed operator residual certificate: '+str(exc))
    expected = list(range(1, body_count+1))
    if columns != expected or [r['column'] for r in rows] != expected:
        errors.append('Missing, duplicate or reordered conductor residual certificates')
    return dict(passed=not errors, expected_columns=body_count, certificates=rows,
        errors=errors, tolerance=tolerance,
        scope='Actual residual of the selected right-preconditioned FastCap multipole operator; not independent exact-BEM or physical-model validation.')


def parse_matrix(stdout, bodies):
    raw = re.search(r'RAW CAPACITANCE MATRIX,\s*([^\n]*)\n(.*)', stdout, re.I|re.S)
    header = raw or re.search(r'CAPACITANCE MATRIX,\s*([^\n]*)\n(.*)', stdout, re.I|re.S)
    if not header:
        raise GeometryUnavailable('FastCap did not print a capacitance matrix')
    units = header[1].lower(); match = re.search(r'every unit is\s*([-+\deE.]+)', units)
    prefixes = dict(exa=1e18,peta=1e15,tera=1e12,giga=1e9,mega=1e6,kilo=1e3,
        milli=1e-3,micro=1e-6,nano=1e-9,pico=1e-12,femto=1e-15,atto=1e-18)
    if match:
        scale = float(match[1])
    elif units.strip() == 'farads':
        scale = 1.
    else:
        prefix = units.strip().removesuffix('farads')
        if prefix not in prefixes:
            raise GeometryUnavailable('Unknown capacitance-matrix scaling')
        scale = prefixes[prefix]
    rows = []; names = []; n = len(bodies)
    for line in header[2].splitlines():
        fields = line.split()
        if len(fields) != n+2 or not fields[1].isdigit():
            continue
        label = fields[0].split('%')[0]
        if label not in bodies:
            continue
        try:
            values = [float(x)*scale for x in fields[2:]]
        except ValueError:
            continue
        if int(fields[1]) != len(rows)+1 or label in names:
            raise GeometryUnavailable('FastCap matrix conductor order is ambiguous')
        names.append(label); rows.append(values)
    if len(rows) != n or set(names) != set(bodies):
        raise GeometryUnavailable('FastCap matrix body coverage differs from generated surfaces')
    matrix = np.asarray(rows)
    if not np.isfinite(matrix).all():
        raise GeometryUnavailable('Nonfinite electrostatic matrix')
    norm = float(np.linalg.norm(matrix)); symmetry = float(np.linalg.norm(matrix-matrix.T))/norm if norm else 0.
    eigen = np.linalg.eigvalsh((matrix+matrix.T)/2)
    diagonal = float(np.abs(np.diag(matrix)).max())
    off = matrix-np.diag(np.diag(matrix))
    checks = dict(raw_unsymmetrized_matrix_available=bool(raw), relative_reciprocity_error=symmetry if raw else None,
        positive_diagonal=bool(np.all(np.diag(matrix) > 0)), minimum_diagonal_f=float(np.diag(matrix).min()),
        minimum_symmetric_eigenvalue_f=float(eigen.min()),
        maximum_positive_offdiagonal_f=float(max(0., off.max())), minimum_row_sum_f=float(matrix.sum(axis=1).min()),
        criterion='reciprocity <= 1%; positive Maxwell diagonal, PSD and offdiagonal/row sums within 0.1% of maximum diagonal')
    checks['passed'] = bool(raw and checks['positive_diagonal'] and symmetry <= .01 and eigen.min() > 0 and off.max() <= diagonal*.001 and matrix.sum(axis=1).min() >= -diagonal*.001)
    return dict(body_order=names, maxwell_matrix_farads=matrix.tolist(), numerical_validity=checks,
        matrix_reference='Zero potential at infinity; row sums are capacitance to infinity, not PCB ground capacitors.')


def run_electrostatics(data, physical, directory, dielectric_regions=(), edge_sizes_mm=(2., 1., .5),
                       max_panels=100000, timeout_seconds=180, relative_tolerance=.03, solver='fastcap',
                       initial_curve_tolerance_mm=.005, expansion_order=4):
    """Run genuine panels/solver/refinement; never emits pcb-parasitics-v1."""
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=False)
    edges = [positive(v, 'mesh size') for v in edge_sizes_mm]
    if len(edges) < 3 or any(a <= b for a, b in zip(edges, edges[1:])):
        raise ValueError('At least three strictly decreasing panel sizes are required')
    if type(expansion_order) is not int or not 2 <= expansion_order <= 8:
        raise ValueError('Explicit FastCap multipole order must be an integer in [2, 8]')
    binary = shutil.which(solver)
    if not binary:
        raise GeometryUnavailable('Trusted FastCap executable is unavailable')
    result = dict(schema='pcb-electrostatic-diagnostic-v1', units='SI', status='BLOCKED',
        filled_board_sha256=data['filled_board_sha256'], implementation_sha256=digest(__file__),
        geometry_sha256=hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest(),
        physical_contract_sha256=hashlib.sha256(json.dumps(physical, sort_keys=True).encode()).hexdigest(),
        solver_binary_sha256=digest(binary), expansion_order=expansion_order, dielectric_regions=list(dielectric_regions), mesh_history=[], attempts=[],
        physical_model_qualified=False, distributed_spice_compatible=False,
        scope='Static equipotential connected copper bodies. Actual finite foil/barrel surfaces. No frequency-valid R/L, loss, mask or package effects; not an acceptance verdict.')
    try:
        original = build_solids(data, physical, dielectric_regions)
        result.update(bodies=original['bodies'], port_bodies=original['port_bodies'], approximations=original['approximations'],
            geometry_refinement='Curve Hausdorff tolerance scales with panel-edge refinement; full 3D body and physical-pad connectivity must match original unsimplified solids.')
        for edge in edges:
            work = directory/('edge-'+format(edge, '.9g')); work.mkdir()
            curve_tolerance = initial_curve_tolerance_mm*edge/edges[0]
            solid = build_solids(data, physical, dielectric_regions, curve_tolerance_mm=curve_tolerance)
            align_body_identities(solid, original)
            panels, checks = panelize(solid, edge, max_panels)
            write_fastcap(panels, work)
            attempt = dict(max_edge_mm=edge, curve_tolerance_mm=curve_tolerance, panel_count=len(panels),
                surface_integrals=checks, geometry_approximations=solid['approximation_records'], status='PREPARED')
            result['attempts'].append(attempt)
            (work/'geometry-summary.json').write_text(json.dumps(attempt, indent=2), encoding='utf-8')
            start = time.monotonic(); argv = [binary, '-o'+str(expansion_order), '-t1e-4', '-lboard.lst']
            timed_out = False
            with (work/'stdout.txt').open('wb') as stdout, (work/'stderr.txt').open('wb') as stderr:
                try:
                    proc = subprocess.run(argv, cwd=work, stdout=stdout, stderr=stderr, timeout=timeout_seconds)
                    code = proc.returncode
                except subprocess.TimeoutExpired:
                    timed_out = True; code = None
            command = dict(argv=argv, exit_code=code, timed_out=timed_out, elapsed_seconds=time.monotonic()-start)
            (work/'command.json').write_text(json.dumps(command, indent=2), encoding='utf-8')
            attempt.update(status='SOLVER_TIMEOUT' if timed_out else 'SOLVER_EXIT', command=command)
            stdout = (work/'stdout.txt').read_text(errors='replace')
            residuals = audit_operator_residuals(stdout, len(solid['bodies']), 1e-4)
            attempt['operator_residual_audit'] = residuals
            (work/'operator-residual-audit.json').write_text(json.dumps(residuals, indent=2), encoding='utf-8')
            if code != 0:
                raise GeometryUnavailable('FastCap timeout' if timed_out else 'FastCap solver failed: '+str(code))
            if not residuals['passed']:
                raise GeometryUnavailable('FastCap actual operator residual/column coverage audit failed')
            stderr = (work/'stderr.txt').read_text(errors='replace')
            if re.search(r'(?:not converg|nonconverg|failed to converg|\bnan\b|multiple panels)', stdout+'\n'+stderr, re.I):
                raise GeometryUnavailable('FastCap reported nonconvergence/invalid/duplicate panels')
            matrix = parse_matrix(stdout, solid['bodies'])
            row = dict(max_edge_mm=edge, curve_tolerance_mm=curve_tolerance,
                geometry_approximations=solid['approximation_records'],
                panel_count=len(panels), surface_integrals=checks, operator_residual_audit=residuals, **matrix)
            if result['mesh_history']:
                previous = result['mesh_history'][-1]
                if row['body_order'] != previous['body_order']:
                    raise GeometryUnavailable('Conductor order changed during refinement')
                current = np.asarray(row['maxwell_matrix_farads']); prior = np.asarray(previous['maxwell_matrix_farads'])
                # Weak couplings must not hide behind a large plane diagonal.
                floor = float(np.diag(current).max())*1e-6
                delta = abs(current-prior)/np.maximum(abs(current), floor)
                row['maximum_entry_relative_change'] = float(delta.max())
                row['frobenius_relative_change'] = float(np.linalg.norm(current-prior)/np.linalg.norm(current))
            result['mesh_history'].append(row)
            (work/'matrix.json').write_text(json.dumps(row, indent=2), encoding='utf-8')
        last = result['mesh_history'][-1]
        passed = all(r['numerical_validity']['passed'] for r in result['mesh_history']) and last['maximum_entry_relative_change'] <= relative_tolerance
        result['convergence'] = dict(passed=passed, entry_relative_tolerance=relative_tolerance,
            final_maximum_entry_relative_change=last['maximum_entry_relative_change'])
        result['status'] = 'MEASURED' if passed else 'BLOCKED'
        if not passed:
            result['reason'] = 'Panel-refinement or Maxwell-matrix numerical criterion not met'
    except GeometryUnavailable as exc:
        result['reason'] = str(exc)
    result['files'] = {p.relative_to(directory).as_posix():digest(p) for p in directory.rglob('*') if p.is_file() and p.name != 'result.json'}
    (directory/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False), encoding='utf-8')
    return result
