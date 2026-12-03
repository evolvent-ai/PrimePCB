# Compact layout of a DC-servo instrumentation amplifier and filter chain

## Task

Complete the placement and routing of `/app/design.kicad_pcb`. The board carries a
fixed-netlist biopotential analog front end:
two cascaded RC/diode-clamped differential input stages, an INA321
instrumentation amplifier whose REF pin is driven by a TLC277 DC-servo
integrator, an MCP607 gain stage with a 20 kOhm Bourns 3296W gain trimmer, a
two-pole active filter followed by an RC output pole, a TL431 3.0 V reference
with a buffered mid-supply rail, a 1:20000 calibration divider and a
choke-filtered 5 V supply. The board is 1.6 mm thick with two copper layers
(F.Cu and B.Cu); its outline is the 72 mm x 54 mm rectangle from (100, 100) to
(172, 154) in KiCad coordinates (X right, Y down). In the unfinished board the
movable components are parked outside the outline and nothing is routed; every
component must end up on the board.

Circuit roles (net names are those already assigned to the pads):

- Input: J2 pin 1 = INP, pin 2 = INM, pin 3 = SHIELD. R2 (2 k) INP to N8 and
  R1 (2 k) INM to N7; R4 (2 k) N8 to N92 and R3 (2 k) N7 to N93. D1/D2 (BAV199)
  clamp N7/N8 between VMID and VA. C1 (10 n) N92-N93; C3/C2 (100 p) N92/N93 to
  VMID. R32 (2 k) biases SHIELD to VMID.
- U1 INA321: pin 3 +IN = N92, pin 2 -IN = N93, pin 1 = N10, pin 5 REF = SERVO,
  pin 6 output = IAOUT, pins 7/8 = VA, pin 4 = /0. R8 (10 k) IAOUT-N10 and
  R7 (10 k) N10-SERVO set the gain.
- IC2 TLC277: channel B is the DC servo (pin 6 = SERVO_IN, pin 7 = SERVO,
  pin 5 = VMID) with R9 (100 k) IAOUT-SERVO_IN and C6 (1 u) SERVO_IN-SERVO.
  Channel A buffers the mid-supply divider (pin 3 = REFDIV, pins 1/2 = VMID).
- IC1 MCP607: channel A gain stage (pin 3 = GAIN_IN, pin 2 = GAIN_FB, pin 1 =
  GAIN_OUT) with R12 (100 k) and C8 (1 n) feedback, R11 (1 k) GAIN_FB to TRIM
  and TR1 (pin 1 = TRIM, pins 2/3 = VMID). AC coupling C7/R10 (IAOUT to HP1)
  and C9/R13 (GAIN_OUT to HP2); R30/R31 (0.01 Ohm) link HP1-N36-GAIN_IN.
  Channel B filter (pin 5 = FILTER_IN, pin 6 = FILTER_FB, pin 7 = FILTER_OUT)
  with R14, R15, C13, C14, C15, R16, R17; R18 (3.9 k) and C16 (1 u) form the
  output pole to OUT.
- Reference: SR1 TL431 (pin 1 = REF3, pin 2 = REFSET, pin 3 = /0) with R19-R21;
  R22/R23 divide REF3 to REFDIV.
- Calibration: J4 pin 1 = CAL_IN, pin 2 = CAL_P, pin 3 = CAL_M, pin 4 = /0.
  R24/R25 (1 M each) and R26 (100 Ohm) divide CAL_IN to N146; R27 (10 k)
  N146-CAL_P and R28 (10 k) VMID-CAL_M.
- Supply: J1 pin 1 = VCC, pin 2 = /0; L1 (22 u) VCC to VA, Z1 (6.2 V) clamp,
  decoupling on VA, REF3 and VMID including C24 (47 u tantalum).
- Output: J3 pin 1 = OUT, pin 2 = REF3, pin 3 = /0.

## Fixed components (front side, rotation 0 degrees; coordinates are pin 1)

| Ref | X (mm) | Y (mm) |
|---|---|---|
| J2 | 102.54 | 112.00 |
| J1 | 102.54 | 136.00 |
| J3 | 169.46 | 112.00 |
| J4 | 169.46 | 133.00 |
| TR1 | 140.00 | 149.00 |

The headers run from pin 1 towards +Y (2.54 mm pitch). TR1's pins 2 and 3 lie
2.54 mm and 5.08 mm to the left of pin 1.

## Component dimensions

Plan size (length along the footprint's X x width) x height above the mounting
surface, including leads, centred on the footprint anchor unless noted:
0805 resistor 2.0 x 1.2 x 0.45 mm; 0805 capacitor/inductor 2.0 x 1.25 x 1.25 mm;
SOD-323 2.5 x 1.25 x 1.11 mm; SOT-23 2.5 x 3.0 x 1.2 mm; MSOP-8 4.9 x 3.0 x
0.95 mm; SOIC-8 6.0 x 4.9 x 1.75 mm; Kemet-C tantalum 6.0 x 3.2 x 2.8 mm.
2.54 mm vertical headers: plastic body 2.54 mm wide, N x 2.54 mm long (from
1.27 mm before pin 1 to 1.27 mm past the last pin) and 2.54 mm high; 0.64 mm
square pins rise to 8.54 mm above the board top and their tails reach 3.0 mm
below the mounting surface. 3296W trimmer: body 9.53 x 4.83 mm in plan
(X from 7.305 mm left of pin 1 to 2.225 mm right of it, Y within 2.42 mm of the
pin row), 10.03 mm high with the adjustment screw top at 11.05 mm; its leads
reach 6.02 mm below the mounting surface.

## Housing

The board sits in an open-top bench test cradle. Using CAD coordinates
(X = KiCad X, Y = -KiCad Y, PCB top at Z = 0, bottom at Z = -1.6): the cradle
floor is 1.5 mm thick with its top at Z = -7.0; four 1.5 mm walls stand 1.0 mm
outside the board edge and rise to Z = +12.0; there is no lid. The permitted
assembly space is the cavity inset by 0.3 mm (board edge + 0.7 mm in X/Y,
Z from -6.7 to +31.0) minus four 4 x 4 mm corner columns flush with the board
corners, reserved above the board (Z 0 to 31.0) for clamp fingers and below
it (Z -7.0 to -1.6) for support posts. The 0.3 mm clearance is the linear sum of
0.1 mm outline tolerance, 0.1 mm placement tolerance and 0.1 mm wall
tolerance. Components may be placed on either side within this space.
The connector access boxes listed below reserve space for mating sockets with
vertical wires (J1-J4) and for a vertical H-90 screwdriver on TR1. The access
boxes start 1.0 mm above the board, so only parts no taller than 0.7 mm (the
0805 resistors) may sit beneath them while keeping 0.3 mm clearance.

## Electrical performance

Conditions: regulated 5 V on J1, 100 kOhm load on OUT, 1 MOhm on REF3, SHIELD
100 MOhm to ground, 27 C, trimmer position as the fraction of the 20 kOhm track
between pin 1 and the wiper. Gains are |OUT| divided by differential input.
TRIM 0.025 at input common mode 1.2, 1.5 and 2.0 V: 0.1 Hz 37.2-45.5; 1 Hz
1100-1344; 10 Hz 2028-2479; 40 Hz 1425-1741; 100 Hz 517.5-632.5; 1 kHz
0.725-0.886. Common-mode gain at most 0.25 at 1, 10 and 60 Hz. A 10 Hz,
0.4 mVpp differential sine gives 0.811-0.992 Vpp at OUT. VMID 1.48-1.52 V,
REF3 2.97-3.03 V, VA 4.95-5.001 V, OUT within 0.15-2.8 V.
TRIM 0.2: 0.1 Hz 11.56-14.12; 1 Hz 341.4-417.3; 10 Hz 629.7-769.7; 40 Hz
442.5-540.9; 100 Hz 161.1-196.9; 1 kHz 0.262-0.320. TRIM 0.8: 0.1 Hz
3.79-4.63; 1 Hz 111.9-136.8; 10 Hz 206.4-252.3; 40 Hz 145.1-177.3; 100 Hz
52.8-64.6; 1 kHz 0.0899-0.110. A +20 mV / -20 mV differential input step
(INP stepped from 1.5 V with INM at 1.5 V) settles after 11-12 s to SERVO
1.278-1.318 V / 1.678-1.718 V, IAOUT 1.48-1.52 V and OUT 1.42-1.47 V. A
0/5 V, 10 Hz, 50 % square wave on CAL_IN with CAL_P/CAL_M fed through 100 Ohm
into INP/INM gives a 0.24-0.26 mVpp differential stimulus and 0.35-0.72 Vpp at
OUT.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, J4, TR1.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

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
