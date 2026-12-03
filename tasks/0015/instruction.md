Complete the placement and routing of `/app/design.kicad_pcb`, a very compact 25.0 × 20.6 mm two-layer (1.6 mm FR-4) board implementing a 10 MHz clock-conditioned pulse retimer: a 50-ohm-terminated, AC-coupled sine clock is sliced by an LMV7219 comparator with external positive feedback (U23); an independent LMV7219 (U20) slices a 0/1.8 V pulse against a divided, bypassed 0.75 V threshold; an SN74LVC1G175 flip-flop (U15) resamples the pulse on recovered-clock rising edges and drives SYNC_OUT through R73.

Allowed edits: move, rotate or flip to the back side any non-fixed footprint (all 21 parts other than J1/J2/J3), provided every mechanical, manufacturing and layout requirement below is still met; adjust the position and orientation of reference text for all components, including J1/J2/J3, subject to the native manufacturing requirements; add tracks and vias on all existing nets; copper zones are allowed only on `/0`. Keep the footprint position, orientation and side of J1/J2/J3 unchanged. Do not change footprints, values, pad nets, board outline, layer stack or 3D model declarations.

**Board and housing (mm; KiCad X/Y; housing Z measured from the PCB top surface, positive up).**
- Board outline: rectangle from (100.00, 100.00) to (125.00, 120.60) = **25.00 × 20.60 mm**, 1.6 mm thick. Frozen two-layer stackup (top to bottom, as declared in the board file): F.Mask LPI solder mask 0.010 mm (εr 3.3); F.Cu copper 0.035 mm; core dielectric FR4 1.510 mm (εr 4.5, loss tangent 0.02); B.Cu copper 0.035 mm; B.Mask LPI solder mask 0.010 mm (εr 3.3); silkscreen and paste on both sides; finish HAL lead-free; total 1.600 mm. Keep this stackup and the 1.6 mm board thickness unchanged. No mounting holes or board cutouts; preserve the eight existing 1.00 mm plated connector holes (three each for J1 and J2, two for J3). Additional via drills are permitted under the routing and manufacturing requirements.
- Fixed connectors, all on the front at 0°: J2 (1×3, 2.54 mm: RFIN, PULSE_IN, GND) pin 1 at (102.54, 102.00); J1 (1×3: VCC, GND, VBIAS) pin 1 at (102.54, 113.43); J3 (1×2: SYNC_OUT, GND) pin 1 at (122.46, 108.98). Pins continue in +Y at 2.54 mm pitch.
- Housing: open-top tray whose inner walls are 1.50 mm outside every board edge, inner floor at Z = −5.00, wall top at Z = +10.00, 1.20 mm walls and floor. Permitted assembly space: inner cavity inset by 0.50 mm on all sides and floor, up to Z = +22.00, minus the two housing features below.
- Housing support boss (solid, part of the tray, rising from the floor): X 106.00–121.50, Y 107.00–120.10, top at Z = −1.95, i.e. 0.35 mm below the PCB bottom surface (Z = −1.60). It supports the board under the U20/threshold area and leaves no room for back-mounted parts above it: any back-side part whose body overlaps this XY region, or comes within 0.30 mm of the boss in 3D, violates the housing clearance.
- Housing retention rib (solid, part of the tray, cantilevered from the inner wall on the +Y side): X 111.00–118.90, from the inner wall at Y = 122.10 back to Y = 114.30, Z = +1.00 to +10.00. Front-side parts under or beside it must keep 0.30 mm from it in 3D, so only parts no taller than 0.70 mm (the 0805 resistors) may lie under its footprint, and taller parts must stay at least 0.30 mm clear of its X/Y faces.
- Mating harness: J1 and J2 each take a Harwin M20-1060300 3-way 2.54 mm crimp housing and J3 a Harwin M20-1060200 2-way housing, with M20-1180042 contacts and 26 AWG PVC hook-up wire (1.35 mm maximum diameter). Each housing seats on its header's plastic base (Z = +2.54) and is at most 2.70 mm wide, 14.20 mm tall and extends up to 1.52 mm beyond the first and last pin centres; the wires leave its top vertically and are not bent below Z = +22.00. A service space for fingers or a flat extraction tool adds 1.65 mm on each long side and 1.48 mm at each end of the housing, down to Z = +1.00. The resulting access box per connector is 3.00 mm either side of the pin row, from 3.00 mm before pin 1 to 3.00 mm past the last pin, from Z = +1.00 to +21.00. Absolute: J2 X 99.54–105.54, Y 99.00–110.08; J1 X 99.54–105.54, Y 110.43–121.51; J3 X 119.46–125.46, Y 105.98–114.52.
- Clearance 0.30 mm (covers ±0.10 outline, ±0.10 placement, ±0.10 housing) between the housing and the board, every component and every access box, and between each access box and every component other than its own connector. Components may touch the board and each other but must not interpenetrate; access boxes must not penetrate the board. These rules are evaluated on the actual 3D bodies (leads and moulding as described below), not on a projected footprint: a front-mounted part's solid must stay at least 0.30 mm from every other connector's access box. Because the access boxes start at Z = +1.00, a part lying wholly under an access box needs a top at most 0.70 mm above the board (the 0805 resistors qualify; the capacitors and ICs do not); a taller part may still have low features, such as the outer ends of IC gull-wing leads, project under a box edge as long as every point of its solid keeps the 0.30 mm distance. Back-mounted parts hang below the board (bottom surface at Z = −1.60, body extending down by its height) and must still stay inside the permitted assembly space, keep 0.30 mm from the housing, and not interpenetrate other parts or the header pin tails (which protrude 3.00 mm below the mounting surface).

**Component bodies (front side, at 0°, X × Y including leads; height above the mounting surface). A back-mounted part has the same outline mirrored in Y.**
- 0805 resistors R45, R51, R53, R54, R55, R58, R61, R64, R68, R71, R73, R79: 2.00 × 1.20, 0.45 high, terminals along X.
- 0805 capacitors C55, C64, C67, C90, C91, C92: 2.00 × 1.25, 1.25 high.
- SOT-23-5 U20, U23: moulded body 1.70 × 2.90, gull-wing leads to 2.80 tip-to-tip in X; outline 2.80 × 2.90, 1.55 high.
- SOT-363 U15: moulded body 1.28 × 2.00, leads to 2.10 tip-to-tip in X; outline 2.10 × 2.00, 1.10 high.
- Headers J1/J2: plastic base 2.54 × 7.62 from 1.27 mm before pin 1 to 1.27 mm past pin 3, 2.54 high; J3 base 2.54 × 5.08. Square 0.64 mm pins rise to 8.54 above and 3.00 below the mounting surface.

**Routing.** Only `/0` may be poured. Sensitive nets `/RFIN`, `/CLOCK_IN`, `/CLOCK_REF`, `/CLOCK`, `/PULSE_IN` and `/THRESHOLD` use the published path, separation and reference-return limits in `/app/inputs/engineering-requirements.json`.

**Electrical operating range (27 °C).** The circuit formed by the board's pads, nets and values is assessed at representative operating points inside this range and must meet every requirement in the table at each of them: VCC 3.0–3.6 V; VBIAS 1.5 V from an external reference; a 10 MHz sine clock from a 50 Ω source at 0.20–0.50 V peak; PULSE_IN a single 0→1.8 V logic pulse 0.5–0.6 µs wide with fast (few-ns) edges, whose arrival is not synchronised to the recovered clock; SYNC_OUT loaded with 1 kΩ ∥ 10 pF. From power-up the flip-flop is in an undefined state with no forced reset; PULSE_IN is low from power-up until well after the recovered clock is running, and that low input, sampled on the first recovered-clock rising edges, must establish the low output before the pulse arrives. A transient simulation of the extracted circuit from power-up through 2 µs (covering start-up, the pulse and its end) must run to completion without convergence failure.

| Quantity (after the recovered clock has started) | Requirement |
|---|---|
| SYNC_OUT before the pulse and after it ends | −0.03 … +0.05 V |
| SYNC_OUT while the retimed pulse is high | 0.96·VCC … VCC+0.02 V |
| U15 D input (U20 output) while the pulse is high | 0.95·VCC … VCC+0.02 V |
| THRESHOLD node average | 0.72 … 0.78 V |
| U23 inverting input (CLOCK_IN) DC bias | 1.48 … 1.52 V |
| Recovered clock at U15 CLK: period (VCC/2 crossings) | 99 … 101 ns |
| Recovered clock high / low | 0.95·VCC … VCC+0.20 V / −0.15 … +0.15 V |
| U15 D rising to SYNC_OUT rising (VCC/2 crossings) | 15 … 90 ns, i.e. only after a recovered-clock rising edge |
| SYNC_OUT high duration (VCC/2 crossings) | input PULSE_IN width (50 % points) ±100 ns |
| Transient from power-up | completes the full 2 µs |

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 6 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
