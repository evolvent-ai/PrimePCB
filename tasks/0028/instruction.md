This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

Electrical acceptance uses all published operating cases with the geometry-derived interconnect model described below.

Complete the placement and routing of the two-layer KiCad board `/app/design.kicad_pcb`, a programmable-bandwidth, capacitorless state-variable filter module. Two LM4250 programmable amplifiers (IC5 and IC6, DIP-8) form the two filter states, an LM13700 dual OTA (IC3, SOIC-16) provides resonance feedback and a current-controlled VCA, a CD4053 triple analog switch (IC9, SOIC-16) selects the LP, BP and FM paths, an OPA4134 (IC2, SOIC-14) conditions the cutoff, gain and resonance control voltages, and an OPA2134 (IC4, SOIC-8) forms the input mixer and the output transimpedance stage. Three SOT-23 transistors (Q1 to Q3) set the amplifier bias currents, and two Bourns 3296W trimmers (R1 and R2) set the second-input level and the output level. The board runs from an external regulated ±5 V supply on J1 (pin 1 COM net `/0`, pin 2 `/VN`, pin 3 `/VP`). J2 carries `/0`, the two audio inputs `/N35` and `/N38`, the cutoff, gain and resonance control inputs `/N42`, `/N21` and `/N2`, and the static select inputs `/SW2` (LP/BP mode) and `/SW0` (FM enable) on pins 1 to 8. J3 carries `/0`, the VCA output `/N47` and the bandpass and lowpass taps `/BP` and `/LP` on pins 1 to 4.

The board outline is the rectangle from KiCad (5, 5) to (75, 60) mm, 70 × 55 mm, 1.6 mm thick, with copper on F.Cu and B.Cu. J1 (1×3 header), J2 (1×8 header) and J3 (1×4 header) are fixed on F.Cu at rotation 0 with their pin-1 origins at KiCad (10, 9), (35, 9) and (70, 9) mm; each header extends in the +KiCad Y direction from pin 1. Every other component starts at an initial position outside the outline and must be placed on the board. You may move unfixed footprints and rotate them, relocate their reference text, and add tracks, vias and the permitted copper zones. Do not change component values, footprints, pad nets, the outline, the layer stackup, the 3D model declarations or the fixed connectors.

Mechanical coordinates are board-absolute millimetres with X equal to KiCad X, Y equal to minus KiCad Y and Z = 0 on the top copper face, so the board occupies Z from −1.6 to 0. The housing is an open-top shell whose solid occupies the box from (0, −65, −7.82) to (80, 0, 18) minus the inner cavity from (1.5, −63.5, −6.32) upward, with the cavity extending in X from 1.5 to 78.5 and in Y from −63.5 to −1.5. The permitted assembly space is the box from (1.5, −63.5, −6.32) to (78.5, −1.5, 27.5). Component body sizes in footprint-local KiCad coordinates at rotation 0 (x0, y0, x1, y1 of the plan-view body including leads, then top height above the mounting face and lead depth below it) are R_0805 −1.0, −0.6, 1.0, 0.6, height 0.45; C_0805 −1.0, −0.625, 1.0, 0.625, height 1.25; C_1206 −1.6, −0.8, 1.6, 0.8, height 1.6; SOT-23 −1.25, −1.5, 1.25, 1.5, height 1.2; SOIC-8 −3.0, −2.45, 3.0, 2.45, SOIC-14 −3.0, −4.35, 3.0, 4.35 and SOIC-16 −3.0, −4.95, 3.0, 4.95, each 1.75 high; DIP-8 −0.127, −0.825, 7.747, 8.445, height 3.68, leads 3.3 below the top face; 3296W trimmer −7.305, −2.41, 2.225, 2.42, height 11.05, leads 6.02 below the top face; 1×3, 1×4 and 1×8 headers −1.27, −1.27, 1.27 by 6.35, 8.89 and 19.05 respectively, height 8.54, pins 3.0 below the top face.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 17 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
