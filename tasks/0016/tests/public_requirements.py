"""Render task requirements without editorial or evaluator implementation notes."""


def instructions(spec):
    pcb = spec['pcb']
    minima = dict(pcb['rules'], **pcb.get('manufacturing', {}))
    fixed = ', '.join(pcb.get('fixed_components', [])) or 'none'
    mech = pcb['mechanical']
    labels = {
        'track_width_mm': 'track width', 'clearance_mm': 'copper clearance',
        'via_diameter_mm': 'via diameter', 'drill_mm': 'drill diameter',
        'annular_width_mm': 'annular ring', 'edge_clearance_mm': 'copper-to-edge clearance',
        'hole_clearance_mm': 'hole clearance', 'silk_clearance_mm': 'silkscreen clearance',
        'text_height_mm': 'text height', 'text_thickness_mm': 'text stroke',
    }
    fabrication = '; '.join(labels[key] + ' ' + format(minima[key], 'g')
                            for key in labels if key in minima)
    side_constraints = pcb.get('placement_constraints', {}).get('allowed_component_layers', {})
    sides = ['Permitted assembly sides: ' + '; '.join(
        ref + ' on ' + '/'.join(layers) for ref, layers in sorted(side_constraints.items())) + '.'] if side_constraints else []
    paragraphs = [
        '## Submission',
        'Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.',
        '## Acceptance',
        'All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.',
        'Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: ' + fixed + '.',
        *sides,
        'Minimum fabrication dimensions (mm): ' + fabrication + '. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.',
        'Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is ' + format(mech['clearance_mm'], 'g') + ' mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/' + mech['enclosure'] + '` and `/app/inputs/' + mech['assembly_space'] + '`.',
        'Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.',
        'The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.',
        'Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.',
        '## Electrical requirements',
        'The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies ' + str(len(spec['cases'])) + ' operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.',
        'Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.',
        'RV1 and RV2 must share the lid adjustment row: footprint Y coordinates within 0.15 mm and orientations 0 or 180 degrees within 0.5 degrees.',
        '## Routing quality',
        layout_instructions(pcb['layout_quality']),
        '## Routing limits',
        'For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.',
    ]
    return '\n\n'.join(paragraphs) + '\n'


def layout_instructions(policy):
    from pcb_layout_policy import instructions as render
    return render(policy)
