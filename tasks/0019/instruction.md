Finish the placement and routing of `/app/design.kicad_pcb`, a 30 mm × 24 mm, 1.6 mm FR-4 two-layer board for an HX711 load-cell amplifier. It contains:
- U1, the HX711 (SOIC-16);
- Q1, an MMBT4403 PNP pass transistor. With the 20k/8.2k divider R3/R4 on VFB, it regulates the bridge excitation rail AVDD;
- the excitation filter L1 3.3 µH, C1 100 nF and C2 10 µF, which feeds the bridge excitation pin EXC;
- the channel-A input network: matched 100 Ω resistors R1 and R2 with a 100 nF differential capacitor C4;
- the VBG bypass C3, and the VCC decoupling capacitors C5 and C6.

**Board and fixed parts.** The outline is the rectangle (100,100)–(130,124) mm in KiCad coordinates, with square corners and no holes other than the header pins. Three 2.54 mm vertical pin headers are fixed on the top side at 0°. Each has pin 1 at the listed point and its pins running toward +Y:
- J2 (1×5: bridge GND, A+, A−, GND, EXC) at (102.00, 102.50);
- J3 (1×2: B−, B+) at (102.00, 119.46);
- J1 (1×4: VCC, GND, PD_SCK, DOUT) at (128.00, 108.19).

Their position, rotation and side must stay exactly as in the initial board. All footprints, values, pad nets, the outline and the stackup are frozen. The board declares an explicit two-layer stackup totalling 1.600 mm: F.Mask 0.01 mm, F.Cu 0.035 mm, an FR4 core 1.51 mm (relative permittivity 4.5, loss tangent 0.02), B.Cu 0.035 mm and B.Mask 0.01 mm, with silkscreen and paste on both sides and no copper finish specified.

**What you may change.** Move or rotate the other 13 components on the **top side only**. Add tracks, vias and copper zones; zones are allowed only on the ground net `/0`.

**Housing and assembly space** (mechanical frame: X = KiCad X, Y = −KiCad Y, Z = 0 at the board top surface, board bottom at Z = −1.6):
- The board sits in a housing cavity 0.8 mm larger than the outline on every side, with a floor at Z = −4.0 and a lid underside at Z = 3.0.
- Allowed occupancy is:
  - the board itself;
  - a top-side component layer over the outline up to Z = 2.5 mm (the tallest movable SMD part, U1, is 1.75 mm; the fixed pin headers are taller and are covered by their own connector columns);
  - below the board, only one 1.40 mm × 1.40 mm pin-tail pocket centred on each header pin, down to Z = −3.5 mm. These per-pin pockets are the process-defined permitted occupancy for the header pin tails;
  - the connector columns and wire-exit spaces described next.
- The housing itself consists only of the floor, the side walls and the lid; no housing solid extends into the region under the board. Everything under the board outside the per-pin pockets, including the space between header pins, is nevertheless forbidden occupancy by assembly-process rule. Therefore no component may be placed on the bottom side or outside the outline.
- Each header mates with a straight 2.54 mm crimp housing: (2.50 ± 0.20) mm wide, (14.00 ± 0.20) mm tall, (2.54·n + 0.20 ± 0.30) mm long. It is seated on the header plastic (2.54 ± 0.10 mm above the board) and passes through a lid slot. Its 26 AWG lead (0.99 mm OD, 4.1 mm minimum bend radius) bends 90° outward over the nearest board edge.
- Connector columns, wire-exit spaces and lid slots, in KiCad X/Y (mm) with Z as above. Each column is permitted occupancy from the board top up to Z = 22.2; each wire-exit space spans Z = 17.04–22.2; each lid slot is a rectangular through-cut in the lid (Z = 3.0–4.5):

  | Header | Connector column X × Y | Wire-exit space X × Y | Lid slot X × Y |
  |---|---|---|---|
  | J1 | 126.45–129.55 × 106.67–117.33 | 126.55–133.59 × 106.67–117.33 | 126.05–129.95 × 106.17–117.83 |
  | J2 | 100.45–103.55 × 100.98–114.18 | 96.41–103.45 × 100.98–114.18 | 100.05–103.95 × 100.48–114.68 |
  | J3 | 100.45–103.55 × 117.94–123.52 | 96.41–103.45 × 117.94–123.52 | 100.05–103.95 × 117.44–124.02 |

  The housing solids are the floor (Z = −5.5 to −4.0), the side walls around the cavity X 99.2–130.8, Y 99.2–124.8 (Z = −4.0 to 3.0) and the lid (Z = 3.0 to 4.5) over X 97.7–132.3, Y 97.7–126.3, pierced only by the three slots.
- The access boxes listed below follow each header's footprint frame. They must not intersect the PCB, and must stay 0.30 mm from every other component and from the housing.
- Component bodies, including leads, must not interpenetrate each other or the board; touching is allowed.
- The board and every part must keep 0.30 mm from the housing. This 0.30 mm clearance already includes the placement and moulding tolerance budget.

**Component bodies** (the 3D bodies used for collision and housing checks). Coordinates are footprint-local KiCad millimetres at 0° (X right, Y down, origin at the footprint anchor); rotation and placement transform them like the footprint. Outlines include leads and a 0.01 mm modelling tolerance; heights are above the mounting surface. The KiCad F.Fab outline is the plastic body only and is narrower than these lead-inclusive envelopes for U1 and Q1.

| Part(s) | Footprint | Height | Outline used for checks |
|---|---|---|---|
| U1 | SOIC-16 3.9×9.9 mm, pads at X = ±2.475 | 1.75 | plastic body X ±1.96, Y ±4.96 (about 0.19 mm chamfers at all four corners); 16 gull-wing leads 0.43 wide in Y, centred at Y = ±0.635, ±1.905, ±3.175, ±4.445, reaching X = ±3.01 (overall 6.02 × 9.92) |
| Q1 | SOT-23, pad 1 at (−0.938, −0.95), pad 2 at (−0.938, +0.95), pad 3 at (+0.938, 0) | 1.20 | plastic body X ±0.71, Y ±1.51 (0.10 mm corner chamfers); leads 0.42 wide reaching X = −1.26 at Y = −0.95 and +0.95, and X = +1.26 at Y = 0 (overall 2.52 × 3.02) |
| C1, C3, C4, C5 | C_0603, pads at X = ±0.775 | 0.80 | X ±0.81, Y ±0.41 (end terminations X ±0.49…±0.81) |
| L1 | L_0603, pads at X = ±0.787 | 0.80 | X ±0.81, Y ±0.41 |
| R1–R4 | R_0603, pads at X = ±0.825 | 0.45 | X ±0.81, Y ±0.41 |
| C2, C6 | C_1206, pads at X = ±1.475 | 1.60 | X ±1.61, Y ±0.81 (end terminations X ±1.19…±1.61) |
| J1, J2, J3 | 1×n vertical 2.54 mm header, pin 1 at origin, pins at Y = 2.54·k | plastic 0–2.54, pins to 8.54, tails to −3.0 below the mounting surface | plastic X ±1.28, Y −1.28 … 2.54·(n−1) + 1.28 (about 0.26 mm chamfers at the ends and notches between pins), 0.64 mm square pins |

**Electrical function** (the circuit must keep working under the published conditions):
- Operating conditions:
  - supply 4.75–5.25 V at J1;
  - a 350 Ω full bridge on channel A with ±0.2 % differential imbalance of either polarity, and bridge arms up to 1 kΩ;
  - a resistive 700 Ω bridge on channel B;
  - PD_SCK driven by the host with 10 µs high / 10 µs low phases; a 49 µs high / 10 µs low clock is also within the validated model scope. Only these two clock conditions are accepted, and no continuous range between them is implied. Sub-microsecond PD_SCK phases are not accepted. The HX711 datasheet timing limits (e.g. PD_SCK high 0.2–50 µs) are informational only and are not extended into acceptance;
  - model scope: nominal 27 °C, the HX711 internal oscillator (XI grounded), RATE low (10 SPS) and static or fully settled bridge inputs. External clocks, noise, INL/DNL, line-frequency rejection, temperature drift and process/voltage/temperature corners are not accepted.
- Required results:
  - EXC/AVDD regulated to 1.25 V·(1 + R3/R4) = 4.299 V ± 25 mV, with ≤ 2 mV p-p ripple;
  - VBG at 1.248–1.252 V and VFB at 1.247–1.253 V;
  - input common mode at U1 between 1.2 V and AVDD − 1.3 V;
  - after 25/26/27 PD_SCK pulses select channel A gain 128, channel B gain 32 or channel A gain 64 respectively, each signed 24-bit result equals (V_IN+ − V_IN−)·gain/AVDD·2^24 within ±84 LSB;
  - DOUT is ≤ 0.1 V when data are ready, and between VCC − 0.10 V and VCC + 0.01 V while a conversion is pending.
- Power-down behaviour:
  - holding PD_SCK high for > 60 µs removes excitation (EXC ≤ 0.1 V) and limits supply current to ≤ 70 µA;
  - if power-down is entered only after the conversion following a channel/gain change has completed, then after wake-up excitation returns to the regulated window and that last completed channel/gain selection is retained. Entering power-down while a channel/gain change is still unsettled, and PD_SCK pulse counts other than 25, 26 or 27, are outside acceptance;
  - a full supply interruption drops EXC ≤ 0.1 V and restores channel A gain 128.
- Input filter: the 20 kHz requirement is referenced to the bridge's open-circuit (Thevenin) differential source voltage, not to the loaded J2 terminal voltage. A 20 kHz differential disturbance is applied as an open-circuit source in series behind the 350 Ω bridge's own output resistance (about 175 Ω per arm, about 350 Ω differential source impedance), then enters J2 A+/A−. The differential voltage at U1 pins 8–7 divided by that open-circuit differential source voltage must be 0.1375–0.149. With the frozen R1 = R2 = 100 Ω and C4 = 100 nF, the effective pole including the source impedance is about 1/(2π·(350 + 200) Ω·100 nF) ≈ 2.9 kHz. Referred to the loaded J2 A+/A− port voltage instead, the same network has about 0.37 gain and an ≈ 8.0 kHz pole; that port ratio is not the accepted quantity.

**Silkscreen.** Silkscreen may overlap copper that is covered by solder mask (tracks and zones). The 0.15 mm minimum silk clearance applies to exposed copper (pads and other mask openings), to the board edge, and between separate silkscreen items: every text item must keep 0.15 mm from other text and from silkscreen graphics, including the silkscreen outline of its own footprint (for example, a reference designator placed next to its part must not crowd that part's own silk lines).

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Permitted assembly sides: C1 on F.Cu; C2 on F.Cu; C3 on F.Cu; C4 on F.Cu; C5 on F.Cu; C6 on F.Cu; L1 on F.Cu; Q1 on F.Cu; R1 on F.Cu; R2 on F.Cu; R3 on F.Cu; R4 on F.Cu; U1 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 7 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
