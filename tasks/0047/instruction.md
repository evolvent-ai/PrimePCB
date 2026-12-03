You are finishing the main board of a spring-reverb tank driver card for a guitar pedal in KiCad 9. The unfinished two-layer board is `/app/design.kicad_pcb`. A 9 V battery feeds a 2N3905 high-side switch (Q1) that turns on when the input plug's ring contact grounds R2, a MAX1044 (U1) inverts the switched rail to −9 V, one TL072 (U2) buffers the input and drives the reverb tank through trimmer RV2, and a second TL072 (U3) amplifies the tank return and mixes wet and dry signals. The jacks, tank leads, level pots, true-bypass footswitch and LED are off-board and reach the board through the fixed pin headers J1, J2, J3, J4, D1, RV1, RV3 and S1. Every other component starts in a staging area outside the outline; place each one inside the outline and route the board.

Coordinates are millimetres in KiCad board coordinates; heights Z are measured upward from the top surface of the 1.6 mm board. The outline is the rectangle (0, 0)–(85, 55) with Ø3.2 mm mounting holes at (4, 4), (81, 4), (4, 51) and (81, 51). The housing cavity extends 1.5 mm beyond every board edge, from Z = −6.0 to the lid at Z = +16.0. Above each mounting hole a screw head and driver occupy a Ø8.0 mm vertical column from Z = 0.35 to the lid. The footswitch and battery tray fill the whole cavity from Z = +6.0 upward, except over these open rectangles (X range × Y range), where the cavity reaches the lid: −1.5–23 × 8.5–14.5, −1.5–18 × 14.5–32, −1.5–6 × 32–37, 22–43 × −1.5–6, 27.5–38 × 6–21, 62–86.5 × 10–26.5, 79–86.5 × 26.5–29 and 18–42 × 49–56.5. Every component body, including its leads, must stay at least 0.3 mm away from the housing, the screw columns and the tray. RV2 is adjusted from above: a 3.0 × 3.0 mm vertical column centred on its adjustment screw, from Z = 8.3 to Z = 15.6, must keep 0.3 mm from every other component and from the housing. Each wiring header receives a crimp housing whose envelope is 5.1 mm wide, centred on the pin row, extends 1.27 mm past the end pins and spans Z = 2.6 to 15.5; it must keep 0.3 mm from every other component. The fixed headers are vertical 2.54 mm pin headers with pin 1 at J1 1×3 (3, 12), J2 1×2 (3, 23), D1 1×2 (3, 32), J3 1×2 (82, 12), J4 1×2 (82, 24), all at 0°, and RV1 1×3 (24, 3), RV3 1×3 (36, 3), S1 1×9 (20, 52), all at 90°.

Component bodies (rectangular blocks) in footprint-local coordinates (relative to pad 1, unrotated, KiCad axes) are: vertical DIN0207 resistor X −1.25..2.84, Y −1.25..1.25, height 9.5; 7.0 × 2.0 box film capacitor X −1.0..6.0, Y −1.0..1.0, height 10.0, and the 7.0 × 2.5 version Y −1.25..1.25, height 10.0; 5 mm radial electrolytic X −1.5..3.5, Y −2.5..2.5, height 5.0; 3 mm ceramic disc X −0.25..2.75, Y −1.0..1.0, height 3.1; DIP-8 X −0.13..7.75, Y −0.83..8.45, height 3.68; TO-92 X −1.15..3.69, Y −2.42..1.33, height 7.3; Bourns 3266W trimmer X −5.90..0.82, Y −0.98..3.52, height 8.26, adjustment screw axis at (−0.405, 2.25); pin headers X −1.27..1.27, from Y −1.27 to 1.27 past the last pin, height 8.54. Through-hole leads reach down to Z = −4.9 at most.

The board is checked with ngspice on the netlist formed by its component values and pad nets at 1 kHz, with the effect engaged, both off-board level pots at full, a 1.5 kΩ load from J3 pin 1 to ground, and J4 pin 1 tied to ground through 200 Ω except in the wet-gain case, where an ideal voltage source drives it directly. The dry gain must be 3.13–3.47 with a 0.1 V peak input at +BATT = 9 V, the tank-drive gain at J3 20.3–24.9, the wet gain from the J4 voltage to the output 146–178 with the dry input grounded, and the tank-drive swing at J3 at least 8.0 Vpp with +BATT = 7.5 V and a 0.2 V peak input.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, J4, D1, RV1, RV3, S1.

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
