# Compact current-limited boost converter: place and route a 2-layer board

Finish the two-layer KiCad 9 board `/app/design.kicad_pcb` for a current-limited
boost converter. It takes a 4.5-5.5 V input and produces about 12.2 V. Acceptance follows the object rules and evaluation statuses published below.

## Circuit (already captured on the board)

All pad nets, values and footprints are already on the board. Do not change them.

- U1 MC33063A-Q1 controller in SOIC-8. Pins: 1 switch collector (/SW), 2 switch
  emitter (/BASE), 3 timing capacitor (/CT), 4 ground (/0), 5 comparator
  feedback (/FB), 6 supply (/VCC), 7 peak-current sense (/SENSE), 8 driver
  collector (/DRIVE).
- Q1 MJD44H11 NPN external switch in TO-252. Pins: 1 base (/BASE), 2 and tab
  collector (/SW), 3 emitter (/0).
- L1 100 uH Bourns SRN6045TA inductor, between /SENSE and /SW.
- D1 B160 output rectifier in SMA. The anode is on /SW and the cathode on /OUT.
- D90 B160 Baker anti-saturation clamp in SMA. The anode is on /BASE and the
  cathode on /SW.
- R1 0.33 ohm 1210 peak-current sense resistor, between /VCC and /SENSE.
- R3 180 ohm 0805 driver resistor, between /SENSE and /DRIVE.
- R6 100 ohm 0805 base discharge resistor, between /BASE and /0.
- C2 560 pF 0805 timing capacitor, between /CT and /0.
- R2 3.3 k 0805 lower feedback resistor, between /FB and /0.
- R4 Bourns 3296W 100 k top-adjust multi-turn trimmer, set to 29 k. Pin 3 is on
  /OUT and the wiper pin 2 is on /FB. Pin 1 is intentionally unconnected.
- C1 and C3 are 100 uF / 25 V radial electrolytics, 8 mm diameter and 3.5 mm
  pitch. C1 is the input capacitor (/VCC to /0) and C3 the output capacitor
  (/OUT to /0).
- J1 is the input header (pin 1 /VCC, pin 2 /0). J2 is the output header
  (pin 1 /OUT, pin 2 /0). Both are 2.54 mm 1x2 vertical pin headers.
  /0 is the ground and return net.

## Board, coordinates and fixed parts

The board outline is a 44 x 32 mm rectangle. Its corners are at KiCad
(100, 100) and (144, 132) mm. The finished board is 1.6 mm thick, with two copper
layers (F.Cu, B.Cu) and the existing stackup. Coordinates below are KiCad board
coordinates in mm, with y increasing downward. Angles are KiCad footprint
orientations. These five parts are fixed on the top side and must keep exactly
this position, orientation and side:

| Ref | Position (x, y) | Angle | Resulting pins |
|---|---|---|---|
| J1 | (103.00, 125.00) | 0 | pin 1 (103.00, 125.00), pin 2 (103.00, 127.54) |
| C1 | (108.80, 127.00) | 0 | + pin 1 (108.80, 127.00), pin 2 (112.30, 127.00); body circle centre (110.55, 127.00), diameter 8.0 |
| C3 | (140.75, 121.50) | 180 | + pin 1 (140.75, 121.50), pin 2 (137.25, 121.50); body circle centre (139.00, 121.50), diameter 8.0 |
| J2 | (136.50, 129.00) | 90 | pin 1 (136.50, 129.00), pin 2 (139.04, 129.00) |
| R4 | (106.00, 104.50) | 180 | pins 1/2/3 at x = 106.00 / 108.54 / 111.08, y = 104.50; adjustment screw centred near (105.05, 103.36) |

The other ten parts (U1, Q1, L1, D1, D90, R1, R2, R3, R6, C2) are movable. They
start in a staging area outside the outline. You may move and rotate them. You
may also place them on the bottom side, provided every mechanical limit below
still holds. You may add tracks and vias on any net, add copper zones on /0
only, and move reference-designator text. Do not change the outline, stackup, layers,
footprints, pad nets, values or model declarations.

## Mechanical envelope

The mechanical frame uses CAD X = KiCad x and CAD Y = -KiCad y. Z = 0 is the top
surface of the PCB, and the bottom surface is at Z = -1.6.

- Housing: an open-top tray. Its inner cavity spans KiCad x 99.0-145.0 and
  y 99.0-133.0, which leaves 1.0 mm between each board edge and the wall. The
  inner floor is at Z = -6.82, with a 1.0 mm floor and 1.0 mm walls. The walls
  rise to Z = +18.0. There is no lid, and board retention features are not part
  of this task.
- Permitted assembly space: KiCad x 99.5-144.5, y 99.5-132.5, Z -6.32 to +27.5.
  The board, every component body and lead, and every access volume below must
  lie inside it. Every body and access volume must also stay at least 0.30 mm
  from the housing. Bodies may touch the board and each other but may not
  interpenetrate.
- Component outlines and heights. The table gives each part's plan-view body
  outline including leads, as seen from its mounting side. Coordinates are in
  the footprint's local KiCad frame in mm (x right, y down, origin at the
  footprint anchor, top side, angle 0). An outline is the union of the listed
  rectangles [x_min, y_min, x_max, y_max] or the listed circle. Each outline
  is the nominal part geometry taken from the part's 3D model, with no allowance
  added. Height is
  measured from the mounting surface. "Below" lists through-hole leads that
  protrude past the mounting surface on the opposite side, measured from that
  surface. The anchors match the existing pads, for example U1 pin 1 at
  (-2.475, -1.905), Q1 pins 1/3 at (-5.04, -2.28)/(-5.04, 2.28) with the tab
  pad centred at (1.26, 0), L1 pads at (-2.075, 0)/(2.075, 0), D1/D90 pads at
  (-2.0, 0)/(2.0, 0) and R1 pads at (-1.462, 0)/(1.462, 0).

  | Ref | Plan-view outline (local mm) | Height | Below |
  |---|---|---|---|
  | R1 (1210) | [-1.60, -1.25, 1.60, 1.25] | 0.55 | none |
  | R2, R3, R6 (0805) | [-1.00, -0.60, 1.00, 0.60] | 0.45 | none |
  | C2 (0805) | [-1.00, -0.625, 1.00, 0.625] | 1.25 | none |
  | D1, D90 (SMA) | [-2.28, -1.35, 2.28, 1.35] + leads [-2.50, -0.75, 2.50, 0.75] | 2.22 | none |
  | U1 (SOIC-8) | body [-1.96, -2.45, 1.96, 2.45] + leads [-3.00, -2.12, 3.00, 2.12] | 1.75 | none |
  | L1 | [-3.00, -3.00, 3.00, 3.00] | 4.20 | none |
  | Q1 (TO-252) | body/tab [-3.11, -3.25, 3.11, 3.25] + tab end [3.11, -2.71, 4.11, 2.71] + leads [-5.79, -2.78, -3.11, -1.77], [-5.79, 1.77, -3.11, 2.78] and stub [-3.92, -0.50, -3.11, 0.50] | 2.32 | none |
  | R4 (3296W) | [-7.305, -2.41, 2.225, 2.42] | 11.05 incl. screw | three 0.51 mm square pins at local x = 0, -2.54, -5.08, 6.02 deep |
  | C1, C3 | circle centre (1.75, 0), diameter 8.00 | 8.00 | two 0.5 mm square leads at (0, 0) and (3.5, 0), up to 2.0 deep |
  | J1, J2 | [-1.27, -1.27, 1.27, 3.81] | 8.54 | two 0.64 mm square pins at (0, 0) and (0, 2.54), 3.0 deep |

  A bottom-side part uses the same outline with local y negated, then the
  footprint rotation and position. Its body hangs below Z = -1.6 by its height.
  The real part solids lie inside these outlines and heights. The housing,
  assembly-space, access-volume and collision limits are evaluated on those
  solids.
- Connector access volumes are boxes in each footprint's local frame (X right,
  Y opposite KiCad y, Z up from the mounting surface). Pin 1 is the origin.
  - J1 and J2 mating housing and wire: local minimum (-3, -5.54, 1), size
    6 x 8.54 x 20 mm. This box represents a 2-way 2.54 mm crimp housing
    (about 5.3 x 2.5 x 14 mm), seated on the header and centred on its two pins.
    It includes about 1.6-1.8 mm of finger grip on each side and a straight
    vertical wire exit up to Z = 21. With the fixed poses, these boxes cover
    KiCad x 100.0-106.0, y 122.0-130.54 (J1) and x 133.5-142.04, y 126.0-132.0
    (J2).
  - R4 screwdriver access: local minimum (-7.305, -2.42, 11.15), size
    9.53 x 4.83 x 14 mm. This is the full top face of the trimmer, from just
    above the screw head up to Z = 25.15, for a vertical blade tool.
  No other component may enter an access volume or come within 0.30 mm of it.
  An access volume may overlap its own connector.

## Electrical operation (frozen by the captured values and nets)

The circuit was designed for these operating conditions. Your layout must keep
them by preserving every value and pin-to-net assignment and by completing all
connections:

- A 4.5, 5.0 or 5.5 V input is applied at J1, rising from 0 V in 10 us.
- J2 drives a 120 ohm load. An extra 50 mA load is applied from 8 ms to 14 ms.
- The output averages 12.00-12.45 V in each of these windows: 6-7 ms before
  the load step, 12-13 ms during it and 18-19 ms after it.
- Peak-to-peak output ripple is at most 0.15 V in the 6-7 ms and 12-13 ms
  windows.
- The peak current through R1 is 0.5-1.2 A over 1-20 ms. The RMS current
  through R1 is 0.1-0.92 A during 12-13 ms.
- The average voltage at FB is 1.22-1.28 V during 18-19 ms.
- The oscillator period measured at CT is 10-100 us.
- The startup output peak is 12-13 V before 8 ms.
- A 20 ms transient run completes.

These electrical requirements apply at 27 C under the stated operating cases and PCB interconnect model.

## Layout

- Connect R1 Kelvin-style, with its own short pair of traces to U1 pins 6
  and 7.
- Keep the switching loop through L1, Q1, D1 and C3 compact.
- Keep the base network (R6, D90) next to Q1.
- Keep FB and CT copper away from SW copper.
- Return currents through a /0 plane.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, C1, C3, R4.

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
