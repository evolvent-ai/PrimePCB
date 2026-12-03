# Compact reference-tracking supply and dual-domain logic interface

`/app/design.kicad_pcb` is an unfinished two-layer interface module. Its circuit
contains a reference-tracking field supply and two logic-level translators;
the USB bridge is external and enters through J1/J3.

- U2 (MCP6041-I/SN, SOIC-8) is the error amplifier. Pin 3 senses PSENSE
  (R11 1 k from TRACK), pin 2 senses NSENSE (R12 1 k from VREF), pin 6 drives
  OA, R13 1 k feeds BASE, pin 7 is V5, pin 4 is ground `/0`. Pins 1, 5 and 8 have
  no connection.
- T1 (BC807-40, SOT-23) is the PNP pass transistor: base pin 1 BASE, emitter
  pin 2 V5, collector pin 3 TRACK. TRACK follows the external field reference VREF.
- R16 22 k biases VREF to V33 when no field reference is connected. R14 and R15
  (300 ohm each) are TRACK bleeders to ground. C7 100 nF decouples V5; C8 and C9
  100 nF decouple TRACK; C5 and C6 100 nF decouple V33.
- U3 and U4 are SN74AXC2T45DCUR (VSSOP-8) translators with DIR (pin 5) grounded.
  U3: pin 1 VCCA = TRACK, pins 2/3 = TX/RTS (field outputs), pins 7/6 = TXH/RTSH
  (host inputs), pin 8 VCCB = V33. U4 is wired the opposite way: pin 1 VCCA = V33,
  pins 2/3 = RXH/CTSH (host outputs), pins 7/6 = RX/CTS (field inputs), pin 8
  VCCB = TRACK. Do not exchange the TRACK and V33 domains.
- J1 (1x3 2.54 mm header): 1 V5, 2 ground, 3 V33. J3 (1x5 host header): 1 TXH,
  2 RTSH, 3 RXH, 4 CTSH, 5 ground. J2 (1x6 field header): 1 VREF, 2 TX, 3 RTS,
  4 RX, 5 CTS, 6 ground.
- Board net names carry a leading slash (`/TRACK`, `/V33`, `/V5`, `/VREF`, ...);
  ground is `/0`.

## Board, coordinates and fixed connectors

Coordinates use KiCad board millimetres (X right, Y down). The fixed outline is
a 34.0 mm x 30.0 mm rectangle from (100, 100) to (134, 130), 1.6 mm thick FR-4
(+/-0.16 mm), two copper layers. The connectors are fixed at orientation 0 on
the front side, pin 1 at the stated position and further pins every 2.54 mm in +Y:
- J1 at (103.00, 103.60): pins at Y 103.60, 106.14, 108.68.
- J3 at (103.00, 116.30): pins at Y 116.30 ... 126.46.
- J2 at (131.00, 108.65): pins at Y 108.65 ... 121.35.
Header plastic bodies are 2.54 mm wide and 2.54 mm tall (top at Z = 2.54 mm in
the frame below); the mating pins end at Z = 8.54 mm and the pin tails
extend 3.0 mm below the board top surface (to Z = -3.0 mm).

## Housing and permitted assembly space

For mechanical requirements, a 3-D frame uses X = board X, Y = -(board Y) and
Z = 0 at the PCB top copper surface (PCB bottom at Z = -1.6). The board floats in
a closed housing (wall, floor and lid 1.5 mm thick):
- Cavity: board X 99.0 to 135.0, board Y 99.0 to 131.0 (1.0 mm all round the
  outline); floor at Z = -4.0 (2.4 mm below the board bottom); lid underside at
  Z = +3.0 (3.0 mm above the board top).
- A solid lid boss (stiffening and label block, housing material) hangs from
  the lid underside down to Z = +1.0 over board X 107.0 to 127.0 and board Y
  114.0 to the cavity wall (Y 131.0). It is not permitted assembly space; front-side
  bodies must keep the 0.75 mm housing clearance from it, so the area beneath it
  is usable only from the back side.
- A solid lid screw post (housing material) also hangs from the lid underside
  down to Z = +1.0 over board X 121.4 to 127.0 and board Y 99.0 (cavity wall)
  to 105.5. Like the boss, it is not permitted assembly space and front-side
  bodies must keep the 0.75 mm housing clearance from it.
- The floor carries a solid cable-channel cover (housing material) whose top is
  at Z = -2.6 (1.0 mm below the board bottom) over the whole cavity footprint,
  except for these openings down to the floor (Z = -4.0):
  a component pocket over board X 106.6 to 125.4, Y 115.1 to 121.0, and
  pin-tail reliefs J1 X 100.73-105.27, Y 101.33-110.95; J3 X 100.73-105.27,
  Y 114.03-128.73; J2 X 128.73-133.27, Y 106.38-123.62. The cover is not
  permitted assembly space.
- The lid has two full-length connector slots: board X 99.0 to 107.0 (J1/J3) and
  X 127.0 to 135.0 (J2), spanning cavity Y. Only these slots and the cavity are
  permitted assembly space; above the lid the permitted space is the two slot
  prisms up to Z = +22.5.
- Each header mates with a 2.54 mm single-row crimp socket housing (at most
  2.70 mm wide, (2.54 x pins + 0.50) mm long and 14.20 mm tall) whose
  underside seats on the header plastic body at Z = 2.54 mm, so its top is at
  most Z = 16.74 mm; the vertical wire exit is reserved up to Z = 21.0 mm.
  Wires are 22-30 AWG. The plug, a straight
  wire exit, finger/tool grip space of 1.25 mm on every side and 0.20 mm
  position tolerance form a reserved access box from Z = 1.0 mm to
  Z = 21.0 mm. In board
  coordinates these are: J1 X 100.0-106.0, Y 100.60-111.68; J3 X 100.0-106.0,
  Y 113.30-129.46; J2 X 128.0-134.0, Y 105.65-124.35.
- Keep at least 0.75 mm between any component body (including leads) or access
  box and the housing, and at least 0.75 mm between an access box and every
  other connector's or component's body; these are 3-D distances. Each box
  begins only 1.0 mm above the board and every component here is taller than
  0.25 mm, so a front-side body inside a box footprint always fails; keeping
  0.75 mm in X/Y from the box footprint is always sufficient. Front-side
  bodies (at most 1.75 mm tall) fit under the lid but not under the boss.
  Outside the component pocket a back-side body would need to be at most
  0.25 mm tall to keep 0.75 mm from the cover, which none of these parts is, so
  back-side bodies must lie in the pocket. Inside it a back-side body may be
  at most 1.65 mm tall (modelled height) so that it keeps 0.75 mm to the floor
  (this excludes the SOIC-8 from the back side); keeping its plan outline at
  least 0.75 mm inside the pocket edges is always sufficient.
- Modelled body envelopes used for these clearances (X x Y x height at
  orientation 0, including leads):
  SOIC-8 6.0 x 4.9 x 1.75; VSSOP-8 3.1 x 2.0 x 0.85; SOT-23 2.5 x 3.0 x 1.2;
  0805 resistor 2.0 x 1.2 x 0.45; 0805 capacitor 2.0 x 1.25 x 1.25.
  The 0.75 mm clearance already includes the allowance for maximum
  manufactured package size, board thickness and fabrication/assembly
  tolerances; footprint courtyards must also not overlap (the SOIC-8 and
  VSSOP-8 courtyards in the board extend 2.80 mm and 1.40 mm from the part
  centre along the pin-row direction so that they cover the maximum package
  size plus placement tolerance).

## Silkscreen

Native manufacturing silkscreen limits apply. Independent reference readability and cosmetic component rows do not determine acceptance.

## Circuit classification and placement intent

`/0` is the only plane/return net. VREF, NSENSE, PSENSE, OA, BASE and TRACK
are the sensitive reference-loop nets. Keep R11, R12 and R13 close to U2 and T1,
keep the sense nodes away from TX/RTS and from the R14/R15 bleeder return, put
C7 at the V5 side of U2/T1, place C8 at the U3 TRACK pin and C9 at the U4 TRACK

## Electrical requirements

The circuit, component values, footprints and pin-to-net assignments are frozen.
Your board's frozen circuit and geometry-derived nominal R/L/C are simulated at 27 C against
the following requirements; every limit below is tested.

Operating conditions: V5 (J1.1) any value from 4.75 to 5.25 V; V33 (J1.3) 3.3 V
unless stated otherwise; the field reference is applied to J2.1 from a source
with 5 ohm internal resistance at 0.7 V, 1.8 V or 3.3 V, optionally also loaded
by 1 kohm to ground at J2.1. Logic inputs (TXH/RTSH from 0 to 3.3 V, RX/CTS from
0 to the reference voltage) switch at up to 2 kHz with 2 ns edges. Unless stated
otherwise each logic output (TX, RTS, RXH, CTSH) is loaded by 47 kohm in
parallel with 15 pF to ground.

1. TRACK regulation in steady state (at least 9 ms after power-up and at
   least 9 ms after any step of the reference between the values above),
   including with V33 off and with an extra 1 kohm load from TRACK to ground:
   - TRACK average within 15 mV of the nominal reference value;
   - |TRACK - V(J2.1)| at most 10 mV at every instant;
   - TRACK peak-to-peak ripple at most 15 mV;
   - T1 dissipation, (V5 - TRACK) x I(V5), at most 75 mW at every instant.
2. Logic levels with 47 kohm loads: TX and RTS high level from 0.10 V below to
   0.03 V above the reference value (they are TRACK-domain outputs); RXH and
   CTSH high level from 3.20 V to 3.33 V; every low level from -0.02 V to 0.10 V.
   With the reference at 3.3 V and every logic output loaded by 1 kohm in
   parallel with 15 pF, every high level is 2.70 V to 3.33 V and every low
   level -0.02 V to 0.60 V.
3. Average V5 supply current (mA, for any V5 in range):
   - reference 0.7 V, 47 kohm loads: 4.401 to 5.039;
   - reference 1.8 V, 47 kohm loads (with or without the 1 kohm load on J2.1):
     11.316 to 12.910;
   - reference 1.8 V plus the extra 1 kohm TRACK load: 13.008 to 14.836;
   - reference 3.3 V, 47 kohm loads: 20.746 to 23.645;
   - reference 3.3 V, 1 kohm logic loads: 23.782 to 27.101.
4. Host-supply-off isolation: with V33 at 0 V and the reference at 1.8 V, each
   of TX, RTS, RXH and CTSH, pulled up to 3.3 V through 1 kohm (in addition to
   its 47 kohm load), stays between 3.20 V and 3.31 V, i.e. the translators do
   not load these pins; requirement 1 still applies.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.75 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 10 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
