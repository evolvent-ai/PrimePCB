# LM339 threshold controller: place and route a 60 x 32 mm two-layer board

Complete the hysteretic threshold controller layout. The board is 60 by 32 mm with diameter 3.2 mm holes at (3.5,3.5), (56.5,3.5), (3.5,28.5) and (56.5,28.5). Preserve the frozen circuit.

## Enclosure and keep-outs

The enclosure cavity leaves 6.0 mm above the board top and 0.8 mm below the
board bottom. Every component body must stay inside the permitted assembly
space and keep at least 0.3 mm from the enclosure and from every terminal
envelope other than its own connector's. Component bodies must not
interpenetrate each other or the PCB, and footprint courtyards must not
overlap. In board coordinates this means:

- Lid rib: a rib spans X 27.0-31.0 over the full board height, reaching down to
  0.6 mm above the board. No top-side component body may extend into
  X 26.7-31.3.
- Bosses: four 7 mm diameter bosses are centred on the mounting holes, 0.4 mm
  above and 0.4 mm below the board. Keep every component body at least 3.8 mm
  (horizontally) from each mounting-hole centre, on both sides.
- Bottom side: only parts whose body height is at most 0.5 mm fit there. In this
  BOM that is only the 0805 resistors (0.45 mm); 0805 capacitors and SOIC-14
  packages must stay on the top side.
- Mating plug and wire envelopes start 0.2 mm above the board and are 20 mm tall. With the 0.3 mm clearance,
  no component body may enter: X 0.0-6.3 / Y 11.43-20.57 (J1),
  X 7.2-26.5 / Y 0.0-6.3 (J2), and X 33.5-52.8 / Y 0.0-6.3 (J3).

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 3 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
