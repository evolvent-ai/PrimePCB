# Compact A3967 microstepping driver module: complete the PCB

Complete the placement and routing of a two-layer stepper-driver module built
around an Allegro A3967SLB (IC1, SOIC-24W) two-phase microstepping translator
with dual fixed-off-time PWM current choppers. The unfinished board in
`/app/design.kicad_pcb` already contains every component, value, footprint,
pad net, the board outline, the stackup and the fixed parts. Edit only that file.

## Circuit (frozen; for orientation only)

- IC1 A3967SLBTR-T. Pins: 1 REF, 2 RC2, 3 SLEEP, 4 OUT2B, 5 VBB2, 6/7/18/19
  GND, 8 SENSE2, 9 OUT2A, 10 STEP, 11 DIR, 12 MS1, 13 MS2, 14 VDD, 15 ENABLE,
  16 OUT1A, 17 SENSE1, 20 VBB1, 21 OUT1B, 22 RESET, 23 RC1, 24 PFD.
- Current sense: R2 0.75 ohm (net /SENSE1, IC1.17) and R1 0.75 ohm (/SENSE2,
  IC1.8), both returning to /0.
- Off-time networks: R4 20k + C5 680p on /RC1 (IC1.23); R3 20k + C4 680p on
  /RC2 (IC1.2), both to /0.
- Reference: R16 Bourns 3296W 10k trimmer, pin 1 /VCC, wiper pin 2 /VREF
  (IC1.1), pin 3 /REF_LOW to R5 2.49k to /0.
- Decay: R12 10k /VCC to /PFD, R17 6.8k /PFD to /0, /PFD also on J4.4 and IC1.24.
- Logic defaults: R14 (/MS1), R10 (/MS2), R11 (/SLEEP), R15 (/RESET) 10k
  pull-ups to /VCC; R13 10k pull-down /ENABLE to /0.
- Bypass: C3 47 uF 25 V is the shared /VM bulk reservoir. C1 0.1 uF is the local VBB2 bypass at IC1.5, returning to IC1.6. C2 1 uF bypasses /VCC.
- Ports: J1 (1 /VM, 2 /VCC, 3 /0); J2 (1 /OUT1A, 2 /OUT1B, 3 /OUT2A, 4 /OUT2B);
  J3 (1 /STEP, 2 /DIR, 3 /MS1, 4 /MS2, 5 /0); J4 (1 /ENABLE, 2 /RESET,
  3 /SLEEP, 4 /PFD, 5 /0).
- Net-level constraints that must remain true: every pin keeps its listed net;
  /VM, /VCC and /0 are three distinct nets; the four motor outputs are four
  distinct nets; /SENSE1 and /SENSE2 are distinct; /RC1 and /RC2 are distinct.
  Values and footprints are those already on the board.
- STEP and DIR inputs: J3.1 /STEP and J3.2 /DIR connect directly to IC1.10
  and IC1.11 with no series resistor and no on-board pull-down, so they have no
  default level. They must always be actively driven by an external logic source
  that shares /0 (J3.5/J4.5) and the same VCC domain, from a low-impedance
  push-pull output: high >= 0.7 x VCC, low <= 0.3 x VCC, within -0.3 V to 7 V.
  STEP high and low times are each at least 1 us; DIR, MS1 and MS2 are stable
  at least 200 ns before and after each STEP rising edge; wait at least 1 ms after
  SLEEP goes high before stepping; hold STEP low while VCC rises. A floating STEP
  or DIR is outside the supported use. These are usage conditions of the frozen
  circuit, not extra layout tasks.

## Board and fixed parts

Coordinates are KiCad board coordinates in mm (X right, Y down); rotations are
KiCad footprint angles.

- Outline: rectangle (100, 100) to (156, 140), 56 x 40 mm. Do not change it.
- Board construction (already declared as the board stackup; keep it unchanged):
  1.6 mm finished thickness, two copper layers. From top: F.Mask solder mask
  0.01 mm, F.Cu copper 0.035 mm, FR4 core 1.51 mm (epsilon_r 4.5, loss tangent
  0.02), B.Cu copper 0.035 mm, B.Mask solder mask 0.01 mm; silkscreen and paste
  on both sides; no special copper finish and no dielectric constraints.
- Fixed footprints (position, rotation, front side): J1 (103, 114) 0 deg;
  J2 (153, 112.5) 0 deg; J3 (114, 137) 90 deg; J4 (132, 137) 90 deg;
  R16 (124, 103.5) 0 deg.
- Every other footprint may be moved and rotated and may
  be placed on either side if all mechanical limits below are met.

## Housing, component bodies and assembly

Mechanical frame: X = board X, mechanical Y = -(board Y), Z = 0 at the board
top surface, board bottom at Z = -1.6.

- Housing: open-top tray with 1 mm walls and a 1 mm floor. Inner cavity spans
  board X 96 to 160 and board Y 96 to 144; floor top at Z = -6.82; walls rise
  to Z = 18; the top is open.
- Permitted assembly space: board X 96.6 to 159.4, board Y 96.6 to 143.4,
  Z -6.22 to +27.5. The board, all component bodies and leads, and all
  connector/adjustment access boxes must lie inside it.
- Graded component bodies, including leads and terminations, lie within these
  boxes in the footprint's own frame: origin at the footprint anchor, x and y
  as in the KiCad footprint editor (y down, before rotation), z outward from
  the mounting surface (negative = below it, through the board). Parts on the
  back side are mirrored like their footprints, z measured away from the bottom
  surface.
  - IC1 (SOIC-24W): x -5.15..5.15, y -7.70..7.70, z 0..2.75.
  - 0805 resistors: x -1.00..1.00, y -0.60..0.60, z 0..0.45.
  - 0805 capacitors: x -1.00..1.00, y -0.625..0.625, z 0..1.25.
  - C3 (6.3 x 5.8 electrolytic): x -3.90..3.90, y -3.30..3.30, z 0..5.80;
    outside x -3.30..3.30 only the two terminal tabs (|y| <= 0.35) remain; the
    can is 6.3 mm in diameter.
  - R16 (3296W, pin 1 at the anchor, pins 2 and 3 at x -2.54 and -5.08):
    x -7.305..2.225, y -2.41..2.42, z 0..11.05 for the body and z -6.02..0
    for the leads.
  - J1, J2, J3/J4 headers (pin 1 at the anchor, pins every 2.54 mm toward +y):
    x -1.27..1.27, y -1.27..6.35 / 8.89 / 11.43, z 0..8.54 for the body and
    pins, z -3.0..0 for the tails.
- Fabrication and assembly requirements carried by the clearance figure below:
  hole true position +/-0.10 mm; routed outline +/-0.10 mm; board located in
  the tray within 0.10 mm; SMD placement +/-0.10 mm; body lift on solder at
  most 0.10 mm; 0805 parts at most 2.2 x 1.45 mm, resistors at most 0.55 mm
  and capacitors at most 1.45 mm high; C3 within the Panasonic FK size-D
  limits (can 6.3 +/-0.5 mm, base 6.6 +/-0.2 mm, 7.8 mm maximum over
  terminals, 5.8 +/-0.3 mm high); R16 within +/-0.25 mm of the listed body;
  IC1 at most 10.63 x 15.60 x 2.65 mm. R16 leads are trimmed to protrude at
  most 4.4 mm below the board bottom; header tails are 3.0 +/-0.25 mm.
  The courtyards on the board already contain each part's maximum outline, so
  native courtyard rules carry the part-to-part tolerance.
- Mating harness: J1-J4 mate with straight single-row 2.54 mm crimp housings
  (Harwin M20-106 series, 3/4/5 ways, at most 2.54 n + 0.5 mm long, 3.1 mm
  wide and 14.2 mm tall) with M20-118 crimp contacts on 22-30 AWG wire
  (insulation at most 1.6 mm). Plugs are inserted and withdrawn straight down
  and up; wires leave each housing top vertically through the open tray top,
  and any harness bend (inside radius at least 10 mm) starts above the
  permitted assembly space. Contacts are crimped and extracted off the board.
  Other plug styles are outside this design.
- Access boxes (exact local boxes are listed under the manufacturing and
  assembly requirements; for each header the box starting at Z 2.0 is the
  plug-and-wire box and the one starting at Z 10.9 is the grip box):
  - "plug-and-wire" boxes reserve each housing at its maximum size plus
    position tolerance (0.4 mm per side) from Z 2.0 up to Z 27.4, including
    the straight wire run;
  - "grip" boxes reserve 2 mm thick plier/finger jaws on both long sides of
    the housing from Z 10.9 up to Z 27.4, so low parts may sit beside a header
    but nothing taller than about 10.3 mm next to it;
  - the R16 adjustment box reserves the screwdriver approach above the trimmer
    from Z 11.15 to Z 27.4, 0.55 mm wider than the body on every side.
  Parts may sit under or beside an access box only if they keep the required
  clearance from it.

## Electrical function

The circuit formed by the component values and pad nets on your board must
satisfy these operating points. Fixture: each phase drives a 4 mH + 8 ohm
stationary winding; VM is supplied through a 0.1 ohm lead; ambient 27 C.
Trimmer setting is the fraction of R16's 10k from pin 1 to the wiper.
Unless stated, VM 12 V, VCC 5 V, setting 0.74, MS1 = MS2 = high, DIR high,
PFD from its divider, ENABLE pulled low, SLEEP and RESET pulled high (RESET
released after start-up).

- VREF (IC1.1): 1.98-2.02 V at setting 0.74; 1.439-1.468 V at 0.88;
  2.212-2.257 V at 0.68; 1.562-1.594 V at VM 9 V, VCC 3.3 V, setting 0.64.
- Held (home) position, each phase (peak / cycle mean): setting 0.74:
  0.2263-0.2451 A / 0.1697-0.2404 A; setting 0.88: 0.1645-0.1782 A /
  0.1233-0.1747 A; setting 0.68: 0.2528-0.2739 A / 0.1896-0.2686 A;
  VM 9 V, VCC 3.3 V, setting 0.64: 0.1786-0.1934 A / 0.1339-0.1897 A.
- Fixed off-time 11.8-13.0 us on both phases.
- Decay mode (held position, setting 0.74): with the PFD divider (mixed
  decay) each off-time contains a fast-decay interval, during which OUT1B is
  driven high, of 4.82-5.89 us; with PFD held low (fast decay) that interval
  is 12.2-15.0 us; with PFD held high (slow decay) OUT1B never exceeds 0.32 V.
- Microstepping at 500 steps/s, DIR high advancing phase A toward negative:
  full step (MS1 = MS2 = low) both phases at +/-0.197-0.253 A; half step
  (high/low) levels 0 (+/-0.01 A), +/-0.197-0.253 A and +/-0.283-0.353 A;
  quarter step (low/high) adds +/-0.102-0.141 A and +/-0.261-0.327 A; eighth
  step (high/high) adds +/-0.047-0.077 A, +/-0.153-0.201 A,
  +/-0.234-0.295 A and +/-0.278-0.347 A, following the A3967 sine table;
  DIR low reverses the sequence.
- ENABLE high, SLEEP low, or RESET held low: both winding currents remain
  below 10 uA peak-to-peak.
- In every case neither phase current exceeds 0.4 A.

## Design guidance (not separate acceptance items)

Place C1 and C3 close to VBB pins 5 and 20; return R1/R2 directly to the
driver ground pins; keep the RC, VREF, REF_LOW and PFD nodes away from the
four motor outputs; size motor-output and VM copper for at least 0.4 A.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, J4, R16.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.55 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 14 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
