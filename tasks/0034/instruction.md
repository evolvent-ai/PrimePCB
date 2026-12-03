Complete the placement and routing of the two-layer KiCad board `/app/design.kicad_pcb`, a multiple diode-ladder wavefolder module (input summer, sixteen-diode ladder, transimpedance and fold-summing stages, output buffer). Its circuit is frozen in the board's pad nets and values; the virtual-ground nets `/SUM`, `/COREI` and `/FOLDSUM` are the sensitive nodes.

The board outline is the rectangle from KiCad (10, 10) to (90, 85) mm, 1.6 mm thick, copper on F.Cu and B.Cu. J1 (power) and J2 (signal) are fixed on F.Cu at rotation 0 with pin 1 at (14, 16) and (14, 70); the Bourns 3296W trimmers RV5, RV6 and RV90 are fixed on F.Cu at rotation 0 with pin 1 at (36, 79), (56, 79) and (76, 79), under the lid's adjustment openings. Every other component starts outside the outline and may be placed on either side.

Mechanical coordinates are millimetres with X = KiCad X, Y = −KiCad Y and Z = 0 on the top copper face (board from Z −1.6 to 0). The housing is the box (7, −88, −10) to (93, −7, 16) minus a cavity spanning X 8.5 to 91.5 and Y −86.5 to −8.5 from its floor at Z −3.9 up to the lid underside at Z 12.8. Under each trimmer the floor has a pocket down to Z −7.0 covering that trimmer's plan-view body grown by 0.5 mm, and the lid is pierced over each trimmer and over each J1/J2 access box by an opening equal to that box's plan view grown by 0.5 mm. The permitted assembly space is the cavity from Z −3.6 to 12.5, plus each pocket region shrunk to the trimmer body grown by 0.2 mm from Z −6.5, plus the columns above the trimmer bodies (grown 0.2 mm) and above the J1/J2 access boxes up to Z 26. A solid shelf hangs from the lid down to Z 3.0 over X 19 to 68 and Y −74 to −27 (KiCad Y 27 to 74), so the permitted space beneath it ends at Z 2.7. Each trimmer's adjustment volume is its plan-view body from Z 11.15 to 25.15 and must be treated like a connector access box. Plan-view bodies including leads, in footprint-local KiCad coordinates at rotation 0 (x0, y0, x1, y1, or ±half sizes when centred; then height h above the mounting face and lead depth d into the board), are: R_0805 ±1.0, ±0.6, 0.45; C_0805 ±1.0, ±0.625, 1.25; SOD-123 ±1.9, ±0.8, 1.26; DIP-8 −0.127, −0.825, 7.747, 8.445, 3.68, leads 3.3; 6.3 mm radial electrolytic −1.9, −3.15, 4.4, 3.15, 6.3, leads 2.0; 3296W −7.305, −2.42, 2.225, 2.42, 11.05, leads 6.02; 1×3 and 1×4 headers −1.27, −1.27, 1.27, then 6.35 or 8.89, 8.54, pins 3.0. A top-side part spans Z −d to h; a bottom-side part is mirrored through the board and spans Z −1.6 − h to d − 1.6.

Electrical behaviour is simulated at 25 °C from the board's pad nets and values. RV5 and RV6 are 100 kΩ potentiometers set by the fraction of track from pin 1 to the wiper; RV90 is used as a rheostat between pin 1 and pins 2/3. Nominal is ±12 V, `/IN` a 5 V-peak 100 Hz sine, `/CV` 0 V, RV5 at 0, RV6 at 0.5, RV90 at 17 kΩ and 100 kΩ from `/OUT` to `/0`; each other condition changes one thing: ±11.5 V, ±12.5 V, 500 Hz, 1 kHz, 0.1, 1, 3 or 8 V peak, 10 kΩ load, RV5 at 0.05, `/CV` +0.2 V, `/CV` −0.2 V, RV6 at 0.2 with `/CV` +0.2 V, or RV90 at 30 kΩ. Quantities are taken over the last two input periods of a 50 ms run (30 ms at 500 Hz and 1 kHz), which must complete. Gain is twice the `/OUT` fundamental Fourier amplitude divided by the input peak; fold ratio is the root-sum-square of the 2nd, 3rd, 5th, 7th and 9th harmonic amplitudes divided by the fundamental amplitude. In every condition `/SUM`, `/COREI` and `/FOLDSUM` average −0.002 to 0.002 V, `/VP` sources and `/VN` sinks 5 to 25 mA average, and `/OUT` and `/COREV` average −0.002 to 0.002 V except as listed. Ranges below are, in order, `/OUT` peak-to-peak, minimum and maximum, `/COREV`, `/FIRST`, `/AMP_OUT` and `/COREOUT` peak-to-peak, gain and fold ratio, all in volts except the two ratios. Nominal, ±11.5 V, ±12.5 V, 500 Hz and 1 kHz: 10.46 to 11.58; −5.796 to −5.224; 5.224 to 5.796; 11.19 to 12.37; 10.45 to 11.56; 10.57 to 11.69; 0.8859 to 0.9793; 1.197 to 1.464; 0.2961 to 0.362. 0.1 V: 6.128 to 6.775; −3.398 to −3.054; 3.054 to 3.398; 0.3404 to 0.3763; 0.07061 to 0.07806; 6.19 to 6.842; 0.5187 to 0.5734; 31.3 to 38.27; 0.0694 to 0.08483. 1 V: 8.247 to 9.116; −4.568 to −4.113; 4.113 to 4.568; 3.381 to 3.738; 1.282 to 1.418; 8.329 to 9.207; 0.698 to 0.7715; 4.735 to 5.788; 0.3238 to 0.3958. 3 V: 9.335 to 10.32; −5.169 to −4.657; 4.657 to 5.169; 8.657 to 9.569; 6.669 to 7.372; 9.428 to 10.43; 0.7901 to 0.8733; 1.802 to 2.203; 0.3212 to 0.3927. 8 V: 11.12 to 12.3; −6.157 to −5.55; 5.55 to 6.157; 13.72 to 15.17; 14.44 to 15.97; 11.23 to 12.42; 0.9412 to 1.041; 0.804 to 0.9828; 0.2951 to 0.3608. 10 kΩ load: 9.611 to 10.63; −5.322 to −4.795; 4.795 to 5.322; then as nominal except gain 1.099 to 1.344. RV5 at 0.05: 10.46 to 11.57; −5.841 to −5.265; 5.178 to 5.745; 11.18 to 12.37; 10.44 to 11.55; 10.56 to 11.69; 0.8856 to 0.9789; 1.195 to 1.461; 0.2905 to 0.3551, with `/OUT` averaging −0.2113 to −0.2072 and `/COREV` −0.2634 to −0.2593. `/CV` +0.2 V: 10.46 to 11.57; −5.81 to −5.236; 5.21 to 5.781; 11.18 to 12.37; 10.45 to 11.56; 10.57 to 11.69; 0.8859 to 0.9793; 1.197 to 1.464; 0.2955 to 0.3613, with `/OUT` averaging −0.06468 to −0.06067 and `/COREV` −0.08031 to −0.0763; `/CV` −0.2 V is the same with minimum −5.781 to −5.21, maximum 5.236 to 5.81 and both averages negated. RV6 at 0.2 with `/CV` +0.2 V: 10.46 to 11.58; −5.802 to −5.229; 5.218 to 5.789; 11.18 to 12.37; 10.45 to 11.56; 10.57 to 11.69; 0.8859 to 0.9793; 1.197 to 1.464; 0.296 to 0.3619, with `/OUT` averaging −0.02902 to −0.02501 and `/COREV` −0.03576 to −0.03175. RV90 at 30 kΩ: 9.17 to 10.14; −5.079 to −4.575; 4.575 to 5.079; 11.19 to 12.37; 9.698 to 10.72; 9.262 to 10.24; 0.7761 to 0.8579; 0.8725 to 1.067; 0.4159 to 0.5085. Two DC sweeps of `/IN` from 0 to 2.8 V at nominal settings read `/OUT` at 0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 0.75, 0.95, 1.05, 1.25, 1.35, 1.6, 1.75, 1.95, 2.1, 2.5, 2.675 and 2.75 V; with RV90 at 17 kΩ the ranges are −3.398/−3.054, −4.084/−3.675, −3.983/−3.584, −3.762/−3.384, −4.011/−3.609, −4.499/−4.05, −4.566/−4.111, −4.386/−3.948, −4.455/−4.011, −4.787/−4.311, −4.839/−4.358, −4.721/−4.251, −4.783/−4.307, −4.978/−4.484, −5.036/−4.536, −4.948/−4.457, −4.996/−4.5 and −5.032/−4.533 V, and with RV90 at 30 kΩ −2.627/−2.357, −3.243/−2.915, −1.941/−1.736, 0.3467/0.4043, 0.7031/0.7983, −0.381/−0.3256, 0.3792/0.4403, 3.245/3.609, 3.461/3.848, 3.245/3.608, 3.413/3.794, 4.117/4.572, 4.209/4.674, 4.158/4.617, 4.209/4.674, 4.543/5.044, 4.575/5.079 and 4.572/5.075 V. Op-amps and diodes are modelled at nominal behaviour only.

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
- J2: local minimum [-3.0, -10.62, 1.0] mm, size [6.0, 13.62, 20.0] mm.
- RV5: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV6: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV90: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, RV5, RV6, RV90.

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
