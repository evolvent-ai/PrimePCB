Complete the PCB layout for a two-opamp biopotential (ECG/EMG/EEG) front end on a 45 mm × 27 mm, 1.6 mm, two-layer daughter board inside a sealed low-profile housing. The schematic is frozen and already captured on the board: one OPA4171AIPW quad implements a two-opamp instrumentation amplifier with reciprocal ratio pairs R5/R2 and R7/R10 and gain resistor R6, an AC-coupled high-gain bandpass stage (C1, R1, R3 ∥ C2), and a buffered half-supply reference from the R8/R9 divider with C3. The electrodes are biased to the buffered return through R13/R14 with differential RF capacitor C4, the return reaches the reference buffer through R11, and C6/C7 decouple the supply. `/app/design.kicad_pcb` contains every component with its final footprint, value and pad nets, the final outline (100,108)–(145,135) and stackup, but nothing is placed sensibly and nothing is routed. Please finish the board in place.

J1 (output side: pin 1 OUT, pin 2 ground, pin 3 +5 V) and J2 (electrode side: pin 1 RETURN, pin 2 IN+, pin 3 IN−) are vertical 2.54 mm headers fixed at the left and right ends; mating plugs come straight down onto both. The housing cavity is the board outline grown by 0.6 mm, from a floor at Z = −2.6 mm to a flat lid underside at Z = +1.0 mm (Z from the board top: top 0, bottom −1.6 mm). The lid has one raised dome over KiCad X 110.4–121.6, Y 114.5–120.5 whose underside is at Z = +3.0 mm. Over each header the lid has a through opening and the floor a pocket reaching Z = −4.0 mm, both the XY footprint of that header's access box (below) grown by 0.5 mm. All features have vertical walls and no fillets; a local underside bypass and midpoint-filter pocket spans X 115.5–122.5, Y 114.0–121.5 mm and lowers the floor to Z = −3.2 mm. There are no other steps, ribs or keep-outs. These are nominal dimensions: the 0.3 mm housing clearance below is the worst-case tolerance budget (housing moulding ±0.10 mm, board outline and thickness ±0.10 mm, part placement ±0.05 mm, part body height ±0.05 mm), so check fit at nominal with that full clearance. Parts may go on either side if they fit. Body envelopes (L × W × H above the mounting surface): TSSOP-14 6.4 × 5.0 × 1.0 mm including leads; 1210 capacitor 3.2 × 2.5 × 2.5 mm; 0805 capacitors 2.0 × 1.25 × 1.25 mm; 0603 capacitors 1.6 × 0.8 × 0.8 mm; 0805 resistors 2.0 × 1.2 × 0.45 mm; 0603 resistors 1.6 × 0.8 × 0.45 mm; header body 2.54 × 7.62 × 8.65 mm, pins protruding 1.51 mm below the board.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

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
