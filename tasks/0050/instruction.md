You are finishing a small Pmod-style LED driver add-on board in KiCad 9. The unfinished two-layer board is `/app/design.kicad_pcb`; its pad nets already carry the complete schematic connectivity. An LTC3206 (U1, 4 × 4 mm QFN-24, exposed pad = power ground) runs from 3.3 V on the right-angle 2 × 6 header J1 and generates a charge-pump output (CPO, the net of C4 pin 1) that feeds the common anodes of eight 3 mm white LEDs (D1–D8) and the 5 mm common-anode RGB LED D9. Their cathodes return to U1's current sinks: D1–D4 to MAIN1–MAIN4, D5/D6 to AUX1/AUX2, D7/D8 to SUB1/SUB2, and D9's red/green/blue cathodes to R/G/B. R4 and R3 set the white and RGB sink currents, C2 and C3 are the flying capacitors, C1 decouples the supply and R1/R2 pull up the I²C lines that arrive on J1 with the ENRGB enable.

J1 and D9 are fixed. Every other component starts outside the board outline; place all of them inside the outline and route the board on its two copper layers.

Coordinates are KiCad board millimetres; Z is measured upward from the top copper surface of the 1.6 mm board. The outline is (77.47, 41.91)–(97.79, 90.17) with 0.508 mm corner radii. The housing cavity extends 0.5 mm beyond every board edge in X and Y and from Z = −3.5 up to the lid underside at Z = 6.0. The lid has two through slots spanning Y 60.5–81.5, the left at X 81.82–85.82 and the right at X 89.44–93.44, and a Ø6.0 mm round window centred at (87.63, 85.445) over D9. The housing wall above the top board edge has an opening X 79.0–96.2, Z −2.0 to 6.0, through which J1 protrudes to mate with the host. All parts keep at least 0.3 mm from the housing; anything taller than the cavity must stand under a lid opening.

Body extents below are in each footprint's local KiCad frame with the footprint anchor as origin, before rotation. The 3 mm LEDs (pad 1 cathode at the anchor, pad 2 anode at X = 2.54) have leads X −0.2…2.74, Y ±0.2 from Z −2.5 to 3.0, a flange X −0.23…3.17, Y ±1.9 at Z 3.0–3.9 and a dome X −0.23…2.77, Y ±1.5 at Z 4.1–8.3. D9 (pads 1–4 at X 0, 1.27, 2.54, 3.81) has a flange X −0.595…4.805, Y ±2.9 up to Z 4.0 and a dome X −0.595…4.405, Y ±2.5 up to Z 11.6, with leads to Z −2.5. U1 occupies X/Y ±2.0 up to Z 0.77; the 0603 capacitors and resistors occupy X ±0.8, Y ±0.4 up to Z 0.8 and 0.45. J1 is fixed and occupies board X 80.01–95.25, Y 35.68–48.58, Z −3.0 to 5.08.

Place each white LED within its published light slot and mechanical clearance. A 90° orientation matches the long slots; equal pitch within each column is recommended.

With 3.3 V applied from J1 pin 1 to J1 pin 3, every current-sink register assumed at full scale and the I²C lines idle, the board must, with ENRGB high, hold CPO between 4.1 and 4.75 V, draw 0.28–0.40 A and leave D1's cathode between 0.3 and 2.0 V; with ENRGB low it must draw 0.20–0.30 A. These are averaged DC operating points; switching ripple, charge-pump mode changes, I²C programming and PWM dimming are outside these requirements.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, D9.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.08; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 2 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
