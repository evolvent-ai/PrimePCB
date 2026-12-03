# Dual-source ideal-diode power-OR module: place and route a 2-layer PCB

Complete the dual-source ideal-diode board. Preserve the power-selection circuit, connector poses, outline and keepouts while placing and routing the movable parts.

## Board and mechanical contract

All coordinates below are KiCad PCB millimetres.

- **Outline:** a 25.40 × 17.78 mm rectangle from (100, 100) to (125.40, 117.78). The bottom edge has a U-shaped notch 4.0 mm wide and 4.0 mm deep, centred at x = 112.70; its rounded end is centred at (112.70, 115.78).
- **Keepout:** a rule area from (109.90, 112.98) to (115.50, 117.78), on all copper layers. It forbids tracks, vias, pads, copper pour and footprints.
- **Enclosure:**
  - The inner cavity is the board outline plus 0.5 mm on every side.
  - There is 4.5 mm of space below the board bottom and 3.0 mm above the board top.
  - A Ø3.0 mm boss (screw post) runs from floor to lid through the notch, centred at (112.70, 115.78).
  - The lid has a window above each connector.
- **Permitted assembly space:** every component solid must lie inside the cavity and connector opening columns.
- **Terminal envelopes:** each connector has a mating plug and wire envelope. In the connector's local frame it is a box from min (−3, −5.54, 1) with size (6, 8.54, 20) mm. It follows the connector pose, and it rises from 1 mm above the board top through the lid window.
- **Clearance:** 0.3 mm between:
  - the PCB or any component and the enclosure;
  - any terminal envelope and the enclosure;
  - any terminal envelope and any other component.
- **Contact:** components may touch, but must not penetrate, the PCB or each other.
- **Height:** a part taller than about 0.7 mm cannot sit under a plug envelope, but a 0.45 mm-high R0805 body can.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 4 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
