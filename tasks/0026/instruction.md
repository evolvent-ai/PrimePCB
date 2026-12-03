The two-layer board in `/app/design.kicad_pcb` is an edge-triggered JFET sample-and-hold module. The outline is 35 by 45 mm, from (51, 50) to (86, 95) in KiCad coordinates. Its nineteen footprints, values and pad nets are the authoritative circuit, but the movable parts are only parked and nothing is routed. Produce a placed, labelled and routed board that is manufacturable, fits its housing and keeps the circuit working. Power, input/clock and output enter through the fixed headers J1, J2 and J3; IC4 is a quad op-amp, Q3 the JFET hold switch and C11 the hold capacitor.

The board is judged by simulating the circuit extracted from its own values and pad nets with trusted device models. Operating conditions are symmetric supplies of +/-10.8 to +/-13.2 V, `/INPUT` from -4 to +4 V, `/CLOCK` pulses from 0 V to 4..8 V with 20 ns edges at 500 Hz..2 kHz and 100..300 us high time, an output load of at least 10 kOhm to return, and 27 C. Each rising clock edge must bring `/OUT` within 80 us to within +/-30 mV of Vin * RL / (RL + 180 Ohm); between samples `/OUT` moves at most 25 mV peak-to-peak, the falling edge does not sample, and without a clock it moves at most 30 mV peak-to-peak. From 80 us after each rising edge until the next, `/HOLD` stays within +/-25 mV of the sampled input. After the first 0.1 ms, `/BUFFER` follows `/INPUT` within +/-15 mV except during 20 us after an input change and 80 us after a rising edge. `/APERTURE` is active (VP - 4 V to VP + 0.2 V) within 80 us of every rising edge and otherwise inactive (VN to VN + 3.5 V): before the first edge after 0.1 ms, from 80 us after each edge until the next, and throughout operation without a clock. Op-amp input headroom is at least 4 V, the JFET gate-to-hold voltage stays within -24..+1 V, buffer-to-hold within +/-24 V, supply power is 5..350 mW and load current at most 1 mA.

Mechanical fit uses nominal solids. The board sits in an open-top tray whose cavity spans X 49..88 mm and Y 48..97 mm in board coordinates, with 1 mm walls rising to Z = +18 mm and the floor at Z = -5 mm (Z = 0 is the top copper surface, the board bottom is Z = -1.6 mm). The assembly space is X 49.5..87.5, Y 48.5..96.5 and Z -4.5..+27.5 mm. Each part's solid is a box in footprint-local KiCad coordinates at rotation 0 on the front side, Z measured from the mounting surface away from the board, rotating with the footprint and mirrored on the back: 0805 resistors X -1.00..+1.00, Y -0.60..+0.60, Z 0..0.45; 0805 capacitors X -1.00..+1.00, Y -0.625..+0.625, Z 0..1.25; SOT-23 X -1.25..+1.25, Y -1.50..+1.50, Z 0..1.20; TSSOP-14 X -3.20..+3.20, Y -2.50..+2.50, Z 0..1.00; DO-35 X -0.25..+7.87, Y -1.01..+1.01, Z -2.50..+2.51; 1x03 headers X -1.27..+1.27, Y -1.27..+6.35, Z -3.00..+8.54; the 1x02 header X -1.27..+1.27, Y -1.27..+3.81, Z -3.00..+8.54. A part's body envelope for silkscreen is the part of its box at Z >= 0 seen from above; the F.Fab drawings are not that envelope. J1 to J3 take crimp housings mated vertically along +Z, and their access boxes below cover housing, wire exit and finger space. A back-side part hangs below the board bottom by its solid height and must respect the assembly space and tray clearance, while through-hole leads passing up through the board still count against access boxes and other parts.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.3; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 13 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
