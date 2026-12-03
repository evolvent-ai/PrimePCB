# AD8232 biopotential front end: place and route a 28 mm x 20 mm sensor-pod board

Complete the AD8232 biopotential analog front end in a 28 by 20 mm sensor pod. Preserve the existing circuit, including the input filters, reference and driven-electrode circuitry.

## Housing and placement

The 28 by 20 mm board spans (100,100) to (128,120), thickness 1.6 mm.
The pod wall is 0.5 mm outside the outline. Its floor is Z=-2.1 mm,
with Z=-3.6 pits only under header pins; all movable parts must stay on top.
The lid underside is Z=3.0 mm, with openings over the two header envelopes.
Diameter 3.0 mm lid posts descend to Z=0.5 at (110,103) and (118,117).
The frozen diameter 3.6 mm F.Cu keepouts at those centers exclude footprints
(including courtyards), pads, tracks and vias; copper pour is allowed.
Keep 0.3 mm clearance to the housing and the connector access volumes.
The volumes extend from Z=1 to Z=21 mm: J1 X 121.8–127.8, Y 103.19–116.81;
J2 X 100.2–106.2, Y 104.46–115.54. R0805 bodies (0.45 mm high) fit underneath,
but C0805 (1.25 mm) and the LFCSP (0.75 mm) do not.
U1 leads 11 and 12 intentionally stay unconnected; connect the exposed pad
(lead 21) and lead 16 to GND. Preserve every pad net. Keep electrode input
branches similar and away from OUT, feedback nodes compact and +VS decoupled
close to U1.

## Circuit-object coverage

The electrode interface includes both J2 input branches: LA through R1/R3 and RA through R2/R4, including the shared EL_BIAS network through R17. Preserve and route the two high-impedance branches as distinct measured objects; the published hard geometry budgets constrain paths and exposure and do not impose equal length, symmetry, or a numerical noise limit.

The AD8232 is an integrated front end. Check its external filter/feedback and reference connections as separate pin-to-pin paths, including C1/C3/C4/C6, the R6-R13 network, REFIN bias/decoupling, and the RL-to-RLD loop. Keep the host output/reference, supply/return and shutdown/mode pins bound to the frozen schematic. Electrical acceptance uses the supplied PCB interconnect model and source/load cases.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2.

Permitted assembly sides: C1 on F.Cu; C2 on F.Cu; C3 on F.Cu; C4 on F.Cu; C5 on F.Cu; C6 on F.Cu; C7 on F.Cu; R1 on F.Cu; R10 on F.Cu; R11 on F.Cu; R12 on F.Cu; R13 on F.Cu; R14 on F.Cu; R15 on F.Cu; R17 on F.Cu; R19 on F.Cu; R2 on F.Cu; R3 on F.Cu; R4 on F.Cu; R5 on F.Cu; R6 on F.Cu; R7 on F.Cu; R8 on F.Cu; R9 on F.Cu; U1 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 5 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
