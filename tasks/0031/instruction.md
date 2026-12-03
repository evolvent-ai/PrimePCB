Complete the placement and routing of the two-layer KiCad board `/app/design.kicad_pcb`, the five-pulse waveshaper card of a modular synthesizer voice. The circuit is frozen in the board's pad nets and values: a TL072 (U1) turns a ±5 V sawtooth on `/IN` into a 0 to 1 V quantizer signal `/QSIG` against a −5.1 V Zener reference `/ZNEG`, and sets the LM3914 (U2, dot mode) upper ladder tap `/RHI` from `/CV` and `/MAN` through D3; the alternate LM3914 outputs drive five pulse branches summed into the comparator U3, pulses 2 to 5 through the panel push-buttons S2 to S5, and U3 drives `/OUT` through a ±5.5 V Zener clamp. Each TL3342 footprint has two pads numbered 1 and two numbered 2 that are not joined inside the footprint, so each same-numbered pair must be connected in copper. C3's positive lead is on `/VP` and C4's on `/0`, so both radial capacitors share the 0-degree orientation.

The board outline is the rectangle from KiCad (10, 10) to (100, 75) mm, 1.6 mm thick, copper on F.Cu and B.Cu. J1 (`/VP`, `/0`, `/VN`), J2 (`/IN`, `/0`), J3 (`/CV`, `/MAN`, `/0`) and J4 (`/OUT`, `/0`) are fixed on F.Cu at rotation 0 with pin 1 at (14, 14), (24, 14), (34, 14) and (94, 14) and pins running toward +KiCad Y; S2 to S5 are fixed on F.Cu at rotation 0 centred at (37, 69.5), (51, 69.5), (65, 69.5) and (79, 69.5). Every other component starts outside the outline and may be placed on either side.

Mechanical coordinates are millimetres with X = KiCad X, Y = −KiCad Y and Z = 0 on the top copper face (board from Z −1.6 to 0). The housing is the box (7, −78, −8) to (103, −7, 30) minus an open-topped cavity spanning X 8.5 to 101.5, Y −76.5 to −8.5 from its floor at Z −6.5 upward. A solid front-panel ledge fills X 8.5 to 101.5, Y −76.5 to −61 (KiCad Y 61 to 76.5) from Z 2.3 to 30, pierced only by a vertical 3.5 mm hole centred on each push-button. The permitted assembly space is the cavity from Z −6.5 to 27.5 minus the ledge. Plan-view bodies including leads, in footprint-local KiCad coordinates at rotation 0 (x extent, y extent, given as ±half-size when centred or as x0, y0, x1, y1; then body height h above the mounting face and total lead length d from the mounting face into the board), are: R_0805 ±1.0, ±0.6, 0.45; C_1206 ±1.6, ±0.8, 1.6; SOD-123 ±1.9, ±0.8, 1.26; SOT-23 ±1.25, ±1.5, 1.2; SOIC-8 ±3.0, ±2.45, 1.75; TL3342 ±3.2, ±2.6, 1.54; DIP-18 −0.127, −1.27, 7.747, 21.59, 3.68, leads 3.3; 6.3 mm radial electrolytic −1.9, −3.15, 4.4, 3.15, 6.3, leads 2.0; 1×2 and 1×3 headers −1.27, −1.27, 1.27, then 3.81 or 6.35 respectively, 8.54, pins 3.0. A top-side part spans Z −d to h. A bottom-side part is mirrored through the board, spanning Z −1.6 − h to d − 1.6; a bottom-side DIP-18, for example, spans Z −5.28 to 1.70.

Electrical acceptance simulates the circuit extracted from the finished board's pad nets and values at 25 °C, with the PCB R/L/C interconnect model. The `/IN` sawtooth ramps linearly from −5 to +5 V and resets instantly; quantities are taken over the tenth period, with averages and extrema excluding its first and last 0.2 %. Nominal is ±12 V, 100 Hz, `/CV` 0 V, `/MAN` 2.1 V, 100 kΩ from `/OUT` to `/0` and all buttons closed; each other condition changes one thing: ±11 V, ±13 V, 20 Hz, 200 Hz, 22 kΩ load, `/CV` 0.2 V, `/MAN` 2.3 V, or only the first n of S2 to S5 closed (n = 0 to 3). In every condition the run reaches the end of that period; `/OUT` swings 9.4 to 11.6 V peak to peak (from 8.9 V at 22 kΩ), averages −6 to +6 V, reads +4.4 to +5.9 V at the centre of pulse 1 and of each enabled pulse window set by the LM3914 alternate outputs and −5.9 to −4.4 V at the four gap centres and each disabled pulse, and its n-th upward 0 V crossing (n enabled pulses, linearly interpolated, counted after the first 1 % of the period) occurs before the period ends; `/ZNEG` averages −5.14 to −5.04 V; `/QSIG` reads 0.494 to 0.524 V at mid-period; `/N28`, `/N29`, `/N31` and `/N5` stay within −8 to +12.1 V (−7 to +11.1 V at ±11 V, −9 to +13.1 V at ±13 V); and `/RHI_RAW` and `/RHI` average within ±0.06 V and ±0.065 V of 1.413208 and 0.938564 V, or 1.409498 and 0.935053 V at ±11 V, 1.416359 and 0.941546 V at ±13 V, 1.348208 and 0.877161 V with `/CV` 0.2 V, and 1.335208 and 0.864909 V with `/MAN` 2.3 V, which also keeps the 3.9 kΩ feed from `/VP` within 0 to 6 mA. The LM3914 is modelled only for its settled outputs.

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
- J1: local minimum [-3.0, -8.08, 1.0] mm, size [6.0, 11.08, 20.0] mm.
- J2: local minimum [-3.0, -5.54, 1.0] mm, size [6.0, 8.54, 20.0] mm.
- J3: local minimum [-3.0, -8.08, 1.0] mm, size [6.0, 11.08, 20.0] mm.
- J4: local minimum [-3.0, -5.54, 1.0] mm, size [6.0, 8.54, 20.0] mm.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, J4, S2, S3, S4, S5.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 12 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
