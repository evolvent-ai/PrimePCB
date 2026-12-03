Complete the placement and routing of `/app/design.kicad_pcb`. The board holds a fixed-netlist audio phaser with manual stage controls. U1 (OPA2134 dual, SOIC-8, like U2-U5) provides an AC-coupled input buffer, whose output is DRY, and a feedback summer whose output is STAGE0. Six cascaded first-order allpass stages turn STAGE0 into STAGE6. Stage k (k = 1 to 6) is tuned by RV90k, a 100 kOhm Bourns 3296W trimmer wired as a rheostat. Its pin 1 is on the stage's non-inverting node, and its wiper and pin 3 are on /0. STAGE6 is AC-coupled to WET, which feeds back to the summer through RV201 (10 kOhm 3296W, pin 1 on /0, pin 3 on WET) and drives the dry/wet mixer U5, whose output is OUT. Every pad net is already assigned in the board file. J1 takes external +/-12 V rails (pin 1 /VP, pin 2 /0, pin 3 /VN). J2 carries /IN on pin 1, /0 on pin 2, and /OUT, /DRY and /WET on pins 3 to 5.

The board is 1.6 mm thick with two copper layers (F.Cu, B.Cu). Its outline is the rectangle from (100, 100) to (185, 180) in KiCad coordinates (X right, Y down). Four 3.2 mm mounting holes are centred 3.5 mm in from each corner. Each hole has a 7 mm copper keepout (no tracks, vias or zones), which must stay unchanged. J1 and J2 are fixed on the front side at 0 degrees. Pin 1 of J1 is at (102.54, 110.00) and pin 1 of J2 at (182.46, 110.00), with the pins running towards +Y at 2.54 mm pitch. In the unfinished board every other component is parked outside the outline and nothing is routed. Every component must end up on the board.

Component sizes are plan size (length along the footprint X x width) x height above the mounting surface. They include leads and are centred on the footprint anchor unless noted. 0805 resistor: 2.0 x 1.2 x 0.45 mm. 0805 capacitor: 2.0 x 1.25 x 1.25 mm. SOIC-8: 6.0 x 4.9 x 1.75 mm. C201 and C402 film capacitors: 7.0 x 2.5 mm, from 1.0 mm left of pin 1 to 6.0 mm right of it, 10.0 mm high, with leads 1.9 mm below the mounting surface. C307 is the same, but 3.5 mm wide. C7 and C8 radial electrolytics: 6.3 mm diameter, 6.3 mm high, with leads 2.0 mm below. 3296W trimmer: body 9.53 x 4.83 mm, from 7.305 mm left of pin 1 to 2.225 mm right of it and within 2.42 mm of the pin row. The body is 10.03 mm high and the screw top is at 11.05 mm. Pins 2 and 3 are 2.54 mm and 5.08 mm left of pin 1, and the leads reach 6.02 mm below. Header bodies: 2.54 mm wide and N x 2.54 mm long, from 1.27 mm before pin 1 to 1.27 mm past the last pin, 2.54 mm high. The pins rise to 8.54 mm and the tails reach 3.0 mm below.

The board is screwed into a closed metal case. CAD coordinates are X = KiCad X, Y = -KiCad Y, Z = 0 at the PCB top and Z = -1.6 at its bottom. The case floor top is at Z = -6.62. The 1.5 mm walls stand 1.0 mm outside the board edge, and the 1.5 mm lid has its underside at Z = +13.0. Four 6 mm diameter posts under the holes rise from the floor to 0.3 mm below the board bottom. The lid has these openings, in KiCad X/Y: a tuning slot at X 108.0-174.0, Y 168.6-175.4; a feedback window at X 135.0-148.0, Y 103.0-111.0; and harness windows at X 98.8-106.3, Y 106.2-119.8 (above J1) and X 178.7-186.2, Y 106.2-124.9 (above J2). The permitted assembly space is the cavity inset by 0.3 mm, minus the post columns, plus each opening (also inset by 0.3 mm) extended up to Z = +27.5. The 0.3 mm is 0.1 mm outline tolerance + 0.1 mm placement tolerance + 0.1 mm wall tolerance. The access boxes listed below for RV901-RV906 and RV201 are their screwdriver channels, and those for J1 and J2 are the mating socket and its vertical wires. Because every box must stay inside the permitted space, each channel rises through an opening: RV901-RV906 through the tuning slot and RV201 through the feedback window. Components may be placed on either side wherever they fit.

Electrical conditions: +/-12 V on J1, a sine/AC source on IN, 100 kOhm from OUT to /0, at 25 C. FEEDBACK is the fraction of RV201's track between pin 1 and the wiper, and TUNEk is the same fraction for RV90k. Nominal is FEEDBACK 0.2 with every TUNE at 0.2. Gain means |V(node)| / |V(IN)| from small-signal AC analysis. The nominal limits must also hold at +/-11.5 V, at +/-12.5 V and with a 10 kOhm load. "Staggered" means TUNE1-TUNE6 = 0.12, 0.16, 0.20, 0.24, 0.28, 0.32. STAGE gains apply to each of STAGE0-STAGE6. DRY gain must be 0.947-1.048 at every listed frequency and setting.

| OUT gain | 100 Hz | 250 Hz | 500 Hz | 1 kHz | 2 kHz | 5 kHz | 10 kHz |
|---|---|---|---|---|---|---|---|
| Nominal | 0.764-0.850 | 0.629-0.700 | 0.351-0.393 | 0.641-0.714 | 1.129-1.253 | 0.273-0.307 | 0.858-0.954 |
| All TUNE 0.08 | 0.576-0.642 | 1.059-1.176 | 0.629-0.701 | 0.283-0.318 | 1.009-1.120 | 1.211-1.343 | 0.232-0.262 |
| All TUNE 0.6 | 0.766-0.852 | 0.558-0.623 | 0.280-0.315 | 1.066-1.183 | 0.255-0.287 | 0.920-1.022 | 1.106-1.228 |
| Staggered | 0.783-0.871 | 0.571-0.637 | 0.442-0.494 | 0.543-0.605 | 1.164-1.291 | 0.270-0.304 | 0.851-0.945 |
| FEEDBACK 0 | 0.642-0.715 | 0.724-0.805 | 0.467-0.521 | 0.756-0.841 | 0.909-1.010 | 0.425-0.475 | 0.800-0.889 |
| FEEDBACK 0.55 | 0.901-1.001 | 0.544-0.607 | 0.279-0.313 | 0.544-0.607 | 1.346-1.493 | 0.200-0.227 | 0.876-0.973 |

| WET gain | 100 Hz | 250 Hz | 500 Hz | 1 kHz | 2 kHz | 5 kHz | 10 kHz |
|---|---|---|---|---|---|---|---|
| Nominal | 0.651-0.725 | 0.746-0.829 | 0.777-0.864 | 0.882-0.980 | 1.284-1.424 | 0.736-0.818 | 1.065-1.182 |
| All TUNE 0.08 | 0.626-0.697 | 1.064-1.181 | 0.838-0.931 | 0.739-0.823 | 1.161-1.289 | 1.332-1.478 | 0.724-0.805 |
| All TUNE 0.6 | 0.540-0.602 | 0.876-0.974 | 0.701-0.780 | 1.194-1.325 | 0.725-0.806 | 1.122-1.245 | 1.228-1.363 |
| Staggered | 0.651-0.725 | 0.719-0.800 | 0.827-0.919 | 0.825-0.917 | 1.310-1.453 | 0.734-0.817 | 1.060-1.176 |
| FEEDBACK 0 | 0.461-0.515 | 0.771-0.857 | 0.892-0.991 | 0.932-1.035 | 0.942-1.046 | 0.936-1.040 | 0.908-1.009 |
| FEEDBACK 0.55 | 0.855-0.951 | 0.688-0.765 | 0.701-0.780 | 0.809-0.899 | 1.642-1.821 | 0.639-0.712 | 1.160-1.287 |

| STAGE gain | 100 Hz | 250 Hz | 500 Hz | 1 kHz | 2 kHz | 5 kHz | 10 kHz |
|---|---|---|---|---|---|---|---|
| Nominal | 1.148-1.274 | 0.862-0.958 | 0.809-0.900 | 0.892-0.991 | 1.287-1.428 | 0.736-0.819 | 1.065-1.182 |
| All TUNE 0.08 | 1.104-1.226 | 1.230-1.365 | 0.872-0.969 | 0.747-0.831 | 1.164-1.292 | 1.333-1.478 | 0.724-0.806 |
| All TUNE 0.6 | 0.953-1.059 | 1.013-1.125 | 0.730-0.812 | 1.207-1.339 | 0.727-0.809 | 1.122-1.246 | 1.228-1.363 |
| Staggered | 1.148-1.274 | 0.831-0.924 | 0.861-0.957 | 0.834-0.927 | 1.314-1.457 | 0.735-0.817 | 1.060-1.177 |
| FEEDBACK 0 | 0.943-1.048 | 0.946-1.051 | 0.947-1.052 | 0.947-1.052 | 0.945-1.050 | 0.937-1.041 | 0.908-1.009 |
| FEEDBACK 0.55 | 1.397-1.550 | 0.774-0.861 | 0.724-0.806 | 0.816-0.907 | 1.647-1.825 | 0.640-0.712 | 1.160-1.288 |

At nominal, OUT gain must also be 0.216-0.245 at 417.4 Hz, 0.246-0.277 at 1309.0 Hz and 0.245-0.276 at 4480.4 Hz (notches), and 0.930-1.033 at 149.6 Hz, 1.231-1.366 at 765.5 Hz, 1.245-1.381 at 2182.6 Hz and 0.987-1.096 at 13684 Hz (peaks).

The transient cases drive a sine on IN and are measured after settling: from 110 to 120 ms for 1 kHz, from 60 to 160 ms for 100 Hz, and from 118 to 120 ms for 5 kHz. Peak-to-peak limits are in volts. The fundamental gain is the amplitude of the OUT fundamental divided by the drive amplitude. In every transient case, the averages of OUT, DRY, WET and each STAGE must lie within +/-2 mV. The second plus third harmonic of OUT must not exceed 0.005 of the fundamental (root-sum-square ratio). Each rail source must deliver an average of 5 to 50 mA.

| Transient case | OUT p-p | WET p-p | DRY p-p | each STAGE p-p | Fundamental gain |
|---|---|---|---|---|---|
| Nominal, 0.25 V at 1 kHz (also with 10 kOhm load) | 0.322-0.355 | 0.443-0.488 | 0.475-0.524 | 0.448-0.494 | 0.644-0.711 |
| Nominal, 0.25 V at 100 Hz | 0.384-0.423 | 0.327-0.361 | 0.473-0.522 | 0.576-0.635 | 0.767-0.847 |
| Nominal, 0.25 V at 5 kHz | 0.138-0.152 | 0.370-0.407 | 0.475-0.524 | 0.370-0.408 | 0.276-0.304 |
| Nominal, 1 V at 1 kHz | 1.288-1.423 | 1.770-1.955 | 1.900-2.098 | 1.789-1.976 | 0.644-0.711 |
| FEEDBACK 0.55, 0.25 V at 1 kHz | 0.274-0.302 | 0.406-0.448 | 0.475-0.524 | 0.410-0.452 | 0.547-0.604 |

## Manufacturing and assembly requirements

Minimum copper clearance 0.2 mm; track width 0.2 mm;
via diameter 0.6 mm; drill 0.3 mm;
annular ring 0.15 mm; copper-to-edge clearance
0.3 mm; hole clearance 0.25 mm.
Silkscreen text height at least 0.8 mm and stroke at least
0.12 mm. Silkscreen spacing, measured from the printed
outline (stroke width included), applies separately to each kind of neighbour:
- other silkscreen on the same side (text, lines and footprint graphics):
  at least 0.15 mm;
- the board edge: at least 0.15 mm, and no silkscreen outside the outline;
- exposed copper (pad solder-mask openings): silkscreen must not overlap
  them; no further spacing is required.
Silkscreen lying over tracks, vias or zones covered by solder mask is allowed in
itself; such text must still meet the silkscreen, edge, exposed-copper and
component-body spacing rules. Keep pads inside the outline.

Keep the board, all component bodies and connector access volumes inside the
housing's assembly space, with at least 0.3 mm
clearance to the housing. Component bodies must not interpenetrate each other
or the PCB. Connector access volumes must not intersect the PCB and must keep
that same clearance from every component except their own connector.

Connector access boxes follow each footprint's placement and rotation. Local
coordinates are X right, Y opposite KiCad Y, Z above the mounting surface:
- J1: local minimum [-3, -8.08, 1] mm, size [6, 11.08, 20] mm.
- J2: local minimum [-3, -13.16, 1] mm, size [6, 16.16, 20] mm.
- RV201: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV901: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV902: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV903: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV904: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV905: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.
- RV906: local minimum [-7.305, -2.42, 11.15] mm, size [9.53, 4.83, 14.0] mm.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.3; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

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
