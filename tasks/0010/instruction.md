# Balanced line receiver with cascaded active low-pass: finish the 2-layer layout

Complete the 5 V balanced line receiver. The AC-coupled differential stage has gain about 4.7 and low-pass about 10 kHz; the second stage has gain about 4.7 and low-pass about 50 kHz. Both use U1 (OPA2344); R1/R2/C1/C2 generate VREF. Preserve this circuit.

## Housing and placement

The 34 by 24 mm board has diameter 2.2 mm holes at (3,2.8) and (31,21.2).
The diameter 5 mm keepouts around them reserve screw hardware on both layers:
no footprints, pads, tracks, vias or copper pour. The enclosure cavity extends
1 mm beyond each board edge and reaches Z=4.0 mm above the board top.
Keep 0.3 mm clearance to the housing. Below the board, the assembly space
only includes pin-tail pockets under J1/J2; all movable parts must stay on top.
The B.Cu input reference region X 0–17 mm across the board height forbids
tracks and vias; pads and copper pour there are allowed. Route its connections
on F.Cu. J1/J2 mating plug and vertical wire spaces start at Z=1, reach Z=26,
extend 3 mm each side of the pin row and 3 mm beyond its end pins, and pass
through lid openings. Keep other components 0.3 mm clear. R0805 (0.45 mm high)
can fit below; C0805 (1.25 mm) and SOIC-8 (1.75 mm) cannot.
Keep input legs short and symmetric, feedback close to U1, supply decoupling
close to supply pins, and output/supply returns away from the input pair.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2.

Permitted assembly sides: C1 on F.Cu; C10 on F.Cu; C2 on F.Cu; C3 on F.Cu; C4 on F.Cu; C5 on F.Cu; C6 on F.Cu; C7 on F.Cu; C8 on F.Cu; C9 on F.Cu; C90 on F.Cu; C91 on F.Cu; R1 on F.Cu; R10 on F.Cu; R2 on F.Cu; R3 on F.Cu; R4 on F.Cu; R5 on F.Cu; R6 on F.Cu; R7 on F.Cu; R8 on F.Cu; R9 on F.Cu; U1 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.3; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 5 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
