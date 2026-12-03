"""Nominal DC thin-sheet FEM on the union of actual filled copper polygons.

P1 triangles preserve polygon boundaries/holes. Global midpoint refinement is
conforming. Conductance is sigma*t; overlapping tracks/zones are counted once.
Layer contacts are retained as finite plated barrel resistors. This is a DC
model with explicit contact idealizations, not ampacity, thermal or RLC proof.
"""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import warnings

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import MatrixRankWarning, spsolve
from shapely import constrained_delaunay_triangles, intersects, polygons, set_precision, points as shapely_points, distance
from shapely.geometry import Point, shape
from shapely.ops import unary_union

from copper_graph import GeometryUnavailable


def positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError('Invalid positive DC parameter: '+name)
    return float(value)


def _parts(geometry):
    if geometry.is_empty:
        return []
    if geometry.geom_type == 'Polygon':
        return [geometry]
    if geometry.geom_type in {'MultiPolygon', 'GeometryCollection'}:
        return [p for g in geometry.geoms for p in _parts(g)]
    raise GeometryUnavailable('Non-area copper contact/domain')


def conditions(contract, layers):
    """Use explicit layer positions; never silently override a CAD stackup."""
    model = contract.get('dc_sheet_model', {})
    if model.get('schema') != 'pcb-dc-sheet-v1':
        raise GeometryUnavailable('DC sheet/contact conditions are not declared')
    if contract.get('existing_stackup') and model.get('stackup_basis') != 'EXPLICIT_CAD_STACKUP':
        raise GeometryUnavailable('Explicit CAD stackup needs an authored DC layer mapping')
    if model.get('contact_model') != 'uniform_surface_injection_equipotential_barrel_rings':
        raise GeometryUnavailable('Unsupported or missing contact model')
    if model.get('drill_interpretation') != 'cad_finished_hole_nominal_plating_outward':
        raise GeometryUnavailable('Finished-hole/plating convention must be declared')
    sigma = positive(model.get('conductivity_s_per_m'), 'conductivity')
    plating = positive(model.get('plating_thickness_mm'), 'plating')
    declared = model.get('layers', {})
    if set(layers) != set(declared):
        raise GeometryUnavailable('Incomplete DC copper layer stackup')
    for layer, row in declared.items():
        positive(row.get('thickness_mm'), layer+' thickness')
        if not isinstance(row.get('z_mm'), (int, float)) or not math.isfinite(row['z_mm']):
            raise ValueError('Missing finite layer position')
    if len({r['z_mm'] for r in declared.values()}) != len(declared):
        raise ValueError('Coincident DC copper layers')
    return model, sigma, plating, declared


def _domains(data, net, layer_conditions, plating, grid_mm):
    holes = data.get('drilled_holes')
    if holes is None and any(o['kind'] == 'via' for o in data['objects']):
        raise GeometryUnavailable('Drilled-hole geometry is required for finite barrels')
    holes = holes or []
    required_holes={o['via_id'] for o in data['objects'] if o['kind']=='via'}
    required_holes.update(p['id'] for p in data['ports'] if p.get('plated'))
    if not required_holes <= {h['id'] for h in holes}:
        raise GeometryUnavailable('Missing exported via/PTH drill geometry')
    hole_shapes = {h['id']: set_precision(shape(h['geometry']),grid_mm) for h in holes}
    if any(not g.is_valid or g.is_empty for g in hole_shapes.values()):
        raise ValueError('Invalid drilled-hole polygon')
    domains = {}; rings = []; barrels = []; approximations=[]
    copper = [o for o in data['objects'] if o['net'] == net]
    for layer in layer_conditions:
        g = unary_union([shape(o['geometry']) for o in copper if o['layer'] == layer])
        original_cut=unary_union([shape(h['geometry']) for h in holes if layer in h['layers']])
        original=g.difference(original_cut)
        cut = unary_union([hole_shapes[h['id']] for h in holes if layer in h['layers']])
        domain=set_precision(g,grid_mm).difference(cut)
        topology=lambda geom:(len(_parts(geom)),sum(len(p.interiors) for p in _parts(geom)))
        if topology(original)!=topology(domain):
            raise GeometryUnavailable('Declared DC precision changes copper component/hole topology')
        displacement=0. if original.is_empty else original.boundary.hausdorff_distance(domain.boundary)
        if displacement>2*grid_mm:
            raise GeometryUnavailable('DC polygon precision exceeds declared boundary displacement')
        approximations.append(dict(layer=layer,grid_mm=grid_mm,
            boundary_hausdorff_mm=displacement,symmetric_difference_area_mm2=original.symmetric_difference(domain).area,
            topology_before=topology(original),topology_after=topology(domain)))
        domains[layer] = domain
    for h in holes:
        if not h.get('plated') or h.get('net') != net:
            continue
        drill = h['drill_mm']
        if len(drill) != 2 or abs(drill[0]-drill[1]) > 1e-9:
            raise GeometryUnavailable('Slotted plated barrel needs its own cross-section/contact model')
        diameter = positive(drill[0], 'finished drill')
        # The CAD hole is the nominal finished void. Plating lies outside it.
        area_m2 = math.pi * (diameter*plating+plating**2) * 1e-6
        touched = []
        for layer in sorted(h['layers'], key=lambda l: layer_conditions[l]['z_mm']):
            domain = domains[layer]
            if domain.is_empty:
                continue
            ring = hole_shapes[h['id']].boundary
            # An entire ring must be on connected copper; no invented contact
            # across a broken annulus, antipad or unsupported partial land.
            contact_test=set_precision(domain,0).buffer(1e-8)
            if set_precision(ring,0).difference(contact_test).length > 1e-6:
                if ring.distance(domain) < 1e-7:
                    raise GeometryUnavailable('Partial barrel annulus contact requires a 3D contact model: '+json.dumps(dict(
                        id=h['id'],layer=layer,missing_ring_mm=set_precision(ring,0).difference(contact_test).length,total_ring_mm=ring.length)))
                continue
            key = (h['id'], layer)
            rings.append((key, ring)); touched.append((key, layer_conditions[layer]['z_mm']))
        if len(touched) < 2:
            continue
        for (a, za), (b, zb) in zip(touched, touched[1:]):
            barrels.append(dict(id=h['id'], a=a, b=b, area_m2=area_m2,
                                length_m=abs(zb-za)*1e-3))
    return domains, rings, barrels, approximations


def _electrode(data, selector, net, domains):
    """One physical contact at an explicit copper layer, with uniform injection."""
    matches = [p for p in data['ports'] if [p['reference'], p['pad']] == selector['pin']]
    # A unique real pin is stable under a UUID-only KiCad reserialization.
    # UUID is a discriminator only when the pin has repeated physical pads.
    if len(matches)>1 and selector.get('physical_port_id'):
        matches=[p for p in matches if p['id']==selector['physical_port_id']]
    if len(matches) != 1:
        raise GeometryUnavailable('DC electrode requires one explicit physical pad, including repeated-pin contacts')
    port = matches[0]; layer = selector['layer']
    if port['net'] != net or layer not in port['layers']:
        raise ValueError('DC electrode is not on nominated net/layer')
    parts = [shape(o['geometry']) for o in data['objects']
             if o['kind'] == 'pad' and o.get('port_id') == port['id'] and o['layer'] == layer]
    g = unary_union(parts).intersection(domains[layer])
    if g.is_empty or g.area <= 1e-12:
        raise GeometryUnavailable('Missing positive-area physical pad contact')
    return dict(id=port['id'], pin=selector['pin'], layer=layer, geometry=g)


def _initial_mesh(domains, max_triangles):
    points = []; triangles = []; triangle_layers = []; index = {}
    for layer, domain in domains.items():
        for polygon in _parts(domain):
            # Separate point-touching polygon components must not acquire a
            # conductive bridge by sharing a coordinate-only mesh node.
            component = len(index)
            mesh = constrained_delaunay_triangles(polygon)
            if abs(sum(t.area for t in mesh.geoms)-polygon.area) > max(1e-9, polygon.area*1e-10):
                raise GeometryUnavailable('Triangulation failed copper area conservation')
            for t in mesh.geoms:
                ids = []
                for x, y in list(t.exterior.coords)[:3]:
                    key = (layer, component, float(x), float(y))
                    if key not in index:
                        index[key] = len(points); points.append((x, y))
                    ids.append(index[key])
                triangles.append(ids); triangle_layers.append(layer)
                if len(triangles) > max_triangles:
                    raise GeometryUnavailable('DC triangle budget exceeded')
    if not triangles:
        raise GeometryUnavailable('Empty DC copper domain')
    return np.array(points), np.array(triangles, dtype=int), triangle_layers


def _refine(points, triangles, layers, max_triangles):
    if len(triangles)*4 > max_triangles:
        raise GeometryUnavailable('DC convergence refinement exceeds triangle budget')
    result = []; new_layers = []; nodes = points.tolist(); midpoints = {}
    def mid(a, b):
        key = tuple(sorted((int(a), int(b))))
        if key not in midpoints:
            midpoints[key] = len(nodes); nodes.append(((points[a]+points[b])/2).tolist())
        return midpoints[key]
    for (a, b, c), layer in zip(triangles, layers):
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        result.extend([(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)])
        new_layers.extend([layer]*4)
    return np.array(nodes), np.array(result, dtype=int), new_layers


def _solve(points, triangles, layers, rings, barrels, electrodes, sigma, layer_conditions, current, terminal_matrix=False):
    xy = points[triangles]
    edge_a = xy[:, 1]-xy[:, 0]; edge_b = xy[:, 2]-xy[:, 0]
    cross = edge_a[:, 0]*edge_b[:, 1]-edge_a[:, 1]*edge_b[:, 0]
    area = abs(cross)/2
    if np.any(area <= 1e-20):
        raise GeometryUnavailable('Degenerate copper triangle')
    gradients = np.stack((xy[:, [1, 2, 0], 1]-xy[:, [2, 0, 1], 1],
                          xy[:, [2, 0, 1], 0]-xy[:, [1, 2, 0], 0]), axis=2)/cross[:, None, None]
    thickness = np.array([layer_conditions[l]['thickness_mm']*1e-3 for l in layers])
    stiffness = sigma*thickness[:, None, None]*area[:, None, None]*np.einsum('tik,tjk->tij', gradients, gradients)
    parents = np.arange(len(points))
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]; i = int(parents[i])
        return i
    node_layers = defaultdict(set)
    for tri, layer in zip(triangles, layers):
        node_layers[layer].update(tri)
    ring_nodes = {}
    layer_node_arrays={layer:np.array(sorted(ids)) for layer,ids in node_layers.items()}
    for key, ring in rings:
        candidates=layer_node_arrays[key[1]];coordinates=points[candidates]
        x0,y0,x1,y1=ring.bounds
        nearby=(coordinates[:,0]>=x0-1e-8)&(coordinates[:,0]<=x1+1e-8)&(coordinates[:,1]>=y0-1e-8)&(coordinates[:,1]<=y1+1e-8)
        candidates=candidates[nearby]
        ids=candidates[distance(ring,shapely_points(points[candidates]))<1e-8].tolist()
        if len(ids) < 3:
            raise GeometryUnavailable('Barrel ring is not resolved by the copper mesh')
        ring_nodes[key] = ids[0]
        for i in ids[1:]:
            parents[find(i)] = find(ids[0])
    root_index = {}; remap = []
    for i in range(len(points)):
        root = find(i)
        if root not in root_index:
            root_index[root] = len(root_index)
        remap.append(root_index[root])
    remap = np.array(remap); mapped = remap[triangles]; n = len(root_index)
    rows = np.repeat(mapped, 3, axis=1).ravel()
    cols = np.tile(mapped, (1, 3)).ravel()
    vals = stiffness.ravel()
    rows = rows.tolist(); cols = cols.tolist(); vals = vals.tolist()
    links = []
    for barrel in barrels:
        a = int(remap[ring_nodes[barrel['a']]]); b = int(remap[ring_nodes[barrel['b']]])
        resistance = barrel['length_m']/(sigma*barrel['area_m2'])
        g = 1/resistance
        rows.extend([a, a, b, b]); cols.extend([a, b, a, b]); vals.extend([g, -g, -g, g])
        links.append(dict(barrel, node_a=a, node_b=b, resistance_ohm=resistance))
    matrix = coo_matrix((vals, (rows, cols)), shape=(n, n)).tocsr()
    weights = []
    tri_shapes = polygons(xy)
    for contact in electrodes:
        w = np.zeros(n)
        selected = np.flatnonzero(np.array([l == contact['layer'] for l in layers]) & intersects(tri_shapes, contact['geometry']))
        total_area = 0.
        for i in selected:
            overlap = tri_shapes[i].intersection(contact['geometry'])
            if overlap.area <= 0:
                continue
            centroid = np.array(overlap.centroid.coords[0])
            basis = gradients[i] @ (centroid-xy[i, 0]) + np.array([1., 0., 0.])
            np.add.at(w, mapped[i], overlap.area*basis)
            total_area += overlap.area
        if abs(total_area-contact['geometry'].area) > max(1e-9, contact['geometry'].area*1e-8):
            raise GeometryUnavailable('Contact integration is incomplete')
        if np.min(w) < -1e-10 or not np.isfinite(w).all():
            raise GeometryUnavailable('Invalid contact integration weights')
        weights.append(w/total_area)
    # Test contact supports separately: a source and sink injecting identical
    # currents into disconnected islands must not cancel into a false PASS.
    topology = matrix.copy(); topology.data = np.ones_like(topology.data)
    _, components = connected_components(topology, directed=False)
    support = [set(components[np.flatnonzero(w > 1e-12)]) for w in weights]
    if len(set.union(*support)) != 1:
        raise GeometryUnavailable('DC contacts are disconnected or span disconnected copper islands')
    active = np.flatnonzero(components == next(iter(support[0])))
    injection = current*(weights[0]-weights[1])
    if abs(injection.sum()) > abs(current)*1e-10:
        raise GeometryUnavailable('DC boundary violates current conservation')
    anchor = int(np.argmax(weights[1])); unknown = active[active != anchor]
    potential = np.zeros(n)
    submatrix=matrix[unknown][:,unknown]
    diagonal=submatrix.diagonal()
    if np.any(diagonal<=0):raise GeometryUnavailable('Nonpositive DC system diagonal')
    from scipy.sparse import diags
    scale=1/np.sqrt(diagonal)
    scaled=diags(scale)@submatrix@diags(scale)
    if terminal_matrix:
        from scipy.sparse.linalg import factorized
        factor=factorized(scaled.tocsc())
    def solve(rhs):return scale*(factor(scale*rhs) if terminal_matrix else spsolve(scaled,scale*rhs))
    def conservative_residual(v, applied=None):
        # Compute element currents from voltage differences, so a common
        # potential offset cannot pollute tiny/slender-element cancellation.
        local_v=v[mapped];local_v=local_v-local_v[:,[0]]
        grad=np.einsum('ti,tik->tk',local_v,gradients)
        currents=sigma*thickness[:,None]*area[:,None]*np.einsum('tik,tk->ti',gradients,grad)
        r=-(injection if applied is None else applied).copy();np.add.at(r,mapped.ravel(),currents.ravel())
        for link in links:
            amps=(v[link['node_a']]-v[link['node_b']])/link['resistance_ohm']
            r[link['node_a']]+=amps;r[link['node_b']]-=amps
        return r
    with warnings.catch_warnings():
        warnings.simplefilter('error', MatrixRankWarning)
        potential[unknown] = solve(injection[unknown])
        for _ in range(4):
            correction=conservative_residual(potential)
            if np.max(abs(correction))/abs(current)<1e-10:break
            potential[unknown]-=solve(correction[unknown])
    if not np.isfinite(potential).all():
        raise GeometryUnavailable('Nonfinite DC solution')
    residual = conservative_residual(potential)
    relative_residual = float(np.max(abs(residual))/abs(current))
    voltage = float((weights[0]-weights[1])@potential)
    resistance = voltage/current
    gradient = np.einsum('ti,tik->tk', potential[mapped]-potential[mapped][:,[0]], gradients)*1e3
    density = -sigma*gradient
    power = sigma*thickness*area*np.sum(gradient**2,axis=1)*1e-6
    barrel_witnesses = []
    for link in links:
        amps = (potential[link['node_a']]-potential[link['node_b']])/link['resistance_ohm']
        watts = amps**2*link['resistance_ohm']
        barrel_witnesses.append(dict(id=link['id'], layers=[link['a'][1], link['b'][1]],
            current_a=float(amps), current_density_a_per_mm2=float(abs(amps)/link['area_m2']*1e-6),
            resistance_ohm=link['resistance_ohm'], dissipation_w=float(watts)))
    dissipated = float(power.sum()+sum(b['dissipation_w'] for b in barrel_witnesses))
    supplied = current*voltage
    energy_residual = abs(dissipated-supplied)/max(abs(supplied), 1e-30)
    if resistance <= 0 or relative_residual > 1e-7 or energy_residual > 1e-7:
        raise GeometryUnavailable('DC numerical validation failed: '+json.dumps(dict(
            resistance_ohm=resistance,relative_kcl_residual=relative_residual,
            relative_energy_residual=energy_residual,min_triangle_area_mm2=float(area.min()),
            max_triangle_aspect_proxy=float(np.max(np.max(np.sum((xy[:, [1,2,0]]-xy)**2,axis=2),axis=1)/area)))))
    by_layer = {l: dict(area_mm2=float(area[np.array(layers) == l].sum()),
                        dissipation_w=float(power[np.array(layers) == l].sum())) for l in set(layers)}
    order = np.argsort(power)[::-1][:20]
    hot = [dict(layer=layers[i], triangle_xy_mm=xy[i].tolist(), area_mm2=float(area[i]),
                current_density_a_per_mm2=float(np.linalg.norm(density[i])*1e-6),
                dissipation_w=float(power[i]), fraction_of_total_dissipation=float(power[i]/dissipated)) for i in order]
    metrics = dict(nodes=len(points), reduced_nodes=n, triangles=len(triangles),
        active_nodes=len(active), isolated_nodes_excluded=n-len(active),
        resistance_ohm=float(resistance), voltage_drop_v=float(voltage), current_a=current,
        supplied_power_w=float(supplied), dissipated_power_w=dissipated,
        relative_kcl_residual=relative_residual, relative_energy_residual=energy_residual,
        layers=by_layer, barrels=barrel_witnesses, dissipation_witnesses=hot,
        peak_current_density_a_per_mm2=float(np.linalg.norm(density, axis=1).max()*1e-6),
        peak_density_scope='Mesh/corner/contact-sensitive witness; not an ampacity or temperature acceptance')
    if terminal_matrix:
        # Unit-current contact transfers share one factorization. Uniform
        # surface injection and average contact voltage use the same weights,
        # so reciprocity and passive energy remain directly checkable.
        reference=len(weights)-1
        z=np.zeros((reference,reference));worst_residual=0.
        for column in range(reference):
            applied=weights[column]-weights[reference]
            v=np.zeros(n);v[unknown]=solve(applied[unknown])
            for _ in range(4):
                residual=conservative_residual(v,applied)
                if np.max(abs(residual))<1e-10:break
                v[unknown]-=solve(residual[unknown])
            residual=float(np.max(abs(conservative_residual(v,applied))))
            worst_residual=max(worst_residual,residual)
            for row in range(reference):z[row,column]=(weights[row]-weights[reference])@v
        reciprocal_error=float(np.max(abs(z-z.T))/max(np.max(abs(z)),1e-30))
        z=(z+z.T)/2
        eigenvalues=np.linalg.eigvalsh(z)
        if worst_residual>1e-7 or reciprocal_error>1e-7 or eigenvalues[0]<=0:
            raise GeometryUnavailable('Nominal DC terminal matrix failed KCL, reciprocity or passivity')
        full_z=np.zeros((len(weights),len(weights)));full_z[:reference,:reference]=z
        diagonal=np.diag(full_z)
        pair_r=diagonal[:,None]+diagonal[None,:]-2*full_z
        conductance=np.zeros_like(full_z)
        conductance[:reference,:reference]=np.linalg.inv(z)
        conductance[:reference,reference]=-conductance[:reference,:reference].sum(axis=1)
        conductance[reference,:reference]=conductance[:reference,reference]
        conductance[reference,reference]=-conductance[reference,:reference].sum()
        metrics['terminal_dc_matrix']=dict(
            contacts=[dict(id=e['id'],pin=e['pin'],layer=e['layer']) for e in electrodes],
            reference_contact=reference,impedance_ohm=z.tolist(),
            pair_resistance_ohm=pair_r.tolist(),conductance_siemens=conductance.tolist(),
            minimum_impedance_eigenvalue_ohm=float(eigenvalues[0]),
            relative_reciprocity_error=reciprocal_error,max_relative_kcl_residual=worst_residual,
            scope='Nominal thin-sheet DC terminal relation; no AC, package or thermal qualification')
    field = dict(points_mm=points, triangles=triangles, triangle_layer=np.array(layers),
                 potential_v=potential[remap], current_density_a_per_m2=density, element_dissipation_w=power)
    return metrics, field


def solve_copper_dc(data, contract, net, source, sink, *, current_a=1., refinement_levels=3,
                    relative_tolerance=.02, max_triangles=120000, field_directory=None,adaptive_refinement=False):
    """Resistance/current witnesses. Nonconvergence is explicit, never acceptance."""
    current_a = positive(current_a, 'current')
    if not isinstance(refinement_levels, int) or not 2 <= refinement_levels <= 6:
        raise ValueError('At least two DC meshes are required')
    if not 0 < relative_tolerance < 1:
        raise ValueError('Invalid convergence tolerance')
    model, sigma, plating, layer_conditions = conditions(contract, data['layers'])
    grid_mm=positive(model.get('geometry_precision_mm',1e-6),'geometry precision')
    if grid_mm>1e-6:raise ValueError('DC geometry precision may not exceed 1 nm')
    domains, rings, barrels, approximations = _domains(data, net, layer_conditions, plating, grid_mm)
    electrodes = [_electrode(data, p, net, domains) for p in (source, sink)]
    if electrodes[0]['id'] == electrodes[1]['id']:
        raise ValueError('DC electrodes must be distinct physical contacts')
    points, triangles, layers = _initial_mesh(domains, max_triangles)
    history = []; artifacts = []; finest = None; stopped=None
    for level in range(refinement_levels):
        if level:
            try:points, triangles, layers = _refine(points, triangles, layers, max_triangles)
            except GeometryUnavailable as exc:
                stopped=str(exc);break
        metrics, field = _solve(points, triangles, layers, rings, barrels, electrodes, sigma, layer_conditions, current_a)
        metrics['refinement'] = level; history.append(metrics); finest = metrics
        if field_directory is not None:
            directory = Path(field_directory); directory.mkdir(parents=True, exist_ok=True)
            path = directory/f'mesh-{level}.npz'; np.savez_compressed(path, **field)
            artifacts.append(dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        if adaptive_refinement and len(history)>=3:
            error=abs(history[-1]['resistance_ohm']-history[-2]['resistance_ohm'])/history[-1]['resistance_ohm']
            if error<=relative_tolerance:break
    error = abs(history[-1]['resistance_ohm']-history[-2]['resistance_ohm'])/history[-1]['resistance_ohm'] if len(history)>=2 else None
    return dict(schema='pcb-dc-sheet-result-v1', net=net,
        geometry_sha256=hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        conditions_sha256=hashlib.sha256(json.dumps(contract, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        contact_model=model['contact_model'], electrodes=[dict(id=e['id'], pin=e['pin'], layer=e['layer'],
            contact_area_mm2=e['geometry'].area, contact_wkt=e['geometry'].wkt) for e in electrodes],
        geometry_approximations=approximations,mesh_history=history, measurements=finest, field_artifacts=artifacts,
        convergence=dict(status='PASS' if error is not None and error <= relative_tolerance and not stopped else 'BLOCKED',
                         metric='successive_mesh_effective_resistance', relative_change=error,
                         tolerance=relative_tolerance,stopped_reason=stopped,local_current_density_qualified=False),
        model_qualification='NOMINAL_DC_CONTACT_APPROXIMATION_NOT_PCB_QUALIFIED',
        scope='Thin-sheet DC current allocation on actual same-net copper including finite barrels. '
              'Uniform pad surface injection; equipotential barrel rings. No package/3D spreading, thermal, AC, inductance or capacitance claim.')


def solve_copper_dc_contacts(data, contract, net, selectors, *, max_triangles=120000):
    """Two-mesh nominal contact matrix on the union of submitted copper."""
    if not 2<=len(selectors)<=64:raise ValueError('Invalid contact count')
    model,sigma,plating,layer_conditions=conditions(contract,data['layers'])
    grid_mm=positive(model.get('geometry_precision_mm',1e-6),'geometry precision')
    domains,rings,barrels,approximations=_domains(data,net,layer_conditions,plating,grid_mm)
    electrodes=[_electrode(data,p,net,domains) for p in selectors]
    if len({p['id'] for p in electrodes})!=len(electrodes):raise ValueError('Repeated DC terminal')
    points,triangles,layers=_initial_mesh(domains,max_triangles)
    history=[]
    for level in range(2):
        if level:points,triangles,layers=_refine(points,triangles,layers,max_triangles)
        metrics,_=_solve(points,triangles,layers,rings,barrels,electrodes,sigma,layer_conditions,1.,terminal_matrix=True)
        history.append(metrics)
    return dict(schema='pcb-dc-contact-matrix-v1',net=net,measurements=history[-1],
        previous_terminal_dc_matrix=history[0]['terminal_dc_matrix'],
        geometry_sha256=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        conditions_sha256=hashlib.sha256(json.dumps(contract,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        geometry_approximations=approximations)
