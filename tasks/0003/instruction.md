# Sound-activity detector: complete the compact two-layer PCB

Complete the sound envelope and Schmitt-trigger board layout. Preserve the existing circuit, outline, mounting geometry and connector poses.

## Mechanical contract

Coordinates use KiCad X/Y, with Z=0 at the board top and positive Z upward.

**Enclosure solid** (one fused solid; the cavity is empty space):

- Outer shell: x -2.5..45.68, y -2.5..25.36, z -4.5..10.5.
- Inner cavity: x -1.0..44.18, y -1.0..23.86, z -2.0..9.0. The floor's top
  surface is at z = -2.0, which is only 0.4 mm below the board's bottom
  surface. The lid's underside is at z = 9.0.
- Pin-tail pockets cut into the floor (z -3.6..-2.0):
  - J1: x 11.90..18.58, y 19.52..21.12
  - J2: x 39.84..41.44, y 9.36..18.58
- Microphone cradle: a solid vertical cylinder fused to the lid. Centre
  (5.08, 11.43), diameter 11.3 mm, z 0.4..9.0. Its underside is only 0.4 mm
  above the board's top surface.
- Lid wire slots through the lid (z 9.0..10.5):
  - J1: x 9.20..21.28, y 16.82..23.82
  - J2: x 37.14..44.14, y 6.66..21.28

**Permitted assembly space** = (inner cavity minus the cradle cylinder) plus
the two pin-tail pockets, plus the two lid slots, plus exit prisms above the
slots (same x/y as the slots, z 10.5..22.0). The PCB and every component model
must lie completely inside this space, and so must each terminal envelope
(below).

**Terminal envelopes** reserve the space for the mating socket (Samtec SSW
type), its extraction tool and the vertical wire exit. Each envelope is a box in
the connector footprint's local CAD frame and moves with the footprint:

| ID | Ref | min (x, y, z) | size (x, y, z) | Board footprint at the fixed pose |
|---|---|---|---|---|
| J1-socket-tool-wire | J1 | (-3.0, -8.08, 1.0) | (6.0, 11.08, 20.0) | x 9.70..20.78, y 17.32..23.32, z 1.0..21.0 |
| J2-socket-tool-wire | J2 | (-3.0, -10.62, 1.0) | (6.0, 13.62, 20.0) | x 37.64..43.64, y 7.16..20.78, z 1.0..21.0 |

**Clearance:** 0.3 mm. It is the sum of 0.10 mm (PCB outline and drill
registration), 0.15 mm (housing moulding) and 0.05 mm (SMT placement). The
following must keep at least 0.3 mm of clearance:

- the PCB and every component model, from the enclosure solid;
- every terminal envelope, from the enclosure and from every component other
  than its own connector.

Component models may touch the PCB and each other but must not
interpenetrate, and a terminal envelope must not intersect the PCB. The volume
tolerance is 1e-6 mm^3.

**Component heights above the board top:**

| Part | Height (mm) |
|---|---|
| R_0805 | 0.45 |
| D_SOD-523 | 0.63 |
| C_0805 | 1.25 |
| SOIC-14 | 1.75 |
| Pin header | insulator top 2.54, post top 8.54, pin tail bottom -3.0 |

Consequences you must respect:

- **No bottom-side assembly:** there is only 0.4 mm between the board bottom
  and the enclosure floor. Bottom-side components cannot fit.
- **Nothing may be placed under the microphone cradle**, i.e. inside the
  11.3 mm cylinder footprint centred at (5.08, 11.43), plus the 0.3 mm
  clearance.
- **Inside the terminal envelope footprints**, only parts no taller than
  0.7 mm fit (1.0 mm envelope floor minus 0.3 mm clearance). That means
  R_0805 and SOD-523 only; C_0805 and SOIC-14 must stay outside.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 3 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
