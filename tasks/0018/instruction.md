# Analog ultrasonic receiver: compact two-layer board

Complete the placement and routing of `/app/design.kicad_pcb`, a two-layer
analog ultrasonic receiver module. An OPA4344 quad op-amp (U6, SOIC-14) forms an
AC-coupled preamplifier, a three-capacitor multiple-feedback band-pass filter
with its gain peak near 30 kHz, an AC-coupled post-amplifier and a threshold/detector
amplifier; an MMBT2222A (Q1, SOT-23) drives the DETECT output. Preserve the
component set, values, footprints and pad nets exactly as they are in the
starting board and preserve the supplied schematic connectivity.

## Circuit roles (from the starting board's pad nets)

- Shared mid-supply reference /VMID: divider R12 (VCC side) and R18 (GND side),
  bypassed by C15 2.2 uF and C16 1 nF; it biases U6 pins 5, 10 and 12, feeds the
  filter through R14 and the threshold through R9.
- Preamplifier (U6 pins 12/13/14): RX -> R17 -> /PRE_IN -> C14 -> /PRE_FB
  (pin 13); feedback R16 from /PRE_OUT (pin 14) to /PRE_FB.
- Multiple-feedback band-pass (U6 pins 8/9/10): input R15 from /PRE_OUT to the
  summing node /FILTER_T; R14 from /FILTER_T to /VMID; C11 /FILTER_T ->
  /FILTER_OUT; C13 /FILTER_T -> /FILTER_FB (pin 9); feedback R13 and C12 between
  /FILTER_FB and /FILTER_OUT (pin 8).
- Post-amplifier (U6 pins 5/6/7): R1 from /FILTER_OUT to /POST_IN, C1 /POST_IN ->
  /POST_FB (pin 6); feedback R2 from /POST_OUT (pin 7) to /POST_FB.
- Threshold network (U6 pin 2): CONTROL -> R24 100k -> /THRESHOLD; R9 to /VMID;
  R7 2.2M and C3 1 nF to GND.
- Detector (U6 pins 1/2/3): R3 from /POST_OUT to /DETECT_IN (pin 3), feedback
  R4 124k from DETECT to /DETECT_IN; pin 1 drives /BASE_DRIVE -> R6 ->
  /BASE; R5 /BASE -> GND; Q1 B=pin 1, E=pin 2 (GND), C=pin 3 (DETECT); pull-up
  R8 1k from DETECT to VCC.
- Supply: C2 1.0 uF between VCC (U6 pin 4) and GND (U6 pin 11). Net `/0` is the board ground (COM).

## Board, connectors and housing

- Outline: rectangle from (100, 100) to (132, 130) mm in board coordinates
  (32 x 30 mm), 1.6 mm FR-4, copper on F.Cu and B.Cu only.
- Fixed connectors (2.54 mm vertical pin headers, front side, rotation 0, pin 1
  at the stated position, further pins at +2.54 mm board Y):
  J2 receiver input (pin 1 RX, pin 2 GND) at (103.0, 103.5);
  J1 power (pin 1 VCC, pin 2 GND) at (103.0, 112.5);
  J3 control/output (pin 1 CONTROL, pin 2 DETECT, pin 3 GND) at (103.0, 121.5).
- Each header mates with a straight crimp housing (2-way 5.28 x 2.50 x 14.0 mm,
  3-way 7.82 x 2.50 x 14.0 mm) seated on the 2.54 mm header plastic, with the wire
  leaving vertically through a slot in the lid. In board coordinates the
  reserved access boxes are X 100.0-106.0 mm, Z 1.0-21.0 mm above
  the top surface, Y 100.5-109.04 (J2), 109.5-118.04 (J1) and 118.5-129.58 (J3).
- Housing: cavity wall faces 1.0 mm outside the board edge on all sides (X 99-133,
  Y 99-131 mm); floor inner face 5.0 mm below the board top; lid underside 5.0 mm
  above the board top, with a connector slot over X 99.5-106.5, Y 100.0-130.08 mm.
  The permitted assembly space is the cavity inset by 0.5 mm (X 99.5-132.5,
  Y 99.5-130.5, Z -4.5 to +4.5 mm relative to the board top) plus the vertical
  connector access column X 99.7-106.3, Y 100.2-129.88 mm up to Z +27.5 mm.
  Clearance to housing material is at least 0.3 mm (budget: 0.1 mm outline
  tolerance, 0.1 mm connector placement/tilt, 0.1 mm housing moulding).
- Component bodies (maximum extents including leads, height above the mounting
  surface): R 0603 1.6 x 0.8 x 0.45 mm; C 0603 1.6 x 0.8 x 0.80 mm; SOT-23
  2.5 x 3.0 x 1.2 mm; SOIC-14 6.0 x 8.7 x 1.75 mm. Because the connector access
  boxes start 1.0 mm above the board, only parts lower than 0.7 mm may lie under
  them; every other body must stay at least 0.3 mm outside them in 3D.
- Unfixed components may be moved, rotated, or placed on
  either side, provided every body stays inside the permitted assembly space.

## Electrical operating window and performance

The finished board must keep the receiver working, at nominal 27 C, at the operating points described below; no other supply, CONTROL or load combination is required. RX is driven through a 1 kOhm series source resistance, and every input amplitude is the sine PEAK of the open-circuit source voltage ahead of that resistance (20 mV peak = 40 mV peak-to-peak). CONTROL is a DC voltage: 5/11 x VCC for normal sensitivity, or 0 V for reduced sensitivity. DETECT is loaded by 100 kOhm || 20 pF to GND unless a 10 kOhm || 100 pF load is stated. For the burst requirements the receiver starts settled at its DC operating point at t = 0, a sine burst is applied from t = 0.5 ms to t = 1.0 ms, and behaviour is required up to t = 2.0 ms. A "VCC/2 crossing" is DETECT rising through exactly VCC/2. All ranges are inclusive.

**Band-pass response.** At VCC 3.0 V, 3.3 V and 3.6 V (CONTROL 5/11 x VCC, default load), the small-signal response must be defined from 100 Hz to 1 MHz, with gain = |V(/POST_OUT, U6 pin 7)| / |open-circuit source voltage| of 6.3265-9.4897 at 10 kHz, 13.6842-20.5262 at 20 kHz, 16.4734-24.7099 at 30 kHz and 13.2295-19.8441 at 40 kHz, at most 0.5 at 1 kHz and at most 3 at 200 kHz.

**DC operating point.** Settled, before any input signal, with each value averaged from t = 0.3 ms to t = 0.4 ms, at each of these operating points DETECT averages at most 0.25 V and:
- VCC 3.0 V, CONTROL 5/11 x VCC, default load: /VMID 1.493646-1.497645 V, /THRESHOLD 1.385653-1.389652 V.
- VCC 3.3 V, CONTROL 5/11 x VCC, either load: /VMID 1.643210-1.647209 V, /THRESHOLD 1.524418-1.528417 V.
- VCC 3.6 V, CONTROL 5/11 x VCC, default load: /VMID 1.792775-1.796774 V, /THRESHOLD 1.663183-1.667182 V.
- VCC 3.3 V, CONTROL 0 V, default load: /VMID 1.611277-1.615276 V, /THRESHOLD 0.700536-0.704535 V.
CONTROL = 0 V also pulls /VMID down through R9 and R24, so the normal-sensitivity bias values do not apply at that operating point.

**Stability and recovery.** For every input described under echo detection and rejection below (including no input), /VMID varies by at most 2 mV peak-to-peak from t = 0.3 ms to t = 2.0 ms, and well after the burst DETECT is at most 0.25 V at every instant from t = 1.8 ms to t = 2.0 ms. With no input at all (source held at 0 V, VCC 3.3 V, CONTROL 5/11 x VCC, default load) /POST_OUT also varies by at most 2 mV peak-to-peak over that interval.

**Echo detection.** With CONTROL 5/11 x VCC and a 40 kHz burst of 20 mV peak, at each operating point listed: DETECT first rises through VCC/2 within 0 to 75 us after the burst starts (never before it). Over the late interval from t = 0.7 ms (200 us after the burst starts) to t = 1.0 ms (the burst end) /POST_OUT swings 0.529179-0.793767 V peak-to-peak and DETECT reaches a minimum at most 0.25 V; counting from the first VCC/2 crossing after t = 0.7 ms, that crossing and the following nine (ten successive crossings, nine carrier periods) span 220-230 us; DETECT maximum and time-averaged mean over the same t = 0.7-1.0 ms interval:
- VCC 3.0 V, default load: DETECT maximum 2.7-3.002999 V, mean 0.75-1.950000 V.
- VCC 3.3 V, default load: DETECT maximum 2.970000-3.303299 V, mean 0.825-2.145 V.
- VCC 3.3 V, 10 kOhm || 100 pF load: DETECT maximum 2.970000-3.303299 V, mean 0.825-2.145 V.
- VCC 3.6 V, default load: DETECT maximum 3.24-3.603599 V, mean 0.9-2.340000 V.

**Rejection (no false detection).** At VCC 3.3 V with the default load, CONTROL 5/11 x VCC unless stated, DETECT must stay at most 0.25 V at every instant from the burst start until 0.5 ms after the burst ends for each of: no input (source held at 0 V); a 40 kHz burst of 2 mV peak; a 1 kHz burst of 20 mV peak; a 200 kHz burst of 20 mV peak; a 40 kHz burst of 20 mV peak with CONTROL = 0 V (reduced sensitivity).

No acoustic range, transducer, noise-floor, component-tolerance, temperature or EMC performance is claimed.

## Layout intent

- `/0` is the only net that may use copper zones (a ground plane, typically on
  B.Cu, is expected). Sensitive nets: /RX, /PRE_IN, /PRE_FB, /FILTER_FB,
  /POST_FB, /THRESHOLD and /VMID.
- Recommended engineering practice (no separate length or separation limit is
  applied): keep the sensitive nets compact, keep the millivolt RX/preamplifier
  input away from DETECT, /BASE and /BASE_DRIVE switching edges, and place C15,
  C16 and C2 close to U6.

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

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
