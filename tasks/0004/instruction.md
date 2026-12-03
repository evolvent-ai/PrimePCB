# Compact 3x4 constant-current analogue keypad: place and route

Complete the 3 by 4 analog keypad. D1/R1/U1A/Q1/R2 form its current source; R5–R16 are the twelve 330-ohm ladder steps. S1–S12 join the taps to SENSE. R3 pulls SENSE down, and U1B/R17/R4 buffer the output. Preserve this circuit.

## Housing and placement

The board outline is X 100–156, Y 100–176 mm with 2 mm corner radii.
The fixed key matrix has X = 112/128/144 and Y = 108/122/136/150 mm;
J1 is at (125.46, 172), rotation 90 degrees. All 21 other components are movable.
The panel underside is 0.9 mm above the board top, except for 7.6 by 6.4 mm
apertures centered on each key, the analog pocket (X 102.5–120, Y 157–173,
ceiling 3.0 mm), and the J1 opening. Keep 0.3 mm clearance from the housing.
Body heights above the mounting surface are R0805 0.45, C0805 1.25,
SOD-123F 1.1, SOT-23 1.2 and SOIC-8 1.75 mm. Keep the feedback and reference
nodes compact and C1 close to U1's supply pins.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, J1.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 39 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
