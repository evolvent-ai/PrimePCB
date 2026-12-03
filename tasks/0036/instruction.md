This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

The fixed circuit is evaluated using the 15 published electrical cases with the geometry-derived nominal interconnect model. The named copper requirements below assess layout and routing quality.

Your starting board is `/app/design.kicad_pcb`. It already contains the two-layer stackup, the design rules and all 46 footprints with their nets assigned. Six parts are already in their final positions; the other 40 are parked outside the outline, and nothing is routed. Please place and route the board to a manufacturable, fully connected layout and save it back to `/app/design.kicad_pcb`.

The fixed parts must not be moved, rotated, flipped or deleted. J1 is the power header at the upper left edge (pin 1 VP, pin 2 0 V, pin 3 VN). J2 is the signal header at the lower left edge (pin 1 IN, pin 2 0 V, pin 3 CV, pin 4 OUT). J5 is the 2×4 HP/LP mode header under a lid opening so the two shunts can be changed; LP uses shunts 1-2 and 7-8 and HP uses 3-4 and 5-6. RV1, RV2 and RV90 are the three Bourns 3296W trimmers on the bottom edge under the lid adjustment holes: RV1 is CV depth, RV2 is center frequency and RV90 is the manual resonance divider.

Mechanical coordinates are CAD X = KiCad x, CAD Y = −(KiCad y), Z = 0 at the board top; the 1.6 mm board's bottom is Z −1.6. The frozen board outline is the rectangle (10, 10) to (85, 80) with two slots from y 45.4 to 48.6, one from the left edge to x 56 and one from the right edge from x 59, so the upper and lower halves are joined only by a 3 mm neck from x 56 to 59. The free assembly space, given in KiCad x/y, is the main cavity minus the solid bracket and the partition walls, plus the relief and the lid openings below; everything else inside the housing's outer box (x 7.5 to 87.5, y 7.5 to 82.5, Z −8.6 to 14.3) is solid housing. The lid occupies Z 12.3 to 14.3.

| Region | x (mm) | y (mm) | Z (mm) |
|---|---|---|---|
| Main cavity | 9.5 to 85.5 | 9.5 to 80.5 | −4.2 to 12.3 |
| Solid bracket (excluded) | 22.0 to 85.5 | 9.5 to 19.0 | 4.0 to 12.3 |
| Partition walls (excluded) | 9.5 to 55.5 and 59.5 to 85.5 | 45.8 to 48.2 | −4.2 to 12.3 |
| Trimmer-lead relief | 9.5 to 85.5 | 71.0 to 80.5 | −6.6 to −4.2 |
| J1 opening | 10.0 to 17.0 | 10.5 to 22.6 | 12.3 to 30.0 |
| J2 opening | 10.0 to 17.0 | 56.5 to 71.1 | 12.3 to 30.0 |
| J5 opening | 19.0 to 27.6 | 30.9 to 44.6 | 12.3 to 30.0 |
| RV1 opening | 32.955 to 36.955 | 74.64 to 78.64 | 12.3 to 30.0 |
| RV2 opening | 48.955 to 52.955 | 74.64 to 78.64 | 12.3 to 30.0 |
| RV90 opening | 64.955 to 68.955 | 74.64 to 78.64 | 12.3 to 30.0 |

Keep the board, every component body including its leads, and every access box at least 0.3 mm from the housing. Bodies may touch but must not interpenetrate each other or the board. So under the bracket shelf a top-side body may be at most 3.7 mm tall, and a bottom-side part must end above Z −3.9 (−6.3 inside the relief).

Component solids are given in each footprint's KiCad frame (x right, y down, origin at the anchor, 0°, top side; rotated with the footprint, local y mirrored on B.Cu), with heights above the mounting side.

| Part (references) | Anchor | x (mm) | y (mm) | Body Z | Leads below the board |
|---|---|---|---|---|---|
| SOIC-16 (U1) | centre | −3.0 to 3.0 | −4.95 to 4.95 | 0 to 1.75 | — |
| SOIC-8 (U2) | centre | −3.0 to 3.0 | −2.45 to 2.45 | 0 to 1.75 | — |
| SOT-23 (Q1, Q2) | centre | −1.25 to 1.25 | −1.5 to 1.5 | 0 to 1.2 | — |
| SOD-123 (D1–D6) | centre | −1.9 to 1.9 | −0.8 to 0.8 | 0 to 1.26 | — |
| 0805 resistor | centre | −1.0 to 1.0 | −0.6 to 0.6 | 0 to 0.45 | — |
| 0805 capacitor | centre | −1.0 to 1.0 | −0.625 to 0.625 | 0 to 1.25 | — |
| Film capacitor (C3) | pad 1 | −1.0 to 6.0 | −1.75 to 1.75 | 0.1 to 10.0 | two leads at x 0 and 5.0 (r 0.35), to Z −1.9 |
| 1×3 header (J1) | pad 1 | −1.27 to 1.27 | −1.27 to 6.35 | plastic 0 to 2.54, pins to 8.54 | x −0.32 to 0.32, y −0.32 to 5.40, to Z −3.0 |
| 1×4 header (J2) | pad 1 | −1.27 to 1.27 | −1.27 to 8.89 | plastic 0 to 2.54, pins to 8.54 | y −0.32 to 7.94, to Z −3.0 |
| 2×4 header (J5) | pad 1 | −1.27 to 3.81 | −1.27 to 8.89 | plastic 0 to 2.54, pins to 8.54 | x −0.32 to 2.86, y −0.32 to 7.94, to Z −3.0 |
| 3296W trimmer (RV1, RV2, RV90) | pad 1 | −7.305 to 2.225 | −2.41 to 2.42 | 0.38 to 10.03, screw to 11.05 | pins x 0, −2.54, −5.08, r 0.255, to Z −6.02 |

Lead depths are measured from the board top. Silkscreen-to-body distances use these plan outlines. The access boxes are listed under "Manufacturing and assembly requirements". Each trimmer's box is a 3 × 3 mm column centred on its adjustment screw from Z 11.05 up to Z 30; the screw centre is offset from pad 1 by (+0.955, +1.14) mm in KiCad coordinates. No other body may come within 0.3 mm of any access box.

All component values, packages and pin-to-net assignments are frozen. Several pins are tied together only by the copper you add: each OTA output and its own buffer input on the LM13700, and the paired pins of the mode header. Every one of these needs a real copper connection, and the finished board must leave no unconnected item. The six diodes form two opposite three-junction strings, and each diode's cathode must stay on the net given by its pad.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J5, RV1, RV2, RV90.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 15 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
