# Hall-current readout board: place and route a housed 40 x 28 mm PCB

Complete the programmable Hall-current readout. U1 (ACS712-05B) senses J2 primary current. U2 applies gain 1, 10 or 20 through K3/R4/R5/R6, relative to the U3/R1/R3/C4 mid-rail reference. Exactly one K3 section is closed in use. Preserve this circuit.

## Housing

These dimensions also use board coordinates, with z upward, the PCB top at
z = 0 and the PCB bottom at z = -1.6. Local component coordinates use the CAD frame
(X = x, Y = -y, the same Z).

- **Cavity:** x 99.5 to 140.5, y 99.5 to 128.5, from the floor at z = -4.5 to
  the lid's inner face at z = 4.0. The walls, floor and lid are 1.5 mm thick.
- **Standoff posts:** Ø6.0 mm, centred on the two mounting holes. They are part
  of the housing and rise from the floor to z = -2.0.
- **Screw-head / driver columns:** Ø6.2 mm, centred on the two mounting holes,
  from z = 0 to z = 4.0. They are excluded from the permitted assembly space.
- **Lid openings:** through the lid, open up to z = 22.

  | Opening | x range | y range |
  |---|---|---|
  | J2 slot | 100.0 to 107.0 | 109.23 to 118.77 |
  | J1 slot | 133.0 to 140.0 | 106.88 to 121.5 |
  | K3 window | 121.6 to 126.4 | 118.6 to 126.6 |

- **Permitted assembly space:** the cavity plus the three opening columns,
  minus the posts and the screw-head columns.

**Terminal envelopes** are boxes in each part's local CAD frame, given as
minimum corner + size, in mm. They follow the part's placement and rotation.

| Envelope | Part | Minimum corner | Size |
|---|---|---|---|
| J2 mating plug and wire | J2 | [-3, -5.54, 1] | [6, 8.54, 20] |
| J1 mating plug and wire | J1 | [-3, -10.62, 1] | [6, 13.62, 20] |
| K3 operating access | K3 | [-1.6, -3.2, 3.1] | [3.2, 6.4, 5.4] |

The K3 envelope is its slide-actuator access column. It has to come out
through the K3 window, so K3 belongs under the window with its slide axis along
board y. Its nominal position is (124.0, 122.6), and the window allows about
±0.5 mm of placement error. A part rotated by 90° does not fit.

**Mechanical acceptance**, with clearance 0.3 mm:
- The PCB, every component solid and every terminal envelope must keep at
  least 0.3 mm from the housing solid.
- Every terminal envelope must keep at least 0.3 mm from every component other
  than its own connector. It may overlap its own connector.
- No terminal envelope may intersect the PCB. Contact is allowed for this pair.
- No component may penetrate the PCB or another component. Contact between
  them is allowed.
- The PCB, all component solids and all envelopes must lie entirely inside the
  permitted assembly space.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, U1.

Minimum fabrication dimensions (mm): track width 0.25; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 9 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
