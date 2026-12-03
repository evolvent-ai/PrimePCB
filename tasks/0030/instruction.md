Complete the placement and routing of the two-layer board in /app/design.kicad_pcb and save it in place. It is a discrete feedback JFET compressor for a Hammond 1590A enclosure, on a 30 x 62 mm outline with 5 mm corner radii: Q1 buffers the input, Q3 (MMDT2227) is the complementary feedback amplifier, D1 (BAT54S) rectifies its output into the gain-control envelope with RV1 setting attack and RV3 decay, RV2 sets a level reference buffered by Q2A, Q2B shunts the amplifier input, and RV4 is the output volume. J1 pin 1 is +8 to 10 V and pin 2 is return; J2 pin 1 is the input, pin 2 return and pin 3 the output. J1 and J2 are fixed; every other part starts outside the outline and must be placed on the board, rotated and on either side where the mechanical limits allow. You may reposition reference designators and add tracks, vias and copper zones; zones are allowed on /0 and /VP only.

Mechanical geometry uses KiCad x and y in plan, with Z = 0 on the top copper face, so the 1.6 mm board occupies Z -1.6 to 0. The housing's permitted assembly space is the box x 83.8 to 116.2, y 50.1 to 137.9, Z -6.6 to 20.4, minus four full-height 7 x 7 mm boss columns spanning x 85.25 to 92.25 and 107.75 to 114.75 by y 52.175 to 59.175 and 128.825 to 135.825, and minus the in-box parts of two side-wall Lumberg KLBM 3 jacks, given as x, y, Z boxes: the right jack housing 106.35 to 116.2, 74.0 to 88.75, 0.6 to 15.1, rear lug 94.25 to 106.35, 79.95 to 87.75, 4.19 to 10.01 and side lugs 108.739 to 112.001, 88.75 to 93.02, 5.6 to 8.6 and 108.345 to 114.25, 70.771 to 74.0, 5.6 to 8.6; the left jack housing 83.8 to 93.65, 83.0 to 97.75, 0.6 to 15.1, rear lug 93.65 to 105.75, 88.95 to 96.75, 5.69 to 11.51 and side lugs 87.999 to 91.261, 97.75 to 102.02, 7.1 to 10.1 and 85.75 to 91.655, 79.771 to 83.0, 7.1 to 10.1. Everything outside it is housing; Z 20.4 is the underside of the lid.

Component bodies are given in footprint-local KiCad coordinates at rotation 0 (Y down as in the editor) as the plan-view outline, height above the mounting face and the lead or pin solids below it: R_0805 x -1.0 to 1.0, y -0.6 to 0.6, 0.45 mm high; C_1206 x -1.6 to 1.6, y -0.8 to 0.8, 1.6 mm high; SOT-23 x -1.25 to 1.25, y -1.5 to 1.5, 1.2 mm high; SOT-363 x -1.05 to 1.05, y -1.0 to 1.0, 1.1 mm high; CP_Radial_D6.3mm a cylinder of 6.3 mm diameter centred at (1.25, 0), 6.3 mm high, with leads x -0.25 to 2.75, y -0.25 to 0.25 reaching 2.0 mm below; 1x2 and 1x3 headers x -1.27 to 1.27, y -1.27 to 3.81 and 6.35, 8.54 mm high, pins within 0.32 of each pin centre reaching 3.0 mm below; 3296W trimmer x -7.305 to 2.225, y -2.41 to 2.42, 11.05 mm high, leads x -5.335 to 0.255, y -0.255 to 0.255 reaching 6.02 mm below. These outlines include the leads seen from above. A part on the back side is mirrored, its body hangs below Z = -1.6 and its leads rise above Z = 0 by the lead depth minus 1.6 mm. The trimmers are adjusted with the lid removed; each RV access box listed below runs from the trimmer top to 0.35 mm below the lid and is the screwdriver path, so it must stay clear of the housing and of every other part by the access-volume clearance.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 14 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
