You are finishing a small two-layer carrier board for a two-zone flood/water-leak monitor in KiCad 9. `/app/design.kicad_pcb` holds the final components, values and pad nets. A 30-pin MCU module (two 1×15 rows on 2.54 mm pitch, rows 25.4 mm apart) plugs into pin headers J3 and J2. J3 pins 1 and 2 supply +3.3V and GND. All other J2/J3 pins are unconnected except the two sensor outputs, J2 pin 8 and J3 pin 5. Three probe wires are clamped in J1, a 3-way 5.00 mm 45° screw terminal whose middle pin 2 is the common +3.3V probe. Pins 1 and 3 are the two sensing probes. Each probe drives an identical channel. Channel A: J1 pin 1 is the gate node `Net-(J1-Pin_1)` of Q1, a BS170-class N-MOSFET in TO-92L (pads 1 = drain, 2 = gate, 3 = source). R2 (10M) pulls that gate to GND and C1 (1nF) holds it. Q1's source is GND; its drain is pulled up to +3.3V by R1 (2k2) and drives J2 pin 8. Channel B does the same from J1 pin 3 through Q2, R4, C2 and R3, driving J3 pin 5. The eight channel parts start outside the outline. Place them inside it, rotating only within the mechanical limits, and route the board.

All coordinates are millimetres in KiCad board coordinates. Heights Z are measured upward from the top surface of the 1.6 mm board. The outline is the rectangle (138, 70)–(182, 146) with two 3.2 mm M3 mounting holes at (140, 122) and (180, 122). The fixed parts all sit at 0° with pin 1 at J3 (147.32, 78.74), J2 (172.72, 78.74) and J1 (155.0, 139.0). J1's wire entries face +Y, off the bottom edge. Frozen rule areas forbid tracks, vias, zones and footprints on both layers: X 143.5–176.5, Y 117–127 under the module's radio end, and a 3.0 mm radius circle around each hole for the standoff heads. Do not edit or remove them.

The housing cavity is the outline grown by 1.0 mm on every side, from Z −6.0 up to a lid at Z +10.0. The lid is raised to Z +16.3 only over the module rectangle X 143.5–176.5, Y 73–127 and over a terminal hood at X 142–178, Y 126–147. Two lid-screw bosses of radius 4.0 mm, centred at (141.5, 143.5) and (178.5, 143.5), hang from the lid down to Z +1.0. The bottom wall has a slot at X 151.5–168.5, Z 0–13 for the probe wires. Inside the module rectangle nothing may rise above Z 7.2, except within 1.6 mm of the header columns X 147.32 and X 172.72; under the module's own underside parts, X 149.5–170.5, Y 75–115, the limit is Z 2.0. J1 needs two clear volumes that every other component must stay at least 0.3 mm from. The first is a wire channel at X 152.5–167.5, Y 145.5–155.5, Z 0.5–12.5. The second is a screwdriver column at X 149.5–170.5, Y 131.5–145.5, Z 6.0–15.9.

Component bodies, in footprint-local KiCad coordinates relative to pad 1 at 0°, are as follows. The axial resistor spans X −0.4..10.56, Y −1.35..1.35, height 2.6. The disc capacitor spans X −0.25..5.25, Y −1.25..1.25, height 4.8. The TO-92L spans X −1.18..3.72, Y −2.45..1.45, height 10.5. The 1×15 header spans X −1.27..1.27, Y −1.27..36.83, height 8.54. The terminal block spans X −2.5..12.5, Y −6.79..6.5, height 13.04. Leads reach down to Z −4.5 at most.

The board is checked in ngspice on the netlist built from its values and pad nets, with a 3.3 V supply. Water on a channel is modelled as a resistance between its probe node and +3.3V, with the other probe left open. For each channel in turn, its output must read 3.2–3.31 V dry and −0.05–0.3 V with 100 kΩ of water. Meanwhile the other channel's output must stay at 3.2–3.31 V. After the water is removed, the output must rise through 1.65 V between 0.8 ms and 15 ms later. With 1 MΩ of water applied to both probes from the start, each output's average over 0.8–1.0 ms of the transient must be −0.05–1.2 V.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 3 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
