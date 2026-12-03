Complete placement and routing of the two-layer control-panel PCB in `/app/design.kicad_pcb` (119.38 × 87.63 mm, outline (10,10)–(129.38,97.63) in KiCad board coordinates, 1.6 mm FR-4). The circuit: two Schmitt-trigger/integrator LFOs with square/triangle slide selectors, two diode-steered attack/decay envelopes with tactile trigger contacts and LED indicators, a quarter/half-supply reference ladder, two affine modulation mixers, and an AC-coupled drone summing amplifier, built from six MCP6002 (DIP-8), four 1N4148 (DO-35), twelve Bourns 3296W trimmers and SMD passives. Supply on J1 is nominally 5.0 V; the electrical requirements (item 3) are evaluated with 4.75, 5.00 and 5.25 V supplies and with 100 kΩ or 20 kΩ output loads, and make no claim beyond the stated conditions.

1. **Allowed edits.** Move/rotate IC1–IC6, D1–D4 and all SMD resistors/capacitors on the front side; add tracks and vias; add copper zones **only on nets `/0` and `/VCC`**; move and resize reference text. Movable components may be rotated within the mechanical constraints. Do not change nets, values, footprints, pads, 3D model declarations, outline, stackup, keep-out areas (item 4), or the locked parts. Movable parts stay on the front side; flipping a part to the back side is not an allowed edit (item 4). Locked parts and poses (front side, 0°, footprint origin = pad 1, except the TL3342 contacts whose origin is the package centre): trimmers R1/R2/R3/R4 at x = 28.415/57.625/86.835/116.045, y = 17.62; R11–R14 same x, y = 44.29; R32–R35 same x, y = 70.96; TL3342 contacts S1/S3/S5/S6 at (25.875/55.085/84.295/113.505, 88.74); slide switches S2/S4 at (38.48/67.69, 88.74); LED1–LED4 at (81.73/92.73/103.73/114.73, 57.625); headers J1 (1×2), J2 (1×4), J3 (1×2), J4 (1×5) at x = 15.5 with pin 1 at y = 20.0/34.0/53.0/67.0, pins along +y.
2. **DRC.** KiCad 9 DRC on the board with zones refilled: 0 unconnected items and 0 violations of every kind, with clearance 0.20, track width 0.20, via 0.60/0.30 drill, annular ring 0.15, copper-to-edge 0.25, hole clearance 0.25 mm. Opens, shorts, clearance, courtyard overlaps, silkscreen and every other rule always count. Only two kinds of notices are recorded without being counted here: (a) footprint-library lookup and library-mismatch notices (`lib_footprint_issues`, `lib_footprint_mismatch`) – instead, the footprint and pad geometry embedded in the board must stay identical to the given board (item 1, design integrity), so do not edit footprints to silence them; (b) dangling-track and dangling-via notices – dead-end copper and unused vias are judged under the published layout conditions. Solder mask over tracks and silkscreen over tracks are allowed.
3. **Electrical.** Every pad keeps its net and every part its value. The board's pad nets and part values are converted to a circuit and simulated with nominal device models only: MCP6002 macro-model, 1N4148, a nominal red LED, linear 3296W trimmers set by a wiper fraction x, and the tactile contacts and slide switches as low-resistance closed / high-resistance open contacts, all at 25 °C. J1 pin 2 (`/VCC`) is the supply input, J1 pin 1 (`/0`) the return; voltages are referenced to `/0` and every quantity is defined on exact net names. The circuit is evaluated at a fixed set of nominal operating points within the conditions described below; the requirements E1–E51 must hold at every evaluated point that meets their stated condition. No process, voltage or temperature corners or component tolerances are evaluated, and the limits are not a guarantee for settings outside the stated conditions. For submission acceptance, geometry-derived PCB resistance, boundary-port inductance and reference capacitance enter all fifteen published SPICE cases.

Evaluation conditions. Supply on J1 is 4.75, 5.00 or 5.25 V; each of /VCF_, /VCA_, /Q_ and /OSC carries a load resistor to /0 of 100 kOhm, or 20 kOhm where stated. Trimmer setting x = R(pad 2 to pad 3) / R(pad 1 to pad 3). S2/S4 "square" connects pad 2 to pad 1, "triangle" connects pad 2 to pad 3; S1/S3 "closed" connects the triangle source into the drone mixer. In a condition, "standard S5 press" and "longer S5 press" (likewise S6) only qualify the press of that trigger contact to which the limit refers; a longer press keeps the contact closed for more time than a standard press.

Each requirement below applies at every evaluated point that meets its condition; a condition names only the settings that change that limit. All evaluated points, stimuli, loads, windows and numerical limits are listed in `/app/inputs/engineering-requirements.json` under `electrical_conditions`. These limits are not a claim of performance at other settings, other combinations, process/voltage/temperature corners or component tolerances, and none of those are evaluated.

W(Rk; A, B) = loaded wiper voltage of 10 kOhm trimmer Rk at its setting x between nets A (pad 1) and B (pad 3), loaded by 100 kOhm to /QUARTER: (V_A/Ra + V_B/Rb + V_QUARTER/100k) / (1/Ra + 1/Rb + 1/100k), Ra = 10k*(1-x), Rb = 10k*x.
All limits are inclusive.

| ID | Quantity (exact nets) | Unit | Condition | Limit |
|---|---|---|---|---|
| E1 | mean(/MID) - VCC/2 | V | every evaluated point | -0.002 to 0.002 |
| E2 | mean(/QUARTER) - VCC/4 | V | every evaluated point | -0.002 to 0.002 |
| E3 | mean(/NETX - /MID) | V | every evaluated point | -0.015 to 0.015 |
| E4 | mean abs(/LFO1 - selected source); source = /N25 with S2 at square, /LFO1L with S2 at triangle | V | every evaluated point | -0.015 to 0.015 |
| E5 | period of the LFO1 square wave /N25 (successive rising crossings of VCC/2) | s | R3 at x = 0.5 | 1.583334 to 1.75 |
| E5 | (as E5) | s | R3 at x = 0.25 | 0.791667 to 0.875 |
| E6 | peak-to-peak of /N25 | V | 5.00 V supply | 4.88 to 5.02 |
| E6 | (as E6) | V | 4.75 V supply | 4.63 to 4.77 |
| E6 | (as E6) | V | 5.25 V supply | 5.13 to 5.27 |
| E7 | peak-to-peak of /LFO1L | V | 5.00 V supply | 4.016667 to 4.316666 |
| E7 | (as E7) | V | 4.75 V supply | 3.808334 to 4.108333 |
| E7 | (as E7) | V | 5.25 V supply | 4.225 to 4.525 |
| E8 | mean(/AD1 - /N7) (envelope-1 buffer offset) | V | every evaluated point | -0.015 to 0.015 |
| E9 | /AD1 at the end of the S5 press, just before release | V | 5.00 V supply, R13 at x = 0.5, standard S5 press | 1.267783 to 1.545851 |
| E9 | (as E9) | V | 4.75 V supply, R13 at x = 0.5, standard S5 press | 1.188748 to 1.466816 |
| E9 | (as E9) | V | 5.25 V supply, R13 at x = 0.5, standard S5 press | 1.346817 to 1.624886 |
| E9 | (as E9) | V | 5.00 V supply, R13 at x = 0.25, standard S5 press | 2.175802 to 2.561967 |
| E9 | (as E9) | V | 5.00 V supply, R13 at x = 0.5, longer S5 press | 2.214695 to 2.605491 |
| E10 | /AD1 during the decay, a fixed interval after S5 release (the same interval wherever evaluated) | V | 5.00 V supply, after an S5 press | 0 to 4.8 |
| E10 | (as E10) | V | 4.75 V supply, after an S5 press | 0 to 4.55 |
| E10 | (as E10) | V | 5.25 V supply, after an S5 press | 0 to 5.05 |
| E11 | E10 / E9 (envelope-1 decay ratio) | - | after an S5 press | 0.15 to 0.85 |
| E12 | E9 - E10 (envelope-1 decay amount) | V | 5.00 V supply, after an S5 press | 0.1 to 5 |
| E12 | (as E12) | V | 4.75 V supply, after an S5 press | 0.1 to 4.75 |
| E12 | (as E12) | V | 5.25 V supply, after an S5 press | 0.1 to 5.25 |
| E13 | mean abs(/LFO2 - selected source); source = /N29 with S4 at square, /LFO2L with S4 at triangle | V | every evaluated point | -0.015 to 0.015 |
| E14 | period of the LFO2 square wave /N29 (successive rising crossings of VCC/2) | s | R4 at x = 0.7 | 2.216667 to 2.45 |
| E14 | (as E14) | s | R4 at x = 0.35 | 1.108334 to 1.225 |
| E15 | peak-to-peak of /N29 | V | 5.00 V supply | 4.88 to 5.02 |
| E15 | (as E15) | V | 4.75 V supply | 4.63 to 4.77 |
| E15 | (as E15) | V | 5.25 V supply | 5.13 to 5.27 |
| E16 | peak-to-peak of /LFO2L | V | 5.00 V supply | 4.016667 to 4.316666 |
| E16 | (as E16) | V | 4.75 V supply | 3.808334 to 4.108333 |
| E16 | (as E16) | V | 5.25 V supply | 4.225 to 4.525 |
| E17 | mean(/AD2 - /N8) (envelope-2 buffer offset) | V | every evaluated point | -0.015 to 0.015 |
| E18 | /AD2 at the end of the S6 press, just before release | V | 5.00 V supply, R14 at x = 0.5, standard S6 press | 2.214695 to 2.605491 |
| E18 | (as E18) | V | 4.75 V supply, R14 at x = 0.5, standard S6 press | 2.079297 to 2.470093 |
| E18 | (as E18) | V | 5.25 V supply, R14 at x = 0.5, standard S6 press | 2.350094 to 2.74089 |
| E18 | (as E18) | V | 5.00 V supply, R14 at x = 0.25, standard S6 press | 3.257429 to 3.77236 |
| E18 | (as E18) | V | 5.00 V supply, R14 at x = 0.5, longer S6 press | 2.84943 to 3.315789 |
| E19 | /AD2 during the decay, a fixed interval after S6 release (the same interval wherever evaluated) | V | 5.00 V supply, after an S6 press | 0 to 4.8 |
| E19 | (as E19) | V | 4.75 V supply, after an S6 press | 0 to 4.55 |
| E19 | (as E19) | V | 5.25 V supply, after an S6 press | 0 to 5.05 |
| E20 | E19 / E18 (envelope-2 decay ratio) | - | after an S6 press | 0.15 to 0.85 |
| E21 | E18 - E19 (envelope-2 decay amount) | V | 5.00 V supply, after an S6 press | 0.1 to 5 |
| E21 | (as E21) | V | 4.75 V supply, after an S6 press | 0.1 to 4.75 |
| E21 | (as E21) | V | 5.25 V supply, after an S6 press | 0.1 to 5.25 |
| E22 | time-average of abs(/VCF_ - M1) over the run, counted only while 0.2 V < M1 < VCC - 0.2 V (zero elsewhere); M1 = /N15 + /N4 + /N16 + 2*/MID - 4*/QUARTER | V | every evaluated point | 0 to 0.02 |
| E23 | fraction of the run with 0.2 V < M1 < VCC - 0.2 V | - | every evaluated point | 0.1 to 1.001 |
| E24 | time-average of abs(/VCA_ - M2), counted only while 0.2 V < M2 < VCC - 0.2 V; M2 = /N20 + /N21 + 2*/MID - 4*/QUARTER | V | every evaluated point | 0 to 0.02 |
| E25 | fraction of the run with 0.2 V < M2 < VCC - 0.2 V | - | every evaluated point | 0.1 to 1.001 |
| E26 | time-average, counted only while abs(/N9 - /QUARTER) < 10 mV, of abs(/N15 - W(R1; /VCC, /0)) | V | every evaluated point | 0 to 0.01 |
| E27 | as E26 (gate /N9) for abs(/N4 - W(R32; /LFO1, /0)) | V | every evaluated point | 0 to 0.01 |
| E28 | as E26 (gate /N9) for abs(/N16 - W(R11; /AD1, /0)) | V | every evaluated point | 0 to 0.01 |
| E29 | as E26 but gated by abs(/N19 - /QUARTER) < 10 mV, for abs(/N20 - W(R33; /LFO2, /0)) | V | every evaluated point | 0 to 0.01 |
| E30 | as E29 (gate /N19) for abs(/N21 - W(R12; /AD2, /NETX)) | V | every evaluated point | 0 to 0.01 |
| E31 | mean(/Q_) (R2 wiper output under the output load) | V | 5.00 V supply, 100 kOhm loads, R2 at x = 0.5 | 2.429025 to 2.449024 |
| E31 | (as E31) | V | 4.75 V supply, 100 kOhm loads, R2 at x = 0.5 | 2.307074 to 2.327073 |
| E31 | (as E31) | V | 5.25 V supply, 100 kOhm loads, R2 at x = 0.5 | 2.550976 to 2.570975 |
| E31 | (as E31) | V | 5.00 V supply, 20 kOhm loads, R2 at x = 0.5 | 2.212223 to 2.232222 |
| E32 | minimum of /VCF_ | V | 5.00 V supply | -0.05 to 5.05 |
| E32 | (as E32) | V | 4.75 V supply | -0.05 to 4.8 |
| E32 | (as E32) | V | 5.25 V supply | -0.05 to 5.3 |
| E33 | maximum of /VCF_ | V | 5.00 V supply | -0.05 to 5.05 |
| E33 | (as E33) | V | 4.75 V supply | -0.05 to 4.8 |
| E33 | (as E33) | V | 5.25 V supply | -0.05 to 5.3 |
| E34 | minimum of /VCA_ | V | 5.00 V supply | -0.05 to 5.05 |
| E34 | (as E34) | V | 4.75 V supply | -0.05 to 4.8 |
| E34 | (as E34) | V | 5.25 V supply | -0.05 to 5.3 |
| E35 | maximum of /VCA_ | V | 5.00 V supply | -0.05 to 5.05 |
| E35 | (as E35) | V | 4.75 V supply | -0.05 to 4.8 |
| E35 | (as E35) | V | 5.25 V supply | -0.05 to 5.3 |
| E36 | minimum of /OSC | V | 5.00 V supply | -0.05 to 5.05 |
| E36 | (as E36) | V | 4.75 V supply | -0.05 to 4.8 |
| E36 | (as E36) | V | 5.25 V supply | -0.05 to 5.3 |
| E37 | maximum of /OSC | V | 5.00 V supply | -0.05 to 5.05 |
| E37 | (as E37) | V | 4.75 V supply | -0.05 to 4.8 |
| E37 | (as E37) | V | 5.25 V supply | -0.05 to 5.3 |
| E38 | peak-to-peak of /OSC | V | 5.00 V supply, S1 or S3 closed | 0.15 to 5.05 |
| E38 | (as E38) | V | 4.75 V supply, S1 or S3 closed | 0.15 to 4.8 |
| E38 | (as E38) | V | 5.25 V supply, S1 or S3 closed | 0.15 to 5.3 |
| E39 | time-average of abs(/OSC - D) counted only while D and /OSC are both between 0.2 V and VCC - 0.2 V; D = 3*/MID - /N43 - /N44 | V | every evaluated point | 0 to 0.02 |
| E40 | fraction of the run with D and /OSC both between 0.2 V and VCC - 0.2 V | - | every evaluated point | 0.1 to 1.001 |
| E41 | maximum of (/LFO1L - /N34) / 470 ohm (LED1 current) | mA | every evaluated point | 0 to 10 |
| E42 | maximum of (/LFO2L - /N36) / 470 ohm (LED2 current) | mA | every evaluated point | 0 to 10 |
| E43 | maximum of (/AD1 - /N13) / 470 ohm (LED3 current) | mA | every evaluated point | 0 to 10 |
| E44 | maximum of (/AD2 - /N14) / 470 ohm (LED4 current) | mA | every evaluated point | 0 to 10 |
| E45 | mean supply current drawn from J1 pin 2 (/VCC) (drawn current positive) | mA | every evaluated point | 0.5 to 50 |
| E46 | the simulation runs to completion (no convergence failure) | - | every evaluated point | run completes |
| E47 | maximum of /AD1 | V | neither S5 nor S6 pressed | -0.015 to 0.025 |
| E48 | maximum of /AD2 | V | neither S5 nor S6 pressed | -0.015 to 0.025 |
| E49 | peak-to-peak of /OSC after settling | V | S1 open, S3 open | 0 to 0.03 |
| E50 | mean of /OSC after settling | V | S1 open, S3 open | 2.48 to 2.52 |
| E51 | peak-to-peak of /OSC after settling | V | S1 closed, S3 open, S2 at triangle | 0.949544 to 1.049495 |

4. **Mechanical** (KiCad board coordinates, mm; z = 0 at the top board surface, +z toward the lid; board 1.6 mm thick, bottom at z = −1.6). All parts are on the front side. The underside is reserved for through-hole leads, solder joints, the `/0` copper and the standoffs; no part body may be mounted there. This is enforced by five frozen back-side keep-out rule areas on B.Cu that forbid footprints only (tracks, vias, pads and copper zones are allowed in them). Together they cover the whole outline except two cut-outs around the back courtyards of the locked slide switches S2 and S4. Rectangles (x0, y0)–(x1, y1): (10.00, 10.00)–(129.38, 86.09); (10.00, 91.39)–(129.38, 97.63); (10.00, 86.09)–(34.78, 91.39); (46.18, 86.09)–(63.99, 91.39); (75.39, 86.09)–(129.38, 91.39). A part flipped to the back side has a back courtyard. That courtyard either touches one of these areas (KiCad reports items not allowed) or overlaps the back courtyard of S2/S4 (courtyard overlap). Either way the board fails item 2.
   - Board and mounting: the outline includes four Ø3.3 mm mounting holes at (13.81,13.175), (125.57,13.175), (13.81,94.455), (125.57,94.455), each surrounded by a frozen Ø7.0 copper keep-out (both layers, no tracks, vias, pads or zones). The board is held by M3 pan-head screws (head at most Ø5.6) from the top into 6.0 mm M3 hex standoffs (5.5 mm across flats, at most 6.35 mm across corners) standing on the enclosure floor; the enclosure itself never touches the board.
   - Enclosure: cavity = outline + 2.05 mm per side (x 7.95–131.43, y 7.95–99.68), inner floor z = −7.6, lid inner face z = 13.0 (lid 1.5 mm thick). The lid has one rectangular opening per locked operating part, equal to the XY bounding rectangle of that part's through-lid keep-out boxes listed below, enlarged by 1.60 mm per side (for the headers this is x 9.4–21.6).
   - Assembly space: every part body and lead must lie inside the box x/y = outline, z −7.4 to 12.5, which is extended upward only by the through-lid channels (each through-lid keep-out box below enlarged 0.25 mm per side, from z 12.5 to the top of that box). No movable part can use those channels, because each is above its own locked part.
   - Production tolerances these margins are built for (engineering basis, not separately graded): board outline milled to ±0.10 mm and holes positioned to ±0.075 mm; every SMD body centred within 0.10 mm of its land pattern; enclosure features ±0.15 mm; TL3342, slide-switch and header bodies at most 0.20 mm larger than nominal per side; DO-35 leads at least 0.45 mm with the body at most 0.5 mm above the board; the mating plug floats at most 0.10 mm on the header posts. The guard boxes and enlarged courtyards below absorb these deviations, so the 0.20 mm clearances are checked on the nominal part bodies of item 4.
   - Clearances: 0.20 mm between any part and the enclosure, between any keep-out box (including guard boxes) and any part it does not belong to, and between the bodies of any two parts. Overlapping front courtyards fail DRC (item 2); the frozen front courtyards (footprint-local x0, y0, x1, y1 at 0°) are DIP-8 −1.1, −1.9, 8.7, 9.5; DO-35 −1.05, −1.3, 8.67, 1.3; R_0805 −1.68, −0.95, 1.68, 0.95; C_0805 −1.7, −0.98, 1.7, 0.98; C_1206 −2.3, −1.15, 2.3, 1.15; 3296W −7.85, −2.95, 2.75, 2.95; TL3342 −4.25, −3.0, 4.25, 3.0; LED −1.15, −2.55, 3.8, 2.55; headers −1.8, −1.8, 1.8, and 4.35 (1×2), 9.4 (1×4), 11.95 (1×5). The slide switches S2/S4 have no front courtyard, so their body is protected by the slide-switch body box below.
   - Keep-out boxes (absolute x/y, z; "own part" is the only part allowed inside; 56 boxes in total): trimmer tool channel, own trimmer, a 5.0 × 5.0 square centred on the screw axis at footprint origin + (0.955, 1.15), z 11.05–24.5; contact plunger, own TL3342, 4.0 × 4.0 centred on the contact, z 1.54–14.5; slide lever, own switch, x origin−0.25 to origin+4.25, y origin±1.25, z 4.7–14.5; slide-switch body, own switch, x origin−3.2 to origin+7.2, y origin±3.5, z 0–8.7 (S2: x 35.28–45.68, y 85.24–92.24; S4: x 64.49–74.89, same y); LED light channel, own LED, 3.4 × 3.4 centred at origin + (1.27, 0), z 8.3–14.5; header mating box, own header, x 12.5–18.5, y J1 17.00–25.54, J2 31.00–44.62, J3 50.00–58.54, J4 64.00–80.16, z 0–22.54; header mating guard, own header, x 12.15–18.85, y = mating range extended 0.75 at each end, z 0–12.3; header grip zone, own header, x 11.0–20.0, same y as the mating box, z 2.0–22.54; header grip guard, own header, x 10.15–20.85, y = mating range extended 1.25 at each end, z 2.0–12.3 (parts whose body top is below z 2.0 – the 0805/1206 passives – may sit under the grip zone and grip guard if they keep 0.20 mm from the mating box and mating guard; DIP-8 and DO-35 bodies may not); screw-head zone, no part, a 6.0 × 6.0 square centred on each mounting hole, z 0–12.5; screw-head guard, no part, x hole±3.55, y hole±4.0, clipped to the outline, z 0–12.3; standoff zone, no part, x hole±3.3, y hole±3.0, z −7.35 to −1.6; standoff guard, no part, x hole±3.8, y hole±3.75, clipped to the outline, z −7.35 to −1.6.
   - Part bodies (used for the mechanical, collision and silkscreen checks). Footprint-local coordinates at 0°, x right, y down as in the KiCad footprint editor, relative to the footprint origin; rotate them with the part. "Outer" is a rectangle that contains the whole body outline seen from above (body plus leads above the board); "core" is a rectangle that lies entirely inside that outline. Top = highest point above the board top; leads = how far leads reach below the board top.

     | Footprint (references) | outer x0, y0, x1, y1 | core x0, y0, x1, y1 | top | leads |
     |---|---|---|---|---|
     | DIP-8_W7.62mm (IC1–IC6) | −0.14, −0.84, 7.76, 8.46 | 0.66, −0.83, 6.96, 8.45 | 3.68 | 3.3 |
     | D_DO-35_SOD27_P7.62mm_Horizontal (D1–D4) | −0.26, −1.02, 7.88, 1.02 | 1.98, −0.91, 5.64, 0.91 | 2.51 | 2.5 |
     | R_0805_2012Metric (29 resistors R5–R10, R15–R31, R36–R41) | −1.01, −0.61, 1.01, 0.61 | −1.01, −0.57, 1.01, 0.57 | 0.45 | 0 |
     | C_0805_2012Metric (C3, C4, C5, C8, C9, C10, C11, C12) | −1.01, −0.64, 1.01, 0.64 | −1.01, −0.57, 1.01, 0.57 | 1.25 | 0 |
     | C_1206_3216Metric (C1, C2, C6, C7) | −1.61, −0.81, 1.61, 0.81 | −1.61, −0.76, 1.61, 0.76 | 1.60 | 0 |
     | Potentiometer_Bourns_3296W_Vertical (R1–R4, R11–R14, R32–R35) | −7.32, −2.42, 2.24, 2.43 | −7.31, −1.93, 2.23, 2.30 | 11.05 | 6.02 |
     | SW_SPST_TL3342 (S1, S3, S5, S6; origin = centre) | −3.21, −2.61, 3.21, 2.61 | −2.08, −2.08, 2.08, 2.08 | 1.54 | 0 |
     | SW_Slide_SPDT_Straight_CK_OS102011MS2Q (S2, S4) | −2.31, −2.17, 6.32, 2.16 | −1.66, −2.16, 5.66, 2.05 | 8.70 | 2.8 |
     | LED_D3.0mm (LED1–LED4) | −0.25, −1.91, 3.18, 1.91 | 0.02, −1.43, 2.49, 1.43 | 8.30 | 2.5 |
     | PinHeader_1x02_P2.54mm_Vertical (J1, J3) | −1.28, −1.28, 1.28, 3.82 | −1.02, −1.15, 1.02, 3.69 | 8.54 | 3.0 |
     | PinHeader_1x04_P2.54mm_Vertical (J2) | −1.28, −1.28, 1.28, 8.90 | −1.02, −1.02, 1.02, 8.64 | 8.54 | 3.0 |
     | PinHeader_1x05_P2.54mm_Vertical (J4) | −1.28, −1.28, 1.28, 11.44 | −1.02, −0.96, 1.02, 11.12 | 8.54 | 3.0 |

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: R1, R2, R3, R4, R11, R12, R13, R14, R32, R33, R34, R35, S1, S2, S3, S4, S5, S6, LED1, LED2, LED3, LED4, J1, J2, J3, J4.

Permitted assembly sides: C1 on F.Cu; C10 on F.Cu; C11 on F.Cu; C12 on F.Cu; C2 on F.Cu; C3 on F.Cu; C4 on F.Cu; C5 on F.Cu; C6 on F.Cu; C7 on F.Cu; C8 on F.Cu; C9 on F.Cu; D1 on F.Cu; D2 on F.Cu; D3 on F.Cu; D4 on F.Cu; IC1 on F.Cu; IC2 on F.Cu; IC3 on F.Cu; IC4 on F.Cu; IC5 on F.Cu; IC6 on F.Cu; R10 on F.Cu; R15 on F.Cu; R16 on F.Cu; R17 on F.Cu; R18 on F.Cu; R19 on F.Cu; R20 on F.Cu; R21 on F.Cu; R22 on F.Cu; R23 on F.Cu; R24 on F.Cu; R25 on F.Cu; R26 on F.Cu; R27 on F.Cu; R28 on F.Cu; R29 on F.Cu; R30 on F.Cu; R31 on F.Cu; R36 on F.Cu; R37 on F.Cu; R38 on F.Cu; R39 on F.Cu; R40 on F.Cu; R41 on F.Cu; R5 on F.Cu; R6 on F.Cu; R7 on F.Cu; R8 on F.Cu; R9 on F.Cu.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.2 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 15 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
