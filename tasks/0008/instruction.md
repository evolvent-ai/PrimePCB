# Enclosed 3.3 V buck + inductive-load driver: place and route the PCB

Complete the enclosed 3.3 V buck converter and active-low inductive-load driver. U1 (LMR14203X), D4, L1 and their support network convert 9–15 V VCC to VOUT. Q1 translates CTRL to drive Q2; D2 clamps load flyback. Preserve this circuit.

## Housing and placement

The board rectangle is (103,101.5) to (137,129.7) mm, thickness 1.6 mm.
Side walls are 0.8 mm outside the board. The lid underside is Z=2.0 mm
except above X 107–133, Y 118–130.5, where it rises to Z=5.0 mm.
Keep 0.5 mm clearance to all housing surfaces. L1 (4.2 mm high), C12
(2.5 mm), D2 and D4 (2.22 mm each) must fit wholly in this tall region,
0.5 mm inside its walls. All other movable parts are at most 1.25 mm high.
The floor is 0.6 mm below the board bottom with recesses only under connector
tails, so all movable parts must stay on the top side. A lid post of radius
2.0 mm at (119,111) descends to Z=0.5; its frozen radius 3 mm keepout
excludes copper, vias and footprints on both layers.
Connector access volumes extend from Z=0.1 to Z=21 mm: J1 X 103–109,
Y 101.5–112.58; J2 X 131–137, Y 110–121.08; J3 X 120–128.54, Y 101.5–107.5.
Every other component must stay 0.5 mm clear. Lid cable openings are 0.5 mm
larger than these envelopes. Keep the buck switching loop compact, feedback
away from SW, and the load flyback return close to the input capacitors.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Permitted assembly sides: C12 on F.Cu; C14 on F.Cu; C15 on F.Cu; C4 on F.Cu; C9 on F.Cu; D2 on F.Cu; D4 on F.Cu; L1 on F.Cu; Q1 on F.Cu; Q2 on F.Cu; R10 on F.Cu; R11 on F.Cu; R12 on F.Cu; R7 on F.Cu; R8 on F.Cu; R90 on F.Cu; U1 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.5 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 3 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
