This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

The fixed circuit is evaluated using the 20 published electrical cases with the geometry-derived nominal interconnect model. The named copper requirements below assess layout and routing quality.

Complete the PCB layout for an 85 × 95 mm two-layer dual current-mode VCA. `/app/design.kicad_pcb` holds the frozen circuit: all 69 footprints with values, pad nets and 3D models, the outline, holes and stackup. The six trimmers and three headers are at their panel positions; the other 60 parts are parked outside the outline, with no copper yet. Place and route a finished, manufacturable board and save it back to `/app/design.kicad_pcb`.

The circuit has a precision reference, in which an LT1021-5 makes +5 V and a TL072 inverter derives −5 V; the spare TL072 half is wired as a grounded follower. Each of the two channels has an inverting input stage, a 30 kΩ voltage-to-current resistor into one SSI2164 audio cell, a transimpedance output stage, a LEVEL trimmer and a 1 kΩ build-out resistor. A second SSI2164 cell per channel sits in an inverse-feedback loop: an integrator sums the MANUAL trimmer current from +5 V, the DEPTH-attenuated CV A, CV B and a 10 MΩ bleed from −5 V, and its output drives the control pins of both cells, so the audio gain follows the feedback-current ratio raised to the power 10k/14.7k. J7 brings −12 V, common and +12 V; two 10 µF electrolytics, 100 nF decoupling and a BAT54 clamp complete the supply. J1 and J2 are the channel 1 and channel 2 jacks.

Board coordinates are KiCad millimetres. The outline is the rectangle from (10, 10) to (95, 105), with Ø 3.2 mm holes at (14, 14), (91, 14), (14, 101) and (91, 101). RV1, RV2, RV5, RV6, RV4 and RV3 sit on the top side at Y 17 and X 25, 35, 45, 60, 70 and 80, rotated 90°. J1, J7 and J2 sit on the top side at Y 100, rotated 90°, with pin 1 at X 22, 50 and 73. Do not change any of these, the outline, the holes or the stackup.

Housing coordinates use X = KiCad X, Y = −KiCad Y and Z = 0 at the board top; the board occupies Z −1.6 to 0. The housing walls have their inner faces at KiCad X 9 and 96 and KiCad Y 9 and 106 and run from the floor at Z −6.82 to the 2 mm lid, whose underside is at Z 14.0. Every access volume listed below passes through its own rectangular lid opening, which is that volume's plan outline grown 0.5 mm on every side. Between KiCad Y 27 and 84 a shield plate hangs from the lid with its underside at Z 1.0 everywhere except a window from KiCad X 48 to 57, and the floor rises to Z −2.0 everywhere except a pocket from KiCad X 38 to 67. At each mounting hole a Ø 7 mm boss rises from the floor to Z −2.0 and a coaxial Ø 7 mm post descends from the lid to Z 0.4. The permitted assembly space is the wall interior inset 0.3 mm from Z −6.32 to 13.7, plus each lid opening inset 0.3 mm from Z 13.7 to 27.5. Local body boxes in millimetres (X × Y, then Z range, before placement) are: SOIC-16 6.0 × 9.9, 0 to 1.75; SOIC-8 6.0 × 4.9, 0 to 1.75; SOT-23 2.5 × 3.0, 0 to 1.2; 0805 resistor 2.0 × 1.2, 0 to 0.45; 0805 capacitor 2.0 × 1.25, 0 to 1.25; the 10 µF electrolytic from X −3.34 to 4.45 and Y ±4.03, −2.0 to 6.3; the 3296W trimmer from X −7.305 to 2.225 and Y −2.42 to 2.41, −6.02 to 11.05; the 1×5 header X ±1.27 and Y −11.43 to 1.27, and the 1×3 header Y −6.35 to 1.27, both −3.0 to 8.54. Bottom-side parts are mirrored about local X and then rotated.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J7, RV1, RV2, RV3, RV4, RV5, RV6.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 20 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
