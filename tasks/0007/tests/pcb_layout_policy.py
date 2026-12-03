"""Mandatory routing geometry and DRC-certified simplification checks."""
import math
from spice import EvaluationError
from rule_registry import VERSION, load_rule_registry


def validate(pcb, root):
    load_rule_registry(pcb)
    try:
        policy=pcb['layout_quality']
        if set(policy)!={'version','placement','routing','references'} or policy['version']!=VERSION:
            raise ValueError('Invalid engineering layout policy')
        refs=set(pcb['mechanical']['components'])
        groups=policy['placement']['groups']
        if not isinstance(groups,list): raise ValueError('Placement groups must be a list')
        ids=set()
        for group in groups:
            if group['id'] in ids or not set(group['references'])<=refs or len(group['references'])<2:
                raise ValueError('Invalid placement group')
            if not group.get('purpose') or group['axis'] not in ('x','y'):
                raise ValueError('Placement needs documented engineering purpose')
            ids.add(group['id'])
        for name in ('axis_spread_mm','gap_spread_mm','angle_tolerance_deg'):
            value=policy['placement'][name]
            if type(value) not in (int,float) or not math.isfinite(value) or value<=0:
                raise ValueError('Invalid placement tolerance')
        route=policy['routing']
        for name,value in route.items():
            if isinstance(value,(int,float)) and (not math.isfinite(value) or value<=0):
                raise ValueError('Routing parameters must be positive finite numbers')
        for name in ('plane_nets','protected_nets'):
            if not isinstance(route[name],list) or len(route[name])!=len(set(route[name])):
                raise ValueError('Invalid role-exclusion list')
        if route.get('track_direction') != 'octilinear':
            raise ValueError('Unsupported track-direction policy')
        if route.get('angle_step_deg') != 45 or policy['placement'].get('angle_step_deg') != 90:
            raise ValueError('Unsupported track or component angle increment')
        if route.get('arcs') != 'allowed':
            raise ValueError('Arc tracks must be permitted')
        criteria={r['parameters'].get('criterion') for r in pcb['engineering']['rules'] if r['method']=='routing_witness'}
        if not {'routing_geometry','routing_redundancy','reference_readability','placement_consistency'} <= criteria:
            raise ValueError('Missing mandatory layout acceptance criterion')
        if 'reference_plane_cleanup' not in criteria or route.get('reference_plane_cleanup')!='copper_equivalent_refilled_witness':
            raise ValueError('Missing reference-plane cleanup criterion')
        labels=policy['references']
        if labels.get('angle_step_deg')!=90 or labels.get('distance_basis')!='pad_convex_hull':
            raise ValueError('Unsupported reference text geometry')
        for name in ('angle_tolerance_deg','max_distance_mm'):
            value=labels[name]
            if type(value) not in (int,float) or not math.isfinite(value) or value<=0:
                raise ValueError('Invalid reference readability tolerance')
        return policy
    except (KeyError,TypeError,ValueError) as exc:
        raise EvaluationError(f'Invalid layout contract: {exc}') from exc


def instructions(policy):
    return ('Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. '
            'Movable components must use 90-degree orientation increments; fixed poses remain unchanged. '
            'Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees '
            'of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. '
            'Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published '
            'electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. '
            'Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. '
            'Silkscreen must satisfy the published clearance and text dimensions.')
