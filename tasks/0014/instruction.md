**Task.** Finish placement and routing of a compact two-channel L298P H-bridge motor-driver module in `/app/design.kicad_pcb`.

**Circuit (already captured in the board's pad nets; do not change it)**

*Parts*
- U2 is an L298P in a PowerSO20 package (HSOP-20 with an exposed pad).
  - Pads 1, 10, 11 and 20 are `/0` (ground). The exposed thermal pad is also `/0` and carries pad number 10 in the footprint, the same as pin 10.
  - 2 is `/SENA`, 19 is `/SENB`.
  - 4/5 are `/OUT1`/`/OUT2`; 16/17 are `/OUT3`/`/OUT4`.
  - 6 is `/VCC` (motor supply); 12 is `/VLOGIC`.
  - 7/8/9 are `/DIRA`/`/PWMA`/`/NDIRA`; 13/14/15 are `/DIRB`/`/PWMB`/`/NDIRB`.
  - 3 and 18 are unconnected.
- U5 and U6 (SN74LVC1G14 Schmitt inverters, SOT-23-5) generate `/NDIRA` from `/DIRA` and `/NDIRB` from `/DIRB`. Pad 5 is `/VLOGIC`, pad 3 is `/0`, pad 1 is unconnected.
- D1..D8 are B160 Schottky diodes (SMA). Each output node has one diode to `/VCC` (cathode) and one from `/0` (anode).
- R90 and R91 are 0.1 Ω 1210 sense resistors from `/SENA` and `/SENB` to `/0`.
- C1 and C8 are 100 nF 0805 `/VLOGIC` decoupling capacitors.
- C90 (100 nF 0805) and C3 (100 µF, 8 mm radial, 3.5 mm pitch, ESR 0.15 Ω) decouple `/VCC`.

*Connectors*
- J1 pins 1/2/3 are `/VCC`, `/0`, `/VLOGIC`.
- J2 pins 1..5 are `/DIRA`, `/PWMA`, `/DIRB`, `/PWMB`, `/0`.
- J3 pins 1/2 are `/OUT1`, `/OUT2` (motor A).
- J4 pins 1/2 are `/OUT3`, `/OUT4` (motor B).

*Operating domain*
- Motor supply: 9 V, 12 V and 15 V through a 0.1 Ω source resistance.
- Logic supply: 4.75 V, 5.0 V and 5.25 V respectively.
- Each bridge drives an 18 Ω / 10 mH winding (at most 1 A per bridge).
- Logic inputs have edges ≥1 µs, PWM ≤1 kHz, and the bridge is disabled for ≥100 µs before reversal.

*Required electrical behaviour (board netlist and values must realise all of these)*

| Quantity (inclusive limits) | 9 V / 4.75 V | 12 V / 5 V | 15 V / 5.25 V |
|---|---|---|---|
| steady forward or reverse winding current magnitude, each bridge, with the other bridge in either direction | 0.37511568123393313 – 0.4063753213367609 A | 0.5231876606683805 – 0.5667866323907456 A | 0.6712596401028278 – 0.7271979434447301 A |
| sense-resistor voltage while conducting, each bridge | 0.03712082262210797 – 0.04102827763496143 V | 0.05177377892030849 – 0.05722365038560412 V | 0.066426735218509 – 0.07341902313624679 V |
| average winding current under 50 % PWM | 0.05861182519280205 – 0.25398457583547557 A | 0.08174807197943446 – 0.354241645244216 A | 0.10488431876606684 – 0.4544987146529563 A |
| peak winding current under 50 % PWM | 0.2930591259640103 – 0.4102827763496144 A | 0.4087403598971723 – 0.5722365038560412 A | 0.5244215938303343 – 0.734190231362468 A |

- Limits are inclusive and are the exact acceptance bounds (shortest decimal form of each bound; no rounding).

- Coasting current: within ±1 mA.
- During recirculation, the output above `/VCC` and the output below ground are each clamped to 0.15–0.9 V.
- One bridge's PWM or direction changes must not move the other bridge's current out of its steady-state range.

**Frozen and editable**
- Frozen:
  - board outline: a 58 × 46 mm rectangle (0,0)–(58,46), 1.6 mm, two copper layers;
  - stackup, components, references, values, footprints including pads and courtyards, pad nets, and 3D model declarations;
  - J1..J4 fixed at their current position, rotation and side:
    - J1: pin 1 at (17.46, 3.50), 90°, pins along +x on the top edge.
    - J2: pin 1 at (23.92, 42.50), 90°, bottom edge.
    - J3: pin 1 at (3.50, 21.73), 0°, left edge.
    - J4: pin 1 at (54.50, 21.73), 0°, right edge.
- Editable:
  - Move or rotate the other 17 components subject to mechanical and manufacturing requirements.
  - Keep every component on the top side; the housing leaves no room under the board for bottom-side bodies.
  - Add or edit straight tracks and vias on all existing nets on F.Cu and B.Cu.
  - Copper zones are permitted only on `/0`.
  - Reference designator text may be moved or rotated (its content must not change) to meet the native manufacturing requirements below.

**Mechanical**

*Coordinates*
- KiCad x maps to housing X; KiCad y maps to −Y.
- Z = 0 is the top copper surface; the board occupies Z −1.6..0.

*Housing*
- Inner cavity: KiCad (−1,−1)–(59,47), with 2 mm walls.
- Inner floor at Z = −4.0.
- Lid underside at Z = 14.0.
- Lid openings: each connector access box enlarged by 1 mm per side.

*Permitted assembly space* (union of boxes)
- (−0.3,−0.3)–(58.3,46.3) for Z −2.1..13.5.
- Under each header row: pin row ±0.92 mm, Z −3.5..−2.1.
- Above each connector: access box ±0.5 mm, Z 13.5..27.3.

*Clearance (checked on the nominal solids listed below)*
- The 0.5 mm clearances are acceptance clearances between **nominal** 3D solids. They are not worst-case clearances after part tolerances.
- Keep at least 0.5 mm from the housing to the board, every component body and every access box.
- Keep 0.5 mm from every access box to every other connector's or component's body.
- Bodies must not interpenetrate each other or the board.
- Courtyards must not overlap; no spacing between courtyards is required beyond that. The frozen PowerSO20 courtyard lies 0.85 mm outside its nominal plan-view envelope (listed below) across the leads and 1.15 mm along them; every other part's courtyard lies at least 0.25 mm outside its own nominal envelope (0.25 mm for SOT-23-5 and C3).

*Published part tolerances and the residual they leave* (for engineering judgement; acceptance uses the nominal solids)
- PowerSO20 (U2): body E 14.5 mm max vs 14.2 nominal, D 16.0 mm max vs 15.9 nominal, mold flash up to 0.15 mm per side (not included in D), height 3.6 mm max vs 3.5. Worst-case growth is 0.30 mm per side across the leads and 0.20 mm per side along them.
- C3: diameter up to D + 0.5 mm (8.5 mm), height up to 13.0 mm (L + 1.5 mm; some equivalents ±1.0 mm), lead pitch 3.5 ± 0.5 mm.
- Mating housing: length (2.54N + 0.20) ± 0.30 mm, width 2.50 ± 0.20 mm, height 14.00 ± 0.20 mm. The access boxes are already built from these maxima.
- Per-pair budget. "Nominal" is the acceptance value; "residual" is what remains in the worst case.
  - PowerSO20 to housing or to an access box: nominal ≥ 0.5 mm, worst-case residual ≥ 0.2 mm (0.5 − 0.30).
  - PowerSO20 to any other part: with the frozen courtyards non-overlapping, U2's nominal body envelope, including leads, is at least 1.08 mm from every other part's nominal body envelope in plan view (0.85 + 0.25 = 1.10 mm between the nominal outlines listed below; 1.08 mm still holds after both outlines are grown by the 0.01 mm envelope margin). This is a consequence of the non-overlap rule, not an extra courtyard-gap requirement. Worst-case residual is ≥ 0.55 mm (1.10 − 0.30 − 0.25, taking a C3 at D + 0.5 so that its 0.25 mm courtyard margin is used up); against parts without a published tolerance it is ≥ 0.80 mm (1.10 − 0.30).
  - C3 top: nominal 11.5 mm, 2.5 mm below the lid. At 13.0 mm maximum, it remains within the 13.5 mm assembly-space top, with 0.5 mm residual.
  - C3 to the housing or an access box: nominal ≥ 0.5 mm. Worst-case residual is ≥ 0.25 mm (0.5 − 0.25 radial growth).
- The 0.5 mm figure is not claimed to hold under worst-case tolerances.

*Nominal body heights* (leads included)
- PowerSO20: 3.5 mm. SMA: 2.22 mm. SOT-23-5: 1.55 mm. 0805: 1.25 mm. 1210: 0.55 mm.
- Header: 8.54 mm pins on a 2.54 mm base; tails 3.0 mm below the top surface.
- C3: Ø8.0 × 11.5 mm; leads 2.0 mm below the top surface.

*Nominal plan-view body envelopes* (body including leads and terminations, seen from above)
- Coordinates are footprint-local KiCad mm (x right, y down) about the footprint origin at 0°, on the top side; they rotate and move with the footprint. The footprint origin is the package centre for U2, U5/U6, D1..D8, C1/C8/C90 and R90/R91, pad 1 for C3, and pin 1 for J1..J4.
- These are the nominal mechanical outlines, including leads; the 3D clearance requirements above apply.
- PowerSO20 (U2), overall x −7.1..7.1, y −7.95..7.95:
  - moulded body x −5.5..5.5, y −7.95..7.95, with a 1.1 × 1.1 mm 45° pin-1 chamfer cutting the corner at (−5.5, −7.95), i.e. the pad-1 end of the pad 1..10 side, matching the footprint's pin-1 mark (from (−5.5, −6.85) to (−4.4, −7.95)); the other three corners are square; and a 2.9 mm wide, 0.1 mm deep recess at each end (x −1.45..1.45, outline at y = ±7.85);
  - 20 leads, each 0.465 mm wide in y, centred at y = −5.715 + 1.27·k (k = 0..9) on both sides, spanning x −7.1..−5.5 (pads 1..10) and x 5.5..7.1 (pads 20..11).
- SMA (D1..D8), overall 5.0 × 2.7 mm: body x −2.28..2.28, y −1.35..1.35; terminal tabs x −2.5..2.5, y −0.75..0.75 (0.22 mm beyond each end of the body).
- SOT-23-5 (U5, U6), overall x −1.4..1.4, y −1.45..1.45: body x −0.8..0.8, y −1.45..1.45 with 0.095 mm 45° corner chamfers; five 0.5 mm wide leads, x −1.4..−0.8 centred at y −0.95, 0, 0.95 (pads 1, 2, 3) and x 0.8..1.4 centred at y −0.95, 0.95 (pads 5, 4).
- 0805 (C1, C8, C90), overall x −1.0..1.0, y −0.625..0.625: terminations x ±0.6..±1.0 over the full height; ceramic body between them y −0.585..0.585.
- 1210 (R90, R91): rectangle x −1.6..1.6, y −1.25..1.25.
- C3: circle Ø8.0 mm centred at (1.75, 0), midway between pad 1 at (0, 0) and pad 2 at (3.5, 0).
- 1×N headers (J1 N = 3, J2 N = 5, J3/J4 N = 2): one 2.54 × 2.54 mm square per pin, centred on pin n at (0, 2.54·(n − 1)), with 0.254 mm 45° corner chamfers (shallow V-notches between pins); overall x −1.27..1.27, y −1.27..(2.54N − 1.27).

*Connector access boxes*
- These hold the mating Harwin M20-106 crimp housing (max (2.54N+0.5) × 2.7 × 14.2 mm) on the 2.54 mm header base, plus 10 mm of vertical wire exit (22–30 AWG, insulation ≤1.6 mm).
- Local coordinates: X right, Y opposite KiCad y, Z above the mounting surface. Boxes follow footprint position and rotation.
  - J1: min [−3.0, −8.1, 1.0], size [6.0, 11.12, 25.8].
  - J2: min [−3.0, −13.18, 1.0], size [6.0, 16.2, 25.8].
  - J3 and J4: min [−3.0, −5.56, 1.0], size [6.0, 8.58, 25.8].

**Manufacturing**
- Minimum copper clearance 0.2 mm; track width 0.2 mm.
- Via diameter 0.6 mm; drill 0.3 mm; annular ring 0.15 mm.
- Copper-to-edge 0.25 mm; hole clearance 0.25 mm.
- Silkscreen clearance 0.15 mm; text height 0.8 mm; stroke 0.12 mm.
- No courtyard overlaps; keep pads inside the outline.
- Solder-mask-covered copper under silkscreen is allowed.

**Net roles**
- U5/U6 condition the two direction signals independently; R90/R91 are separate 0.1 Ω bridge-current sense returns. Their separate circuit roles do not impose a matched-placement requirement.
- `/OUT1`–`/OUT4` are switched motor terminals and flyback nodes; keep each bridge's output/diode/motor-current loop identifiable. `/SENA` and `/SENB` are low-side sense connections to R90/R91 and are sensitive to coupling from all four switching outputs. `/VCC` is the motor supply and `/VLOGIC` is the 5 V logic rail; C90/C3 and C1/C8 respectively provide their local decoupling paths.
- `/0` is shared by logic and bridge return currents. Evaluate the relevant return branches and U2 ground/exposed-pad contacts; net connectivity alone does not establish a continuous low-impedance reference. `/DIRA`, `/DIRB`, `/NDIRA`, `/NDIRB`, `/PWMA` and `/PWMB` are control signals, with A/B bridge ownership as named.
- `/0` is the only permitted copper-zone net.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3, J4.

Permitted assembly sides: C1 on F.Cu; C3 on F.Cu; C8 on F.Cu; C90 on F.Cu; D1 on F.Cu; D2 on F.Cu; D3 on F.Cu; D4 on F.Cu; D5 on F.Cu; D6 on F.Cu; D7 on F.Cu; D8 on F.Cu; R90 on F.Cu; R91 on F.Cu; U2 on F.Cu; U5 on F.Cu; U6 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.5 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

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
