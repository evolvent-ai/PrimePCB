# Compact layout of a 125 kHz RFID analogue front end

Complete the layout of the resonant envelope receiver. Preserve the frozen circuit and route every existing net.

## Mechanical envelope

The numbers below are given in KiCad board coordinates: mm, +Y down, and z measured above the board top.

**Enclosure** (walls, lid and floor are all 1.5 mm thick):

- The inner cavity spans x 99.5–140.5 and y 99.5–132.5, so the side walls are 0.5 mm outside the board edge.
- The cavity reaches from 2.4 mm below the board bottom to 3.5 mm above the board top.

**Lid rib:** a wall-to-wall rib covers y 117.0–123.0 across the full width. Its lower face is only 1.8 mm above the board top.

**Lid openings:** these sit above the connector envelopes.
- J1 opening: x 100.0–107.0, y 100.5–115.12.
- J2 opening: x 133.0–140.0, y 100.5–110.04.

**Mating plug and cable envelopes:** these are boxes that move with their connector.

| Envelope | Local min / size (mm) | Board footprint | Height above board top |
|---|---|---|---|
| J1-mating-and-wire | [-3, -10.62, 0.05] / [6, 13.62, 20.95] | x 100.5–106.5, y 101.0–114.62 | 0.05 to 21.0 mm |
| J2-mating-and-wire | [-3, -5.54, 0.05] / [6, 8.54, 20.95] | x 133.5–139.5, y 101.0–109.54 | 0.05 to 21.0 mm |

**Permitted assembly space:** the cavity, minus the rib, plus vertical columns through the two lid openings that extend up to 21.5 mm above the board top.

**Clearance:** 0.3 mm. The following must keep at least this gap:
- the PCB and every component body to the enclosure;
- every other component to the J1/J2 envelopes.

Bodies may touch the PCB and each other, but they must not penetrate. Every solid must lie inside the permitted assembly space.

**Component heights** (above the mounting surface):

| Package | Height (mm) |
|---|---|
| C0805 | 1.25 |
| R0805 | 0.45 |
| SOT-23 | 1.20 |
| SOIC-8 | 1.75 |
| DO-35 (horizontal, 7.62 mm pitch) | 2.51 |

What this means for placement:

- **Under the rib:** SOIC-8 and DO-35 parts cannot sit under the rib or within 0.3 mm of it. 0805 and SOT-23 parts may.
- **Board sides:** SMD parts may go on either side.
- **DO-35 diodes:** top side only. Their leads reach 2.5 mm below the board top, which is 0.9 mm below the board bottom.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2.

Permitted assembly sides: D1 on F.Cu; D2 on F.Cu; D3 on F.Cu.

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
