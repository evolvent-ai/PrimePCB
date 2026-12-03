This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

Electrical acceptance uses all published operating cases with the geometry-derived interconnect model described below.

You are finishing the PCB of a eurorack-style slope generator module (an attack/decay envelope and cycling function generator) in KiCad 9. The unfinished two-layer board is `/app/design.kicad_pcb`. Its pad nets already define the whole circuit: CV attenuation and buffered rise/fall control (a dual op-amp, three trimmers, a two-position DIP selector), a complementary bipolar current bridge charging a 22 nF timing capacitor buffered by a second dual op-amp, a quad Norton comparator for trigger, gate latch and end-of-cycle detection, slide switches for linear/exponential and one-shot/auto-cycle operation, a Zener-clamped END output, the SLOPE output with a peak trimmer, a transistor-driven status LED, local bypass for the three IC packages and two reservoir capacitors.

J1 (power: +12 V, return, −12 V), J2 (CV, EXPO CV, GATE, TRIG, return) and J3 (SLOPE, END, return) are fixed vertical pin headers. Every other component starts outside the outline and must be placed on the board. Do not change any value, part or net. Performance beyond the operating checks listed below (noise, temperature drift, retrigger behaviour, EMC) is out of scope.

Coordinates are KiCad board millimetres. Z is measured upward from the top surface of the 1.6 mm board. The outline is the rectangle (100, 100)–(210, 200). The module sits in a cover whose cavity is X 99.5–210.5, Y 99.5–200.5, Z −6.6 to +11.4, with 1.0 mm walls, floor and lid. The lid has these through openings: connector slots X 99.9–107.1 × Y 102.4–114.68, X 99.9–107.1 × Y 136.4–153.76 and X 202.9–210.1 × Y 136.4–148.68; four 4.4 × 4.4 mm trimmer access holes centred at (125.955, 106.14), (137.955, 106.14), (149.955, 106.14) and (161.955, 106.14); selector windows X 123.8–130.2 × Y 189.8–194.2, X 138.8–145.2 × Y 189.8–194.2 and X 156.1–162.1 × Y 190.4–196.1; and a 5.0 mm round LED window centred at (196.27, 120.0).

Every component body, including its leads, must keep at least 0.3 mm from the cover. The four trimmers go under the four access holes in any order, the two slide switches under the first two selector windows in either order, the DIP selector under the third window, and the status LED must protrude through its window. Each trimmer carries a screwdriver column 3.2 × 3.2 mm in plan, centred on its adjusting screw and rising from Z 11.15 to Z 23.15. Each slide switch carries a finger column of 5.2 × 3.2 mm centred at footprint-local (2.0, 0) over its actuator travel, and the DIP selector carries a 4.8 × 4.5 mm column centred at footprint-local (4.1, 1.25) over its two actuators; these rise from Z 8.0 (slide switch) and Z 7.0 (DIP selector) to Z 22. Every column must pass through its opening with 0.3 mm clearance and keep 0.3 mm from every other component.

Component bodies are given footprint-local and unrotated, with KiCad axes. The 3296W trimmer spans X −7.305…2.225, Y −2.41…2.42, is 11.05 mm high, has its adjusting screw at (0.955, 1.14) and leads reaching 6.02 mm below the mounting surface. The slide switch spans X −2.30…6.30, Y −2.15…2.15, is 8.7 mm high with its actuator between X 0 and 4, and its leads and pegs reach 2.8 mm below. The DIP selector spans X −1.14…8.76, Y −2.40…4.86, is 6.75 mm high with actuators within X 4.0…5.7, Y −0.74…3.2, and leads reaching 3.2 mm below. The 5 mm LED has its axis at (1.27, 0), a flange spanning X −1.23…4.17, Y −2.9…2.9, a 4.9 mm body and a dome 11.6 mm high that narrows to about 2.0 mm diameter at Z 11.4; its leads reach 2.5 mm below. The 6.3 mm electrolytic occupies X −1.9…4.4, Y −3.15…3.15, 6.3 mm high, with leads reaching 2.0 mm below. SOIC-14 is 8.7 × 6.0 mm and SOIC-8 4.9 × 6.0 mm, both 1.75 mm high; SOT-23 is 2.5 × 3.0 × 1.2 mm; SOD-123F 3.5 × 1.6 × 1.1 mm; SOD-323 2.5 × 1.25 × 1.11 mm; 0805 resistors 2.0 × 1.2 × 0.45 mm and 0805 capacitors 2.0 × 1.25 × 1.25 mm. Pin headers are 2.54 mm wide and 8.54 mm tall, with pins reaching 3.0 mm below.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J2, J3.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.3; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 17 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
