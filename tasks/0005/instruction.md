# Capacitive soil-sensor head: finish the 2-layer PCB layout

Complete the capacitive soil-sensor electronics. U1 (TLC555) drives the probe through R2; D1/R1/C1 detect its envelope, and U2 with its reference divider and feedback network drives OUT. Preserve this circuit.

## Housing and placement

The 22 by 46 mm outline runs from (100,100) to (122,146), thickness 1.6 mm.
Mounting holes are diameter 3.2 mm at (103,103) and (119,103). Their diameter
7.0 mm keepouts reserve screw-head, washer, driver and standoff space on both
sides; no copper, pads, vias or footprints may enter them.
The housing has 0.5 mm side gaps, a 6.0 mm cavity above the board top and
4.0 mm below its bottom. Both sides may carry movable components. Keep
0.3 mm clearance to the housing. The assembly space excludes diameter
7.0 mm cylinders above and below the mounting holes.
The connector mating plugs and wires leave vertically through lid openings.
Their envelopes span 8.6 mm across the pin row, extend 3 mm beyond its end
pins, and run from Z=1 to Z=21 mm. At the fixed poses they occupy about
X 106.7–115.3, Y 100–111.08 above J1, and X 106.73–115.27,
Y 137.4–146 above J2. With 0.3 mm clearance, only bodies up to 0.7 mm tall
fit underneath: R0805 (0.45) and SOD-523 (0.63), but not C0805 (1.25)
or SOIC-8 (1.75). Keep OSC/N10/N5 away from PROBE/VSEN/INP and keep timing,
feedback and decoupling loops short.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, U1, U2.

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
