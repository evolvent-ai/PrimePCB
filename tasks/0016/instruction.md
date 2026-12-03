# Dual-gyrator two-band equalizer: place and route the 72 x 36 mm board

`/app/design.kicad_pcb` is an unfinished two-layer KiCad 9 board for a single-supply
bass/treble equalizer that mounts in a stepped plastic housing. The board outline and
the three connectors J1, J2 and J3 are already in their final positions. The other 29
components sit on a staging area outside the board outline, and the board has no
tracks, vias or zones yet. Finish the board in place: put every movable component on
the board, route all nets, and meet the electrical, mechanical, manufacturing and
layout requirements below.

## Circuit

All pad nets are already assigned in the board file. Keep them unchanged.

- **Supply and return.** J1 pin 1 is the supply input (/VCC, nominally 9 V). J1 pin 2,
  J2 pin 2 and J3 pin 2 are the common return /0. C90 and C91 (100 nF) are local
  bypass capacitors for IC1 and IC2 (both LM358, DIP-8; pin 8 is V+, pin 4 is V-).
- **Input buffer.** The signal enters on J2 pin 1 (/IN). It is AC-coupled by C2 to /GATE.
  R11 (1 M) biases /GATE from /VREF. Q1 (2N7002, SOT-23; pin 1 gate, pin 2 source,
  pin 3 drain) is a source follower with its drain on /VCC and its source load R3
  (10 k) to /0. C1 (10 uF) couples /SOURCE to /COUPLED, and R2 (10 k) feeds /SUM_PLUS.
- **Midpoint reference.** R4 and R5 (100 k each) divide /VCC to /BIAS_DIV, which drives
  IC1 pin 5. IC1's second channel (pins 6 and 7) buffers it into the reference /VREF.
- **Summing and output amplifier.** IC1 pins 1 to 3 form the summing amplifier: pin 3
  /SUM_PLUS, pin 2 /SUM_MINUS, pin 1 /DRIVE. R90 (1 M) returns /SUM_PLUS to /VREF. R6
  (47 ohm) joins /DRIVE to /FEEDBACK. R1 (10 k) and the compensation capacitor C10
  (100 pF) both connect /SUM_MINUS to /FEEDBACK. C3 (10 uF) is the output coupling
  capacitor from /FEEDBACK to /OUT on J3 pin 1.
- **Band controls.** RV1 (treble) and RV2 (bass) are 10 k Bourns 3296W vertical
  trimmers. Pin 1 of each is on /SUM_PLUS, pin 3 on /SUM_MINUS, and the wiper (pin 2)
  is on /TREBLE_W or /BASS_W respectively.
- **Gyrators.** IC2 forms two simulated-inductor branches. Bass: C8 (1 uF, /BASS_W to
  /BASS_CAP), C7 (1 uF, /BASS_CAP to /BASS_PLUS), R9 (2.2 k, /BASS_MID to /BASS_PLUS),
  IC2 pin 3 /BASS_PLUS, follower output on pins 1 and 2 (/BASS_BUFFER), C9 (1 uF,
  /BASS_MID to /BASS_BUFFER) and R10 (2.2 k, /VREF to /BASS_MID). Treble: C4 (10 nF,
  /TREBLE_W to /TREBLE_PLUS), R7 (2.2 k, /TREBLE_MID to /TREBLE_PLUS), IC2 pin 5
  /TREBLE_PLUS, follower output on pins 6 and 7 (/TREBLE_BUFFER), C6 (100 nF,
  /TREBLE_CAP to /TREBLE_BUFFER), C5 (100 nF, /TREBLE_MID to /TREBLE_CAP) and R8
  (2.2 k, /VREF to /TREBLE_MID).

Keep the circuit exactly as given: the same components, values, footprints, pins and
nets, with no added parts. Your job is the physical implementation. Leave every
footprint and pad unlocked, as in the starting board: a KiCad lock flag changes
the saved footprint definition and counts as a footprint change.

## Board, coordinates and fixed connectors

- **Outline.** The rectangle (100, 100) to (172, 136) mm in KiCad coordinates (x right,
  y down) is 72 x 36 mm. The board is two copper layers (F.Cu, B.Cu), 1.6 mm thick.
  The rear edge is y = 100. Keep the outline, layer set and board thickness unchanged.
- **Mechanical frame.** Housing and height values below use CAD X = KiCad x,
  CAD Y = -(KiCad y), and Z = 0 at the top copper surface. The board bottom is at
  Z = -1.6.
- **Fixed connectors.** These are 1x02 2.54 mm vertical pin headers on F.Cu, rotated 90
  degrees. In each, pin 2 lies 2.54 mm in +x from pin 1. Do not move, rotate or flip
  them.

| Connector | Function | Pin 1 position | Pin 1 / pin 2 |
|---|---|---|---|
| J2 | signal input | (104.0, 104.0) | /IN / /0 |
| J1 | supply input | (150.0, 104.0) | /VCC / /0 |
| J3 | signal output | (164.0, 104.0) | /OUT / /0 |

- **Mating plugs.** Each connector receives a 2-way 2.54 mm crimp housing (outline up
  to 2.60 x 5.14 mm, Z 2.5 to 14.5). The plug has 1.70 mm of finger-grip margin on
  every side, and two 24 AWG wires (outer diameter up to 1.3 mm) exit vertically to
  Z 21.0 with a bend radius of at least 6.5 mm. Each connector's static access box
  is therefore local X -3.0 to +3.0 and local Y -5.54 to +3.00 (centred on the
  midpoint between the two pins), Z 1.0 to 21.0, measured from pin 1 in the
  connector's local frame. These boxes are listed again under "Manufacturing and
  assembly requirements". Only this final static box counts; plug insertion motion
  and cable paths are not assessed.

## Housing and assembly space

The board sits in a closed, stepped housing. Its walls, floor and lids are 2.0 mm
thick, and its outside spans x 97.5 to 174.5, y 97.5 to 138.5, Z -9 to 24. There are
no mounting posts: the board is held by external side rails that are not modelled.
Any contact between the board or a component and the housing is a failure. The free
assembly space, in board coordinates, is the union of:

| Region | x (mm) | y (mm) | Z (mm) |
|---|---|---|---|
| High cavity (rear) | 99.5 to 172.5 | 99.5 to 114.0 | -7.0 to +22.0 |
| Low cavity (front) | 99.5 to 172.5 | 114.0 to 136.5 | -7.0 to +4.5 |
| Adjustment slot through the high lid | 112.0 to 145.0 | 105.0 to 109.0 | 22.0 to 24.0 |
| Tool space above the slot | 112.0 to 145.0 | 105.0 to 109.0 | 24.0 to 30.0 |

The high lid spans Z 22 to 24 and the low lid spans Z 4.5 to 6.5. A step wall
separates them at y 114 to 116. Keep at least 0.3 mm between the housing and the
board, every component body and lead, and every access box. The housing dimensions
already include this tolerance budget: XY placement 0.10 + outline 0.15 + model
0.05 = 0.30 mm, and Z model 0.05 + seating 0.15 + lid position 0.10 = 0.30 mm.
Component bodies, including their leads, may touch each other and the board but
must not interpenetrate (no overlapping solid volume); courtyards must still not
overlap. The 0.3 mm clearance applies only to the housing and to the connector
and trimmer access boxes described below.

### Component heights (from the 3D models)

| Part | Body Z above its mounting side | Above the body | Leads below the board |
|---|---|---|---|
| 3296W trimmer (RV1, RV2) | 0 to 10.03 | adjustment screw 10.03 to 11.05 | to Z -6.02 |
| DIP-8 (IC1, IC2) | 0 to 3.68 | - | to Z -3.3 |
| 1x02 pin header (J1 to J3) | plastic 0 to 2.6 | pins to 8.54 | to Z -3.0 |
| SOT-23 (Q1) | 0 to 1.2 | - | - |
| 1210 capacitor (C1, C3) | 0 to 2.5 | - | - |
| 0805 capacitor | 0 to 1.25 | - | - |
| 0805 resistor | 0 to 0.45 | - | - |

### Component plan-view envelopes (from the 3D models)

The extents below are the plan-view outline of each assembled body together with
its leads, terminals and screw, in the footprint's own KiCad frame (x right,
y down, origin at the footprint anchor, 0 degrees, top side). Rotate them with
the footprint; on B.Cu they are mirrored with the footprint (local y reversed).
They are not the same as the F.Fab or courtyard drawings embedded in the
footprints. The extents are the physical solid outline. Housing, collision and access-box checks use the same
component solids in 3D, with the heights given above.

| Part | Anchor | Envelope x (mm) | Envelope y (mm) | Notes |
|---|---|---|---|---|
| SOT-23 (Q1) | package centre | -1.25 to 1.25 | -1.50 to 1.50 | plastic body x -0.70 to 0.70; gull-wing leads reach x -1.25 (pins 1, 2 at y -0.95, +0.95) and x +1.25 (pin 3 at y 0) |
| 0805 resistor | centre | -1.00 to 1.00 | -0.60 to 0.60 | terminations included |
| 0805 capacitor | centre | -1.00 to 1.00 | -0.625 to 0.625 | terminations included |
| 1210 capacitor (C1, C3) | centre | -1.60 to 1.60 | -1.25 to 1.25 | terminations included |
| DIP-8 (IC1, IC2) | pin 1 | -0.127 to 7.747 | -0.825 to 8.445 | body x 0.63 to 6.99; lead shoulders reach x -0.127 and 7.747 at each pin row (pins at y 0, 2.54, 5.08, 7.62) |
| 3296W trimmer (RV1, RV2) | pin 1 | -7.305 to 2.225 | -2.41 to 2.42 | rectangular body with small corner chamfers; pins 2 and 3 at x -2.54 and -5.08; screw inside the body outline |
| 1x02 pin header (J1 to J3) | pin 1 | -1.27 to 1.27 | -1.27 to 3.81 | before the fixed 90-degree rotation; pin 2 at local y +2.54 |

Below the board, the through-hole leads stay within these plan-view envelopes:
DIP-8 leads x -0.13 to 7.75, y -0.23 to 7.85 down to Z -3.3; trimmer pins x -5.33
to 0.26, y -0.26 to 0.26 down to Z -6.02; header pins x -0.32 to 0.32, y -0.32 to
2.86 (pre-rotation) down to Z -3.0. These lead dimensions carry the 0.01 mm
projection tolerance of the models; the envelope table above does not.

Consequences:
- Under the low lid, a top-side body may be at most 4.5 - 0.3 = 4.2 mm tall. Both DIP
  op-amps and all SMD parts fit there, but the trimmers (11.05 mm) and pin headers
  (8.54 mm) must stay in the high cavity (y < 114), including their whole bodies.
- A bottom-side part occupies Z -1.6 down to -1.6 minus its height. The floor of the
  space is Z -7.0, so every SMD part and a DIP-8 may be mounted on B.Cu if it stays
  0.3 mm clear of the floor. RV1 and RV2 must stay on F.Cu, because a bottom-mounted
  trimmer would leave the assembly space. Any other movable part may change side if
  it still fits.

### Trimmer adjustment access

RV1 and RV2 are adjusted with a screwdriver through the lid slot. Each trimmer has a
static access column: a 3 x 3 mm square column centred on its adjustment screw,
reaching from the screw top (Z 11.05) to Z 30. The local box is listed under
"Manufacturing and assembly requirements". In KiCad coordinates the screw centre is
offset from pad 1 by (+0.955, +1.14) mm at 0 degrees, or by (-0.955, -1.14) mm at
180 degrees. With the 4.0 mm slot, the 3.0 mm column and 0.3 mm clearance on each
side, each screw centre must lie within x 113.8 to 143.2 and y 106.8 to 107.2. Each
column must also keep 0.3 mm from every other component, including the other
trimmer.

## Electrical performance

Electrical simulation uses the frozen component models with nominal R/L/C generated from the submitted board's actual copper geometry. Native DRC and zero unconnected items independently verify physical copper connectivity. Simulation uses
behavioural models of the LM358, the 2N7002 and the trimmers. Every quantity below
must fall within its inclusive limits. The test conditions are as follows:

- Supply: J1 pin 1 relative to /0 at the voltage listed. The source is a voltage
  generator with 1 k source resistance driving J2 pin 1. The load is 10 k from J3
  pin 1 to /0. All values are nominal at 27 C.
- Control settings: each trimmer has a position p. Pin 1 to wiper is 10 k x (1 - p)
  and wiper to pin 3 is 10 k x p, with a minimum of 0.1 ohm. Bass is RV2 and treble is
  RV1. Small p means boost and large p means cut.
- Gain at f Hz (gain_f) is |V(J3 pin 1)| divided by the generator's open-circuit
  voltage, from AC small-signal analysis.
- Signal cases drive a 50 mV peak sine at the listed frequency and describe the
  settled periodic steady state. output_amplitude is the steady-state peak-to-peak
  voltage at J3 pin 1. buffer_bias, reference and source_bias are the steady-state
  average voltages of IC1 pin 1, /VREF and Q1's source. buffer_min and buffer_max
  are the lowest and highest steady-state voltages of IC1 pin 1.

| Case | Supply (V) | Bass p | Treble p | gain_10 | gain_100 | gain_1000 | gain_3300 | gain_10000 |
|---|---|---|---|---|---|---|---|---|
| bass_boost | 9 | 0.05 | 0.5 | 0.976-1.1 | 2.473-2.787 | 0.94-1.059 | 0.874-1.111 | 0.861-1.095 |
| bass_cut | 9 | 0.95 | 0.5 | 0.802-0.904 | 0.349-0.393 | 0.915-1.031 | 0.866-1.101 | 0.851-1.082 |
| treble_boost | 9 | 0.5 | 0.05 | 0.885-0.997 | 0.931-1.049 | 1.154-1.3 | 2.311-2.941 | 1.152-1.465 |
| treble_cut | 9 | 0.5 | 0.95 | 0.883-0.995 | 0.927-1.045 | 0.746-0.84 | 0.327-0.415 | 0.638-0.811 |
| flat | 9 | 0.5 | 0.5 | 0.884-0.996 | 0.929-1.047 | 0.928-1.045 | 0.87-1.106 | 0.856-1.088 |
| both_boost | 9 | 0.05 | 0.05 | 0.978-1.101 | 2.479-2.794 | 1.173-1.322 | 2.323-2.956 | 1.159-1.473 |
| both_cut | 9 | 0.95 | 0.95 | 0.801-0.903 | 0.348-0.392 | 0.733-0.826 | 0.326-0.414 | 0.635-0.807 |
| low_supply | 7.5 | 0.05 | 0.05 | 0.978-1.101 | 2.479-2.794 | 1.173-1.322 | 2.323-2.956 | 1.159-1.473 |
| high_supply | 10.5 | 0.05 | 0.05 | 0.978-1.101 | 2.479-2.794 | 1.173-1.322 | 2.323-2.956 | 1.159-1.473 |

| Signal case | Supply (V) | Bass p | Treble p | Sine (Hz) | output_amplitude (V) | buffer_bias (V) | reference (V) | source_bias (V) | buffer_min, buffer_max (V) |
|---|---|---|---|---|---|---|---|---|---|
| bass_signal | 9 | 0.05 | 0.5 | 100 | 0.235-0.273 | 4.47-4.53 | 4.48-4.52 | 2.35-2.6 | 0.25-7.7 |
| treble_signal | 9 | 0.5 | 0.05 | 3300 | 0.234-0.273 | 4.47-4.53 | 4.48-4.52 | 2.35-2.6 | 0.25-7.7 |
| low_supply_signal | 7.5 | 0.05 | 0.05 | 100 | 0.235-0.274 | 3.72-3.78 | 3.73-3.77 | 1.6-1.85 | 0.25-6.2 |

## Layout guidance

- Only the return net /0 may carry a copper zone. A single /0 pour on B.Cu is
  recommended but not required. Every other net must be routed with tracks and vias.
- The sensitive nets are /BASS_PLUS, /BASS_W, /GATE, /SUM_MINUS, /SUM_PLUS,
  /TREBLE_PLUS, /TREBLE_W and /VREF. Keep the high-impedance gate, reference, summing
  and gyrator loops short and local. The trimmer adjustment columns must fit through the lid slot and remain accessible within the stated clearance limits.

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

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 12 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

RV1 and RV2 must share the lid adjustment row: footprint Y coordinates within 0.15 mm and orientations 0 or 180 degrees within 0.5 degrees.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
