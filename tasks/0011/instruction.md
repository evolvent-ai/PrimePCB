# Compact soft-power-switch board: placement and routing

Complete the soft-power switch. SW1/R1/C1/U2 clock U4 to enable Q30/Q31. Holding the button discharges C2 through R2 to clear the latch via U3; D1 recharges TIMER. Q1 permits remote OFF and Q2 reports PUSH. Preserve this circuit.

## Housing and placement

The 36 by 24 mm board spans (100,100) to (136,124), thickness 1.6 mm.
Diameter 2.2 mm holes at (103.5,103.5) and (132.5,120.5) have diameter
4.6 mm keepouts on both copper layers, excluding tracks, vias, pads, copper
pour and footprints. J1, J2, J3 and SW1 keep their original poses.
The lid underside is Z=2.5 mm, with connector windows and a diameter 3 mm
button opening over SW1. Below the board, assembly space only exists in the
pin-tail recesses under the three headers; all surface-mount parts stay on top.
Keep 0.3 mm clearance to the housing and other connectors' access envelopes.
The envelopes start at Z=1 and reach Z=21; only parts no taller than 0.7 mm
fit underneath. R0805 bodies are 0.45 mm high; capacitors (1.25 mm), SOT-23
parts, the diode and button are too tall. Keep TIMER compact and away from
OUT/PGATE, decouple the logic supplies locally, and keep J1–Q31–J2 short and wide.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, SW1.

Permitted assembly sides: C1 on F.Cu; C2 on F.Cu; C3 on F.Cu; C4 on F.Cu; C90 on F.Cu; C91 on F.Cu; D1 on F.Cu; Q1 on F.Cu; Q2 on F.Cu; Q30 on F.Cu; Q31 on F.Cu; R1 on F.Cu; R10 on F.Cu; R2 on F.Cu; R5 on F.Cu; R6 on F.Cu; R7 on F.Cu; R8 on F.Cu; R9 on F.Cu; R90 on F.Cu; U2 on F.Cu; U3 on F.Cu; U4 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 3 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
