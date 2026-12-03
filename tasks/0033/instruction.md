Complete the placement and routing of the two-layer board in `/app/design.kicad_pcb` and save it in place. The board carries a complete five-JFET cascaded guitar preamp, and its pad nets already define the circuit. J1 brings in the supply (pin 1 is +8 to 10 V, pin 2 is return). R1 and R2 with the 100 µF capacitors C1, C2 and C3 and the 4.7 nF C4 form a two-stage RC-decoupled supply (VP → VB → VA). Four cascaded MMBF5457LT1G common-source stages Q1–Q4 each have a source resistor, a source bypass and a 3296W drain-bias trimmer (RV1, RV3, RV4, RV5) that sets the stage's drain voltage. The input on J2 pin 1 is biased by the 2.2 MΩ R3 and coupled to the first gate. A pre-gain compensation network and the 1 MΩ gain control RV2 sit between stages 1 and 2. The source follower Q5 feeds an interacting tone network: treble RV8, bass RV9, mid RV10 and presence RV7 with C19–C23. The volume control RV6 drives J2 pin 3; J2 pin 2 is return. Every other unfixed component starts outside the outline and must be placed on the board. SMD parts may go on either side where the mechanical limits allow. You may reposition reference designators, add tracks and vias, and add copper zones on the supply and return nets listed below.

Coordinates are KiCad board millimetres. Z = 0 is the top copper face, so the 1.6 mm board occupies Z −1.6 to 0. The board outline is the rectangle x 10 to 95, y 12 to 90 (85 by 78 mm) with two 8 × 8 mm cutouts centred at (30, 70) and (80, 70). The housing cavity is the box x 8.5 to 96.5, y 10.5 to 91.5, Z −6.6 to 13.0. Its walls, floor and lid (lid Z 13.0 to 14.5) are housing material. These intrusions are housing material too, given as x, y, Z boxes: left input jack 8.5 to 24.0, 40.0 to 54.0, 2.4 to 13.0; right output jack 86.0 to 96.5, 40.0 to 54.0, 2.4 to 13.0; DC jack 47.0 to 59.0, 80.0 to 91.5, 2.4 to 13.0; footswitch 38.0 to 72.0, 51.0 to 69.5, 1.0 to 13.0; and two 7 × 7 mm M3 standoffs centred in the cutouts, Z −6.6 to 13.0. The lid has six 3.6 × 3.6 mm square holes, centred at y 18.0 and x 21.0, 35.0, 49.0, 63.0, 77.0 and 91.0. The six front-panel controls RV2, RV6, RV7, RV8, RV9 and RV10 each sit under one of these holes; you choose which control goes under which hole. The access box listed below for each of these six controls is its screwdriver column and must rise through its hole. The box listed for each bias trimmer RV1, RV3, RV4 and RV5 is the tool space over its top face, used with the lid removed.

Component bodies are given in footprint-local KiCad coordinates at rotation 0 (Y down as in the editor) as the plan-view outline, the height above the mounting face and the lead solids below it: R_0805 x −1.0 to 1.0, y −0.6 to 0.6, 0.45 mm high; C_1206 x −1.6 to 1.6, y −0.8 to 0.8, 1.6 mm high; SOT-23 x −1.25 to 1.25, y −1.5 to 1.5, 1.2 mm high; CP_Radial_D6.3mm a 6.3 mm-diameter cylinder centred at (1.25, 0), 6.3 mm high, leads reaching 2.0 mm below; 1x2 and 1x3 headers x −1.27 to 1.27, y −1.27 to 3.81 and to 6.35, 8.54 mm high, pins reaching 3.0 mm below; 3296W trimmer x −7.305 to 2.225, y −2.41 to 2.42, 11.05 mm high, leads reaching 6.02 mm below. A part on the back side is mirrored and its body hangs below Z −1.6. Every body, lead and access volume must stay at least 0.3 mm from the housing.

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
- J1: local minimum [-3, -5.54, 1] mm, size [6, 8.54, 11.6] mm.
- J2: local minimum [-3, -8.08, 1] mm, size [6, 11.08, 11.6] mm.
- RV2: local minimum [-0.295, -2.39, 11.15] mm, size [2.5, 2.5, 6.85] mm.
- RV6: local minimum [-0.295, -2.39, 11.15] mm, size [2.5, 2.5, 6.85] mm.
- RV7: local minimum [-0.295, -2.39, 11.15] mm, size [2.5, 2.5, 6.85] mm.
- RV8: local minimum [-0.295, -2.39, 11.15] mm, size [2.5, 2.5, 6.85] mm.
- RV9: local minimum [-0.295, -2.39, 11.15] mm, size [2.5, 2.5, 6.85] mm.
- RV10: local minimum [-0.295, -2.39, 11.15] mm, size [2.5, 2.5, 6.85] mm.
- RV1: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 1.5] mm.
- RV3: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 1.5] mm.
- RV4: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 1.5] mm.
- RV5: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 1.5] mm.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 21 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
