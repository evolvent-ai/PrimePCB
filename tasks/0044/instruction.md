`/app/design.kicad_pcb` is a level-translation module between a 3.3 V controller I²C bus and a 5 V peripheral bus; its unfixed parts are parked outside the board. Place, route and finish it so it can be built and fitted into its housing. It holds a PCA9306 translator with a self-biased `/REFEN` node, an LTC4311 rise-time accelerator on the 5 V bus (enable `/ACCEN`), and three BSS138W translators for the E-stop, interrupt and sync sidebands; J1 is power, J2 the 3.3 V side, J3 the 5 V side, and the common return is `/0`.

Coordinates are KiCad board millimetres (X right, Y down). The outline is the rectangle (100, 100) to (135, 145), 1.6 mm FR-4, two copper layers, with non-plated 2.7 mm mounting holes at (103.5, 141.5) and (131.5, 141.5). The connectors are front-side 2.54 mm vertical pin headers: J2 pin 1 at (102.5, 104.0) and J3 pin 1 at (132.5, 104.0), pins every 2.54 mm in +Y; J1 pins 1 to 3 at X 112.96, 115.50 and 118.04, Y 141.5. Header plastic is 2.54 mm wide per pin and 2.54 mm tall, mating pins end 8.54 mm above the board top, and pin tails reach 3.0 mm below it.

For mechanical checks, the 3-D frame uses X = board X, Y = −(board Y), and Z = 0 at the board top. The closed housing cavity spans board X 98.5 to 136.5, Y 98.5 to 146.5; the lid top is at Z = +4.0. The lid's solid inner face is at Z = +1.0 except a pocket over X 112.0 to 124.0, Y 123.0 to 131.0 with ceiling Z = +2.5, a channel over X 109.0 to 127.0, Y 110.5 to 115.5 with ceiling Z = +1.8, and three connector slots, the only openings, permitted up to Z = +22.0: X 98.5 to 106.5, Y 100.0 to 120.7 (J2); X 128.5 to 136.5, same Y (J3); X 109.0 to 122.0, Y 137.5 to 146.5 (J1). Two solid 6.0 mm screw posts centred on the mounting holes hang down to Z = +0.6. A solid floor cover has its top at Z = −2.4, with pin-tail reliefs down to Z = −4.0 at X 101.0 to 104.0, Y 102.5 to 118.2 (J2); X 131.0 to 134.0, same Y (J3); X 111.5 to 119.5, Y 140.0 to 143.0 (J1). Housing clearances are 3-D distances. Body envelopes, X × Y × height at orientation 0 including leads: SSOP-8 (DCT) 4.12 × 3.02 × 1.20; SOT-363 and SOT-323 2.12 × 2.02 × 1.10; 1206 capacitor 3.22 × 1.62 × 1.60; 0603 resistor or link 1.62 × 0.82 × 0.45.

The circuit is simulated from your board's pad nets and values at 25 °C, including the interconnect R/L/C defined in the physical contract. J1.1 is 5.0 V (4.5 V and 5.5 V in low- and high-supply cases); J1.2 ramps from 0 V at 10 µs to 3.3 V at 20 µs (3.0 V and 3.6 V in those cases). Each bus line has 150 pF to ground on both sides (27 pF in a light-bus case, 160 pF in a 100 kHz standard-mode case). An open-drain master with 50 Ω pull-down runs a 400 kHz I²C transaction from the 3.3 V side (from the 5 V side in one case) to a DAC081C081 slave powered from the opposite rail; cases also cover a clock stretch, a code-changing second write and a wrong-address NACK. Each sideband line carries 100 pF and is pulled low by a 50 Ω open-drain source on the 3.3 V side from 30 to 40 µs and on the 5 V side from 65 to 75 µs. With V33 and V5 the applied rails, every case requires: at the end, all bus and sideband lines and `/ACCEN` within ±0.02 V of their rail; `/REFEN` 3.88 to 3.98 V (3.58 to 3.68 V at 4.5 V, 4.18 to 4.28 V at 5.5 V) with 4.5 to 6.5 µA through its bias resistor (3.5 to 5.5 µA, 5.5 to 7.5 µA); sampled SDA bits and acknowledges, including the NACK, on both sides at −0.05 to 0.40 V when low or 0.7 × rail to rail + 0.05 V when high; stretched SCL at −0.05 to 0.40 V on both sides; DAC output 0.625 × its supply ±0.015 V after the first write, 1.235 to 1.265 V after the second, and unchanged after the wrong address; SCL 30 %→70 % rise time on each side at most 300 ns (1 µs at 100 kHz); each asserted sideband at −0.05 to 0.40 V on both sides at 35 µs and 70 µs. From 25 µs on, bus lines, `/ACCEN` and `/REFEN` stay within −0.05 to 5.51 V, 3.3 V-side bus and sideband lines at most V33 + 0.05 V, and 5 V-side sideband lines at most V5 + 0.05 V; each supply current is −1 to 30 mA, each resistor or link dissipates at most 63 mW, each BSS138W stays within 200 mA drain current, 160 mW average power, |VGS| ≤ 20 V, |VDS| ≤ 50 V and 25 °C + 625 °C/W × average power ≤ 125 °C, and the bulk capacitors see at most 25 V.

Interconnect R/L/C is evaluated in the electrical tests. Resistor power, capacitor voltage and transistor stress are measured at each component's own physical pads. EMC and detailed thermal behaviour are outside the electrical model.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.3; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.5 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 9 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
