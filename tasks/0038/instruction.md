This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

The fixed circuit is evaluated using the 14 published electrical cases with the geometry-derived nominal interconnect model. The named copper requirements below assess layout and routing quality.

Complete the placement and routing of the two-layer KiCad board `/app/design.kicad_pcb`, which is the voltage-controlled LFO block of a modular synthesizer's modulation card turned into a small stand-alone module. The schematic is frozen and fully captured in the board's footprints, values and pad nets: Q1 and Q2 (BC857B) form the exponential converter, with RV1 (RATE) and the J2 CV input attenuated by RV2 (DEPTH) summing into the base node through R4, R5, R8 and R34, R13 feeding the shared emitters, and Q2's collector driving U1 pin 16 through R14. Inside the LM13700 the first OTA integrates into C3 around U2B, while U2A with R1 and R2 is a Schmitt comparator and R7 and R10 return the square wave to the OTA input. The triangle drives the Q4 and Q6 (BC847B) sine shaper through RV4 (SHAPE) and R19, R20 and R27, with R22, R23 and RV5 (BALANCE) in the tail, and U3B converts the collector currents into the sine output. The supply enters on J1, pin 1 at +12 V, pin 2 common and pin 3 at -12 V; C8 and C9, C10 and C11, C12 and C13 are the 100 nF pairs for U1, U2 and U3, and C6 and C7 are the 10 uF bulk capacitors. The following qualitative guidance adds no requirements beyond the mandatory numerical routing and exposure limits published below: keep Q1 and Q2 close together, keep `/IABC`, `/INTEGRATOR_MINUS`, `/EXP_BASE` and `/EXP_EMITTER` short, put each 100 nF capacitor near its IC supply pin, and keep comparator and output return currents away from the converter and C3.

The board outline, its four 3.2 mm mounting holes at (4, 4), (66, 4), (4, 56.5) and (66, 56.5), the two-layer 1.6 mm stackup and the 3D model declarations are already in place, and no copper has been drawn. J1, J2 and J3, the supply, CV and output connectors, and the four panel trimmers RV1 (RATE), RV2 (DEPTH), RV4 (SHAPE) and RV5 (BALANCE) are locked at their current poses. Every other component starts piled up unplaced and may be moved, rotated or turned over to the bottom side. The board is the rectangle from (0, 0) to (70, 60.5) mm with 1 mm corner radii, and copper may be used on F.Cu and B.Cu.

Mechanical coordinates are millimetres with X and Y exactly as in the board file, Y increasing downward, and Z = 0 on the top copper surface, so the board spans Z -1.6 to 0. The housing cavity spans X -1.0 to 71.0 and Y -1.0 to 61.5, with its lid underside at Z 14.0 and its floor at Z -6.82. A lid rib spans the full width over Y 31.0 to 37.0 with its underside at Z 2.2, a bottom support rib occupies the same band from the floor up to Z -2.0, and at each mounting hole a 7.0 mm diameter lid boss descends to Z 0.5 and a 7.0 mm diameter floor boss rises to Z -2.0. Every component body and every connector access volume must keep 0.3 mm from all of this material and stay inside the permitted assembly space, which is the cavity shrunk by 0.3 mm on every side: X -0.7 to 70.7, Y -0.7 to 61.2 and Z -6.52 to 13.7. Above J1, J2, J3 and the four trimmer adjusters the lid is open, and there the permitted space continues up to Z 25.5 over each access box, enlarged by 0.5 mm on every side.

The sizes below are conservative bounding limits in footprint-local coordinates, with X to the right, Y downward as in the board file, the part on the front side at rotation 0 and Z above the mounting surface, negative values being leads through the board. Every part's body and leads lie inside its limits, and the plan-view limits already include the 0.01 mm envelope margin. Fit and silkscreen spacing are judged against solid rectangular body envelopes that fill these plan limits, including the space between the leads of SOIC and SOT-23 parts, so no text may sit between those leads. 0805 resistors span X ±1.01, Y ±0.61 and Z 0 to 0.45; 0805 capacitors span X ±1.01, Y ±0.64 and Z 0 to 1.25; SOT-23 parts span X ±1.26, Y ±1.51 and Z 0 to 1.2; SOIC-8 parts span X ±3.01, Y ±2.46 and Z 0 to 1.75, and the SOIC-16 spans X ±3.01, Y ±4.96 and Z 0 to 1.75. C6 and C7 span X -1.91 to 4.41, Y ±3.16 and Z 0 to 6.3, with leads at both pads down to Z -2.0. The pin headers span X ±1.28 and Y -1.28 to 1.28 + 2.54(n - 1) for n pins, from Z -3.11 to 8.65. The 3296W trimmers span X -7.32 to 2.24 and Y ±2.43, from Z -6.02 to 11.05. A part placed on the bottom side is mirrored through the board, so its body hangs below Z -1.6 and its leads rise above the top surface by the same amounts.

Do not change the outline, the holes, the stackup, the footprints, the values or the pad nets, and do not add or remove components.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, RV1, RV2, RV4, RV5.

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
