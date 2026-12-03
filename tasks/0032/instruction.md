Complete the PCB layout for an envelope-controlled OTA auto-wah module. The board file `/app/design.kicad_pcb` already holds the final 1.6 mm two-layer board with its outline at x 100 to 165 and y 100 to 155 (KiCad coordinates, mm, +Y down), every footprint with its final value and package, and three panel parts locked in place: the power header J1 at (103, 108) with pin 1 for +V and pin 2 for ground, the audio header J2 at (103, 142) with pin 1 input, pin 2 output and pin 3 ground, and the 1 MΩ sensitivity trimmer RV1 at (160, 103.5). The other 38 parts are parked beside the board. Finish placement and routing and save the board in place.

A transistor input buffer with an active half-supply virtual ground feeds two paths. One is a precision op-amp rectifier with a 4.7 µF peak hold and the RV1 sensitivity control; a PNP stage turns its envelope voltage into the OTA bias current. The other is a resonant filter built from one LM13700 channel with an op-amp feedback section, followed by an AC-coupled output with a 22 kΩ bleeder. The second LM13700 channel has no signal function, but its pads 6 to 10, 12, 14 and 16 are on /0 and must be routed like any other pad; only its no-connect pads 2, 13 and 15 stay without copper.

Heights z are measured from the board top, so the board bottom is at z = -1.6. The housing cavity spans x 98.5 to 166.5 and y 98.5 to 156.5 and reaches down to z = -3.8, with a deeper pocket down to z = -6.5 over x 152 to 163, y 100.5 to 106.5 under RV1. The lid is at z = 4.2 except over a tall-component bay covering x 153 to 166.5 at full depth, where it rises to z = 12.0, and except for three lid openings whose space continues upward: x 99.5 to 106.5 with y 104.5 to 114.0 over J1 and y 138.5 to 150.5 over J2, both up to z = 21.5, and x 152.2 to 162.7 with y 100.5 to 106.5 over RV1, up to z = 25.5. Body heights above the mounting surface are 0.45 mm for 0805 resistors, 1.60 for 1206 capacitors, 1.20 for SOT-23, 1.26 for SOD-123, 1.75 for SOIC-8, 3.68 for DIP-16, 6.30 for the radial electrolytics, 8.54 for the pin headers and 11.05 for the 3296W trimmer. Through-hole leads reach 2.00 mm (electrolytics), 3.00 (headers), 3.30 (DIP-16) and 6.02 (trimmer) below the board top. The access box listed for RV1 below is its screwdriver volume.

Electrical behaviour is judged by simulating the circuit extracted from your board, so every pad must reach exactly its intended net. Transient runs last 3 s, and averages and peak-to-peak values are taken from 2.9333 s to 3 s unless a window is given. Unless stated otherwise the conditions are a 9 V supply, a 100 kΩ load, the trimmer wiper at 20 % of its travel and a 150 Hz sine of 0.2 V amplitude. In every transient run the virtual ground averages 4.55 to 5.0 V (3.95 to 4.40 V at 8 V supply, 5.15 to 5.60 V at 10 V), the output averages within ±5 mV with a peak-to-peak swing from 3 mV up to the supply voltage, the buffer output peak-to-peak is 0.93 to 1.02 times the input amplitude, the OTA bias pin averages 1.1 to 1.7 V, the OTA bias current averages 8 µA to 1 mA, the envelope averages between 0 V and the supply, the buffer output, filter output, envelope, OTA input, OTA output and bias pin stay between −0.01 V and the supply plus 0.01 V, and envelope ripple is at most 0.12 V peak to peak unless a lower limit is given. The envelope drop below the virtual ground is 0.9856 to 1.5556 V and the bias current rises 0.0365 to 0.2275 mA above its quiescent value (15.2 µA, or 13.2 µA at 8 V and 17.2 µA at 10 V supply) under the default conditions, at 8 V and 10 V supply, at 80 Hz, at 700 Hz and with a 10 kΩ load. At 0.4 V input the drop is 2.4212 to 2.9912 V and the rise 0.3420 to 0.5330 mA; at 0.05 V input with the wiper at 80 % they are 0.8789 to 1.4489 V and 0.0138 to 0.2048 mA. The drop is 0 to 0.26356 V at 0.02 V input and 0 to 0.1879 V at 0.05 V input with the wiper at 2 %, and in both the bias current stays within −3 to 4 µA of quiescent.

In a tone burst the 150 Hz input is 0.01 V amplitude before 1 s, 0.5 V from 1 s to 1.8 s and 0.01 V afterwards. The bias current averages 8 to 25 µA over 0.90 to 0.92 s and over 2.70 to 2.72 s and 0.07 to 1 mA over 1.72 to 1.74 s; the envelope averages over 0.90 to 0.92 s and over 2.70 to 2.72 s each exceed its 1.72 to 1.74 s average by at least 0.3 V; in the final window the drop is 0 to 0.19178 V, the bias current within −3 to 4 µA of quiescent and envelope ripple at most 0.03 V.

Small-signal gain is the output magnitude per 1 V AC drive at the input. At 8 V, 9 V and 10 V supply it is 6.0048 to 8.1240, 7.5064 to 10.1555 and 7.7238 to 10.4497 at 150 Hz, 0.8498 to 1.1496, 0.7324 to 0.9908 and 0.6447 to 0.8722 at 50 Hz, and 0.1804 to 0.2439, 0.1821 to 0.2463 and 0.1838 to 0.2486 at 1.5 kHz.

## Manufacturing and assembly requirements

Minimum copper clearance 0.2 mm; track width 0.2 mm;
via diameter 0.6 mm; drill 0.3 mm;
annular ring 0.15 mm; copper-to-edge clearance
0.25 mm; hole clearance 0.25 mm.
Silkscreen text height at least 0.8 mm and stroke at least
0.12 mm. Silkscreen spacing, measured from the printed
outline (stroke width included), applies separately to each kind of neighbour:
- other silkscreen on the same side (text, lines and footprint graphics):
  at least 0.15 mm;
- the board edge: at least 0.15 mm, and no silkscreen outside the outline;
- exposed copper (pad solder-mask openings): silkscreen must not overlap
  them; no further spacing is required.
Silkscreen lying over tracks, vias or zones covered by solder mask is allowed in
itself; such text must still meet the silkscreen, edge, exposed-copper and
component-body spacing rules. Keep pads inside the outline.

Keep the board, all component bodies and connector access volumes inside the
housing's assembly space, with at least 0.3 mm
clearance to the housing. Component bodies must not interpenetrate each other
or the PCB. Connector access volumes must not intersect the PCB and must keep
that same clearance from every component except their own connector.

Connector access boxes follow each footprint's placement and rotation. Local
coordinates are X right, Y opposite KiCad Y, Z above the mounting surface:
- J1: local minimum [-3, -5.54, 1] mm, size [6, 8.54, 20] mm.
- J2: local minimum [-3, -8.08, 1] mm, size [6, 11.08, 20] mm.
- RV1: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14] mm.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 14 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
