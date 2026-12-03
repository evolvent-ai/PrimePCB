You are finishing the two-layer controller board of a Raspberry Pi Zero amiibo
automation box in KiCad 9. `/app/design.kicad_pcb` already holds the final
components, values, footprints and pad nets; the board outline is the rectangle
(100, 100)–(230, 145) mm, 1.6 mm thick, with twelve 2.7 mm M2.5 screw holes.
Their radius-3.5 mm rule areas and an NFC reader antenna keepout, rectangle
X 143–183, Y 113–131, are already in the file; both stop copper, not parts.
D1–D5 and R1–R5 start outside the outline; place them inside it, rotating only
within the mechanical limits, and route the whole board.

J1 is a 2×20 2.54 mm pin header fixed at (189.225, 138.971) rotated 270°. The Pi Zero
reaches it through a 40-way IDC ribbon socket, so keep the box X 137.095–193.095,
Y 136.741–143.741, Z 2.5–24.0 at least 0.3 mm from every other part. Eleven fixed 6 mm tactile
switches connect a Pi GPIO pin to a ground pin: SW1 J1-37, SW2 J1-29, SW3 J1-35
and SW4 J1-31 to pin 39; SW5 J1-23, SW6 J1-21 and SW7 J1-19 to pin 25; SW8 J1-13,
SW9 J1-11, SW10 J1-15 and SW11 J1-7 to pin 9. Five indicator channels are a 220 Ω resistor in
series with an LED, anode toward the resistor: J1-18 → R1 → D1 → pin-25 ground;
J1-38 → R2 → D2 and J1-40 → R3 → D3 → pin-39 ground; J1-12 → R4 → D4 and
J1-16 → R5 → D5 → pin-9 ground. The three ground pins are separate nets
(`Net-(J1-Pad9)`, `Net-(D1-Pad1)`, `Net-(J1-Pad39)`); never join them.

Coordinates below are KiCad board X/Y (Y down); heights are Z above the board top,
whose bottom is Z −1.6; back-side parts mirror below it. The housing cavity is the
outline grown 1.0 mm on every side, its back cover is at Z −4.0, and the 3 mm thick
faceplate spans Z 4.5–7.5. The faceplate has through openings of radius 3.0 mm at
the switch plungers (111.0, 122.5), (121.0, 112.5), (121.0, 132.5), (131.0, 122.5),
(149.66, 107.25), (165.0, 107.25), (180.34, 107.25), (196.0, 122.5), (209.0, 112.5),
(209.0, 132.5), (222.0, 122.5), four indicator windows of radius 3.0 mm at
(106.5, 106.0), (106.5, 139.0), (223.5, 106.0), (223.5, 139.0), and a cable slot
X 136.595–193.595, Y 136.241–144.241. Each screw hole carries a radius-3.0 mm housing
boss from Z 0.4 up to the faceplate and another from the back cover up to Z −2.0.
Nothing may lie outside the cavity below the faceplate or those openings above it,
and every part keeps 0.3 mm from the housing.
Which LED takes which window is yours to choose.

Footprint-local body extents (KiCad axes, 0°, pad 1 at origin): 5 mm LED lens
radius 2.45 centred (1.27, 0), rising to Z 11.6 above a radius-2.9 flange at Z
3.0–4.0 that is cut flat at x −1.23; 3 mm right-angle LED x −0.3…3.17, y −0.3…6.57,
Z 3.9; resistor x −0.33…7.95, y ±0.87, Z 1.67; switch base x −0.15…6.45, y
−0.75…5.25, Z 3.6, cap x 0.65…5.65, y −0.25…4.75 to Z 4.1, plunger radius 1.9 centred (3.25, 2.25) to Z 5.0; header
x −1.27…3.81, y −1.27…49.53, plastic Z 2.5, pins to Z 8.54. Leads reach Z −2.0 to
−3.5 below the mounting side.

Electrically, each indicator GPIO driven 0 → 3.3 V must draw 3–10 mA while high
and under 1 µA while low. With every switch GPIO pulled up to 3.3 V through
47 kΩ, pressing one switch must pull its GPIO below 0.1 V and return 60–80 µA
into its own ground pin only, leaving all other GPIOs high; released, its GPIO
must stay above 3.2 V.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, SW1, SW2, SW3, SW4, SW5, SW6, SW7, SW8, SW9, SW10, SW11.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 2 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
