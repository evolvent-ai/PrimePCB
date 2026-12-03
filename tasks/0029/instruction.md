Complete the placement and routing of the two-layer board in /app/design.kicad_pcb and save the finished layout to the same file. The board is a discrete octave-up effect module that fits a Hammond 1590A enclosure. JFET Q1 (MMBFJ309LT1G) is a balanced phase splitter with equal 1 kΩ drain and source loads R1 and R4. The 1 µF couplings C4 and C5 drive the two bases of the matched dual NPN Q3 (DMMT5551), whose shared emitter resistor R13 and shared collector load R8 perform full-wave rectification, doubling the input frequency. A second DMMT5551, Q2, is an emitter follower with capacitive feedback through C3 into a common-emitter stage, and the output passes through C2 and the 100 kΩ volume trimmer RV1 to J2. J1 is the power connector (pin 1 is +8 to 10 V, pin 2 is return) and J2 carries the input on pin 1, return on pin 2 and output on pin 3. You may move parts other than J1, J2 and RV1, rotate them or put them on either side, reposition reference designators, add tracks and vias, and add copper zones on nets /0 and /VP only. Mechanical geometry uses KiCad x and y in plan, with Z = 0 on the top copper face, so the 1.6 mm board occupies Z from -1.6 to 0. The housing's permitted assembly space is the box x 83.8 to 116.2, y 53.6 to 141.4, Z -6.6 to 20.4, minus four full-height 7 x 7 mm boss columns spanning x 85.25 to 92.25 and 107.75 to 114.75 by y 55.675 to 62.675 and 132.325 to 139.325, and minus the in-box parts of two side-wall Lumberg KLBM 3 jacks, given as x, y, Z boxes: the right jack housing 106.35 to 116.2, 77.5 to 92.25, 0.6 to 15.1, rear lug 94.25 to 106.35, 83.45 to 91.25, 4.19 to 10.01 and side lugs 108.739 to 112.001, 92.25 to 96.52, 5.6 to 8.6 and 108.345 to 114.25, 74.271 to 77.5, 5.6 to 8.6; the left jack housing 83.8 to 93.65, 86.5 to 101.25, 0.6 to 15.1, rear lug 93.65 to 105.75, 92.45 to 100.25, 5.69 to 11.51 and side lugs 87.999 to 91.261, 101.25 to 105.52, 7.1 to 10.1 and 85.75 to 91.655, 83.271 to 86.5, 7.1 to 10.1. Everything outside it is housing. Component bodies are given in footprint-local KiCad coordinates at rotation 0 (Y down as in the editor) as the plan-view outline, height above the mounting face and the lead or pin solids below it: R_0805 rectangle x -1.0 to 1.0, y -0.6 to 0.6, 0.45 mm high; C_1206 x -1.6 to 1.6, y -0.8 to 0.8, 1.6 mm high; SOT-23 x -1.25 to 1.25, y -1.5 to 1.5, 1.2 mm high; SOT-23-6 x -1.4 to 1.4, y -1.45 to 1.45, 1.55 mm high; CP_Radial_D6.3mm cylinder of 6.3 mm diameter centred at (1.25, 0), 6.3 mm high, with leads x -0.25 to 2.75, y -0.25 to 0.25 reaching 2.0 mm below the mounting face; 1x2 and 1x3 headers x -1.27 to 1.27, y -1.27 to 3.81 and 6.35, 8.54 mm high, pins x and y within 0.32 of each pin centre reaching 3.0 mm below; 3296W trimmer x -7.305 to 2.225, y -2.41 to 2.42, 11.05 mm high, leads x -5.335 to 0.255, y -0.255 to 0.255 reaching 6.02 mm below. These outlines include the leads seen from above. A part on the back side is mirrored, its body hangs below Z = -1.6 and its leads rise above Z = 0 by the same lead depth minus 1.6 mm.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, RV1.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 10 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
