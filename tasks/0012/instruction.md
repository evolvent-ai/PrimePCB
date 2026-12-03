# Three-channel LED buck driver: compact placement and routing

Complete the placement and routing of a three-channel constant-current LED buck
driver in `/app/design.kicad_pcb`. The board contains three AL8805 hysteretic
buck controllers (SOT-23-5), 0.3 ohm high-side current-sense resistors (0805),
100 uH Bourns SRN6045TA inductors, B160 SMA freewheel Schottky diodes, 10 uF
1210 input capacitors and 4.7 uF 1210 output capacitors, plus five fixed pin
headers. Every pad already carries its net; no tracks, vias or zones exist yet
and the movable parts sit in an arbitrary, unaligned arrangement.

## Circuit

For each channel x = 1, 2, 3:
- U<x> pin 5 = /VCC, pin 4 = SET (net /LED<x>P), pin 1 = /SW<x>,
  pin 2 = ground /0, pin 3 = /CTRL<x>.
- R<x> (sense resistor) between /VCC and /LED<x>P.
- L<x> between /SW<x> and /LED<x>N.
- D<x> cathode (pad 1) on /VCC, anode (pad 2) on /SW<x>.
- Output capacitors C1, C3, C5 across /LED1P-/LED1N, /LED2P-/LED2N,
  /LED3P-/LED3N respectively.
- Input capacitors C2, C4, C6 across /VCC and /0, one per channel.

The supply is 12-20 V and each channel regulates about 0.33 A into an external
LED string connected between LED<x>P and LED<x>N. Channels are switched by
their CTRL inputs and must operate independently of each other.

## Board, housing and connectors

KiCad coordinates in mm, Y pointing down; housing Z is measured from the board
top (component) surface, positive upwards.
- Fixed board outline: rectangle (100,100)-(160,130), 60 x 30 mm, 1.6 mm
  thick, two copper layers. Do not change the outline, stackup or thickness.
- Housing: open-top tray with 1.0 mm walls and floor. Inner cavity X 99-161,
  Y 99-131; inner floor at Z = -4.6 mm; wall top at Z = +12 mm.
- Permitted assembly space: X 99.5-160.5, Y 99.5-130.5, Z -4.1 to +22 mm.
- Fixed connectors (position = pad 1 centre, KiCad footprint rotation):
  - J1 1x02 at (103,104), 0 deg: pad 1 /VCC, pad 2 /0 (at +2.54 mm Y).
  - J2 1x04 at (103,113.5), 0 deg: pads 1-4 = /CTRL1, /CTRL2, /CTRL3, /0 at
    2.54 mm pitch towards +Y.
  - J3, J4, J5 1x02 at (124,126.5), (140,126.5), (156,126.5), 270 deg:
    pad 1 = /LED<x>P, pad 2 = /LED<x>N (at -2.54 mm X).
- Connector access volumes (mating plug plus vertical wire exit) are listed in
  the requirements section below in footprint-local coordinates. For the fixed
  poses they occupy, at Z +1 to +21 mm: X 100-106 / Y 101-109.54 (J1),
  X 100-106 / Y 110.5-124.12 (J2), and Y 123.5-129.5 with X 118.46-127,
  134.46-143 and 150.46-159 (J3, J4, J5). No other component body may come
  within 0.3 mm of these volumes.
- Component bodies (plan size, height above the mounting face): inductor
  6.0 x 6.0 mm, 4.2 mm; 1210 capacitor 3.2 x 2.5 mm, 2.5 mm; SMA diode
  5.0 x 2.7 mm, 2.22 mm; SOT-23-5 about 2.8 x 2.9 mm including leads, 1.55 mm;
  0805 resistor 2.0 x 1.2 mm, 0.45 mm; pin headers 8.54 mm tall with leads
  3.0 mm below the mounting face. Bodies of the movable parts are centred on their footprints.
  Footprint courtyards are approximately: inductor 7.0 x 6.5, SMA 7.0 x 3.5,
  SOT-23-5 4.1 x 3.4, 1210 4.6 x 3.2, 0805 3.4 x 1.9 mm. Components must not
  interpenetrate each other or the PCB, and courtyards must not overlap.

## Placement

- Keep J1-J5 exactly where they are. Cosmetic row alignment and cardinal component orientation do not determine acceptance.
- Engineering guidance: keep each switching loop (input capacitor, diode,
  inductor and SW pin) tight, keep SW copper small, and connect each sense
  resistor directly between /VCC and its SET pin, away from switch-node copper.

## Routing and manufacturing

- Copper zones are allowed only on the ground net /0 (for example a ground
  plane on the bottom layer). /VCC, the SW nets and the LED nets must be
  carried by tracks; size the shared /VCC distribution for three channels of
  about 0.33 A each.
- Sensitive nets: /CTRL1-/CTRL3, /LED1P-/LED3P (SET/sense) and /SW1-/SW3.
- The finished board must pass KiCad DRC with zero violations and zero
  unconnected items, keep the original schematic connectivity, and keep all
  parts and access volumes inside the permitted assembly space with the
  clearances stated here.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, J4, J5.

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
