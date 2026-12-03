This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

The fixed circuit is evaluated using the 26 published electrical cases with the geometry-derived nominal interconnect model. The named copper requirements below assess layout and routing quality.

Complete the placement and routing of the two-layer board in `/app/design.kicad_pcb` and save it in place. The board is a complete four-transistor capacitive-feedback limiter for a guitar pedal, and its pad nets already define the circuit. J1 brings in the supply (pin 1 is +8 to 10 V, pin 2 is return) and J2 is the signal harness (pin 1 input, pin 2 return, pin 3 output). J1 is fixed at (83.0, 26.0) and J2 at (17.0, 54.0), both at 0 degrees on the front.

Q1 is the input stage, fed through R1 and C1, with collector load R4, emitter resistor R5 and collector-base capacitor C2. C3 couples it to the DRIVE trimmer RV1, whose wiper feeds C4 and R7 into Q2. Q2 and Q3 are the two clipping stages: Q2 has collector load R10, emitter resistor R11 and collector-base capacitor C6, and its collector feeds C5 into the antiparallel diode pair D1/D2 that returns to its base; Q3 likewise has R14, R15, C9 and the feedback branch C8 with D3/D4. C7 and R12 couple Q2 to Q3. Q3's collector drives the low-pass branch R16/C11 and the high-pass branch C10/R17, which the TONE trimmer RV2 blends; C12 couples its wiper into the recovery stage Q4, which has collector load R20 and emitter resistor R21. C13 couples Q4 to the VOLUME trimmer RV3, whose wiper is the output. C90 and the electrolytic C91 (pad 1 positive) decouple the supply.

Every unfixed component starts outside the board outline and must be placed on the board. SMD parts may go on either side wherever the mechanical limits allow. You may reposition reference designators and add tracks, vias and copper zones on the plane nets listed below.

Coordinates are KiCad board millimetres, and Z = 0 is the top copper face, so the 1.6 mm board occupies Z −1.6 to 0. The board outline is the rectangle x 12 to 88, y 12 to 64 (76 by 52 mm). The housing cavity is the box x 8.5 to 91.5, y 8.5 to 81.5, Z −6.6 to 14.0; its walls, its floor and its lid (Z 14.0 to 15.5) are housing material. Four further housing bodies hang from the lid, each spanning Z 2.4 to 14.0: the input jack at x 74.0 to 91.5, y 36.0 to 50.0; the output jack at x 8.5 to 26.0, y 36.0 to 50.0; the DC jack at x 76.0 to 91.5, y 8.5 to 22.0; and the footswitch at x 36.0 to 62.0, y 54.0 to 76.0. The lid has three 3.6 × 3.6 mm square holes centred at y 18.0 and x 26.0, 46.0 and 66.0, open up to Z 20.0. RV1, RV2 and RV3 must each sit under a different hole, with the screwdriver access box listed below for that trimmer rising through its hole.

Component bodies, in footprint-local KiCad coordinates at rotation 0 (Y down), with height above the mounting face and lead depth below it, are: R_0805 x ±1.0, y ±0.6, 0.45 mm high; C_0805 x ±1.0, y ±0.625, 1.25 mm high; SOD-123F x ±1.75, y ±0.8, 1.1 mm high; SOT-23 x ±1.25, y ±1.5, 1.2 mm high; CP_Radial_D6.3mm x −3.34 to 4.45, y ±4.03, 6.3 mm high, leads 2.0 mm below; 1x2 header x ±1.27, y −1.27 to 3.81, and 1x3 header x ±1.27, y −1.27 to 6.35, both 8.54 mm high with pins 3.0 mm below; 3296W trimmer x −7.305 to 2.225, y −2.41 to 2.42, 11.05 mm high, leads 6.02 mm below. A part on the back side is mirrored and its body hangs below Z −1.6. Every body, lead and access volume must stay at least 0.3 mm from the housing.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 26 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
