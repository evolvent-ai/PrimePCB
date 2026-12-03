# NCS36000 PIR detector front end: compact two-layer layout

`/app/design.kicad_pcb` is an unrouted two-layer KiCad board for an onsemi
NCS36000 passive-infrared motion detector front end. It contains: U1 NCS36000
(SOIC-14), a two-stage bandpass amplifier (R1-R3, C1-C4, sensitivity trimmer R4),
the sensor bias/load network (R5, C5) and reference bypass (C6), the RC system
oscillator (R6, C7, clock trimmer R7), supply bypass C8, an active-low red
indicator (R8, D1) and three 2.54 mm headers J1-J3. Place the free components,
route every connection and submit the edited file in place.

## Board, coordinates and fixed parts

Coordinates are KiCad board coordinates in millimetres (X right, Y down). The
board outline is the rectangle (3, 0)-(48, 40) (45 by 40 mm); thickness 1.6 mm; copper layers
F.Cu and B.Cu only. The outline, layers and stackup are frozen.

These parts are fixed (front side) and must keep their exact position and angle.
Each position below is the KiCad footprint origin (the footprint position shown
in KiCad's footprint properties). For J1-J3, R4 and R7 the origin is the centre
of pad 1. For U1 the origin is the centre of the SOIC-14 package, not pin 1:
pad 1 is offset by (-2.475, -3.81) from the origin, i.e. at (22.525, 16.19),
pad 7 at (22.525, 23.81), pad 8 at (27.475, 23.81) and pad 14 at (27.475, 16.19).

| Ref | Part | Position (X, Y) | Angle | Purpose |
|---|---|---|---|---|
| J2 | 1x03 header: 1 VREF, 2 PIR, 3 return | (8.49, 36.5) | 90 deg | External sensor port; pins run toward +X |
| J1 | 1x04 header: 1 VCC, 2 return, 3 OUT, 4 ANALOG | (21.19, 36.5) | 90 deg | Host supply/output port |
| J3 | 1x03 header: 1 MODE, 2 XLED, 3 return | (36.43, 36.5) | 90 deg | Host mode/indicator-disable port |
| U1 | NCS36000, SOIC-14 | (25.0, 20.0) (package centre) | 0 deg | Pins 1-7 on the left (pin 1 top), 8-14 on the right |
| R4 | Bourns 3296W, 1 Mohm (sensitivity) | (13.0, 4.0) | 0 deg | Adjustment screw reached through a lid window |
| R7 | Bourns 3296W, 1 Mohm (clock) | (44.0, 4.0) | 0 deg | Adjustment screw reached through a lid window |

U1 pin functions: 1 ANALOG, 2 N2, 3 O1, 4 N1, 5 PIR, 6 VREF, 7 return (`/0`),
8 OUT, 9 LED, 10 XLED, 11 no connection (must stay unconnected), 12 MODE,
13 OSC, 14 VCC.

The free parts are 0805 packages: R1-R3, R5, R6, R8 (resistors, 0.45 mm high),
C1-C8 (capacitors, 1.25 mm high) and D1 (LED, 1.1 mm high). They may be placed
on either side, at any mechanically permitted rotation. Budget the SOIC-14 at its 2.0 mm
maximum height (1.75 mm body plus 0.25 mm standoff); it is fixed so that this
budget is already satisfied.

## Component body outlines (the listed body boxes)

The outlines below are the plan-view extent of each part's 3D model (body,
leads and terminations together) as seen from above its mounting surface.
Mechanical fit and collisions are evaluated on those 3D solids, whose plan
extent and heights are given here. The body envelope used for the plan-view
silkscreen distances and the reference-to-own-component distance is this
outline grown outward by 0.01 mm with rounded corners. Coordinates are footprint-local KiCad millimetres at 0 degrees
(x right, y down, origin = footprint origin; for back-side parts y is mirrored
before rotation, as KiCad does when flipping); the outlines rotate with the
part. The F.Fab and courtyard drawings in the footprints are informative only
and are not these envelopes (for example the 0805 resistor Fab line is at
y +/-0.625 while its body is +/-0.60; the SOIC Fab rectangle omits the leads).

- 0805 resistor (R1-R3, R5, R6, R8): rectangle x -1.00..1.00, y -0.60..0.60;
  height 0.45 mm. Envelope x +/-1.01, y +/-0.61.
- 0805 capacitor (C1-C8): two terminations x -1.00..-0.60 and 0.60..1.00,
  each y -0.625..0.625, joined by a ceramic body x -0.60..0.60, y
  -0.585..0.585 (a 0.04 mm waist on each long side); height 1.25 mm.
  Envelope x +/-1.01, y +/-0.635 at the terminations, +/-0.595 at the waist.
- 0805 LED (D1): rectangle x -1.00..1.00, y -0.625..0.625; height 1.1 mm.
  Envelope x +/-1.01, y +/-0.635.
- SOIC-14 (U1): body x -1.95..1.95, y -4.35..4.35 with its four corners
  chamfered 0.175 mm at 45 degrees; fourteen gull-wing leads, each 0.41 mm
  wide (y = c -0.205..c +0.205 for lead centre c = -3.81, -2.54, -1.27, 0,
  1.27, 2.54, 3.81), reaching from the body edge to x -3.00 (pins 1-7) and
  to x +3.00 (pins 14-8). Model height 1.75 mm (budgeted at 2.0 mm above).
  Envelope reaches x +/-3.01 at the leads and y +/-4.36 at the body ends.
- 1xN 2.54 mm vertical header (J1 N=4, J2/J3 N=3): insulator x -1.27..1.27,
  y -1.27..(2.54 N - 1.27), Z 0..2.54 above the board; its four outer
  corners are chamfered 0.254 mm at 45 degrees and both long sides carry a
  V-notch between adjacent pins, 0.254 mm deep, at y = 1.27 + 2.54 k
  (k = 0..N-2), from (+/-1.27, y -0.254) to (+/-1.016, y) to
  (+/-1.27, y +0.254). The 0.64 mm square pins at (0, 2.54 k) rise to
  Z 8.65 and their tails reach 3.11 mm below the mounting surface
  (inside the plated holes, ending below the board bottom).
- Bourns 3296W trimmer (R4, R7): main body x -7.305..2.225, y -2.03..2.42,
  plus two feet x -7.305..-6.605 and 1.525..2.225, y -2.41..-2.03; body
  height 10.03 mm, adjustment screw on top to 11.05 mm, the three leads at
  x 0, -2.54, -5.08 (y 0) extending 6.02 mm below the mounting surface.

## Housing and assembly space

The housing uses the same coordinate frame with Z = 0 at the board top surface
(board bottom at Z = -1.6; housing Y is the negative of board Y; the dimensions
below are given in board X/Y for convenience). In this assembly the board is
held at exactly this nominal pose by an external assembly fixture; the housing
does not touch or locate the board. Mechanical fit is judged at these nominal
positions only; board retention, seating and fit at tolerance extremes are not
part of this task.

- Cavity: X 2.5 to 48.5, Y -0.5 to 40.5, Z -6.82 to 3.0 (1.0 mm walls, floor
  and lid). The board therefore has 0.5 mm side clearance to the walls.
- Housing steps: two internal steps along the short walls, X 2.5 to 4.0 and
  X 47.0 to 48.5 (full Y), top at Z -2.1, i.e. 0.5 mm below the board bottom;
  they do not support the board. Bottom-side parts near the short edges must
  keep at least 0.4 mm from the steps (for a
  bottom-side 0805 capacitor or LED, whose body reaches below Z -2.1, this means
  its body may not start before X 4.4, or end after X 46.6, in board
  coordinates).
- Stiffening ribs: the lid and the floor each carry three solid ribs with the
  same plan footprint (board X/Y): a cross rib X 2.5-48.5, Y 9.0-10.6, and two
  longitudinal ribs X 18.0-19.6 and X 30.4-32.0, both Y 10.6-31.0 (they join the
  cross rib, so each set is one connected rib pattern). The lid ribs hang from
  the lid underside down to Z 0.5 (0.5 mm above the board top); the floor ribs
  rise from the floor up to Z -2.1 (0.5 mm below the board bottom). Neither
  touches the board. Every part body is at least 0.45 mm tall, so it ends within
  0.05 mm of a rib's free face and the 0.4 mm housing clearance acts in plan
  view: keep every component body on either side (including leads,
  terminations and through-hole tails) out of the rib footprints grown by
  0.4 mm, i.e. out of X 2.1-48.9 x Y 8.6-11.0, X 17.6-20.0 x Y 8.6-31.4 and
  X 30.0-32.4 x Y 8.6-31.4. Tracks, vias, zones and silkscreen may pass under
  the ribs.
- Lid windows (through the lid, Z 3.0 to 4.0): header slot X 5.92-44.08,
  Y 34.1-38.9; R4 window X 4.895-16.025, Y 0.79-7.22; R7 window X 35.895-47.025,
  Y 0.79-7.22.
- Permitted assembly space: the cavity shrunk by 0.2 mm on every face
  (X 2.7 to 48.3, Y -0.3 to 40.3, Z -6.62 to 2.8) plus vertical prisms from
  Z 2.8 to 27.5 above each lid window, each window shrunk by 0.5 mm per side,
  minus every rib grown by 0.2 mm on each side face and on its free face (lid
  ribs: excluded down to Z 0.3; floor ribs: excluded up to Z -1.9).
  Every component body, lead and access volume must lie inside this space.
- Height budget: top-side free parts must stay below Z 2.8 (the lid underside
  is at Z 3.0), so only the parts listed above fit under the lid; bottom-side
  parts have 5.02 mm of space below the board above the floor margin.
- Required clearance between the board, any component or any access volume
  and the housing, and between any access volume and any other part: 0.4 mm,
  measured on the nominal geometry described here. This clearance is a design
  margin; it is not a guarantee of fit at tolerance extremes. Bodies may touch
  the PCB and each other but must not interpenetrate.

Access volumes (local coordinates of the owning footprint at 0 degrees: X right,
Y opposite KiCad Y, Z above the mounting surface; they rotate with the part):

- J1 mating plug and wire exit: min (-1.6, -9.39, 2.54), size (3.2, 11.16, 18.46).
- J2 and J3 mating plug and wire exit: min (-1.6, -6.85, 2.54), size (3.2, 8.62,
  18.46).

The header access volumes are sized for Harwin M20-1060400 (4-way, J1) and
M20-1060300 (3-way, J2/J3) crimp housings with M20-11800xx contacts and
22-30 AWG wire: maximum housing length plus tolerance along the row, maximum
width plus tolerance across it, 0.25 mm per side for pin lean and contact
float, starting on the header insulator (2.54 mm above the board) and
continuing straight up for the wire exit.
- R4 and R7 screwdriver access above the adjustment screw: min (-7.305, -2.42,
  11.15), size (9.53, 4.83, 14.0).

No other part body may come within 0.4 mm of a header's plug volume, which
starts 2.54 mm above the board top and spans board Y 34.9-38.1 over each
header. All free parts listed above are at most 1.25 mm high, so they may sit
next to or under these volumes on the front side as long as courtyard and
other rules are met.

## Circuit and electrical operating range

The circuit, values and pin-to-net assignments are frozen; the board must keep
them exactly. Pin 11 of U1 stays physically unconnected. `/0` is the single
return net; `/VCC` is supplied through J1 pin 1. MODE and XLED are driven by
the host through J3 (no floating inputs are assumed).

With these frozen values and complete wiring the module must meet the
following. Trimmer settings are given as the fraction of the 1 Mohm track
between pin 1 and the wiper. Default conditions, used for every row unless the
row states an override: 27 C; supply 5 V; R4 (sensitivity) at 0.5; R7 (clock)
at 0.169; MODE low (single-pulse mode); XLED low (indicator enabled); sensor
port driven from a 1 V source through 100 ohm; 100 kohm from VREF to return,
100 kohm from OUT to return and 1 Mohm from ANALOG to return. Each test starts
from power-up. Sensor excursion pairs are applied only after the start-up mask
has ended; continuous sine inputs run from power-up and are judged in steady
state after the mask.

| Quantity | Required range |
|---|---|
| VREF (any condition) | 2.6-2.8 V |
| ANALOG quiescent level | 2.04-2.15 V |
| Clock period: default (R7 at 0.169) / override R7 at 0.049 | 15.2-16.8 ms / 6.909-7.636 ms |
| Start-up mask (about 1875 clocks after power-up; every condition, including the overrides below) | OUT at most 0.02 V; LED pin blinks with a swing of 70-101 % of supply. This blink also occurs with XLED high |
| Indicator current | at most 4.5 mA |
| Motion response, default conditions (one 2 Hz sensor excursion pair, 0.3 mV amplitude, after the mask) | OUT rises above half supply within 0.7 s of the excursion start, reaches 95-101 % of supply, lasts 120 clocks (1.824-2.016 s), then returns to at most 0.02 V; LED pin at most 0.45 V while active |
| Motion response, override R7 at 0.049 | as above, pulse 0.829-0.916 s |
| Motion response, override supply 3.3 V / 5.5 V | as the default response (OUT high level 95-101 % of the supply in use) |
| Override MODE high (dual-pulse mode), same excursion pair | first excursion of the pair does not trigger (OUT at most 0.02 V); the following opposite excursion does, with the default response |
| Override XLED high (indicator disabled), same excursion pair | default OUT response; after the start-up mask has ended (including while OUT is active) the LED pin stays at least 4.9 V. During the start-up mask the blink above still applies |
| Small excursion pair, default conditions (2 Hz, 0.05 mV amplitude) | no trigger |
| ANALOG peak-to-peak in steady state for a continuous 10 uV-amplitude sine, default conditions (R4 at 0.5) | 0.1 Hz: 0.968-1.183 mV; 2 Hz: 45.08-55.10 mV; 50 Hz: 13.59-16.61 mV; no trigger |
| Same 2 Hz sine, override R4 at 0.25 / at 0.75 | 22.57-27.59 mV / 67.45-82.44 mV; no trigger |

All twelve conditions are checked with geometric R/L/C and include an
ideal-interconnect comparison.
The 0.1 Hz steady-state measurement uses the 40-50 s window after power-up.
The nominal functional model retains external feedback and uses an internal
100 Hz dominant pole with 80 dB DC gain, a 25 uA drive limit, and 1 us output-driver
transitions. These dynamic values are benchmark assumptions.

These are consequences of the frozen circuit and nominal device behaviour:
they cannot be reached by changing values (values are frozen) and they are
lost if any connection is missing, swapped or shorted. They are not a claim of
optical motion-detection range.

## Sensitive circuit nodes

The high-impedance signal nodes and the oscillator are protected by the named copper rules below. Only /0 permits reference zones.

## Design guidance (not separately measured)

Keep the sensitive nets short and away from the LED and OUT current paths, put
C2/C4 next to the U1 pins they feed back to, C6 near pin 6, C8 near pin 14 and
C7/R6 near pin 13, and keep the indicator and output wiring toward J1/J3.
These are good engineering practice; they are not measured beyond the explicit
requirements in this statement.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, R4, R7, U1.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.4 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 12 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
