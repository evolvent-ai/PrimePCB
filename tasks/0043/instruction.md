This is a fixed-circuit PCB placement and routing task. The matching schematic is available at `/app/inputs/board/design.kicad_sch`; use it to understand component roles, signal flow and local circuit loops.

The fixed circuit is evaluated using the 13 published electrical cases with the geometry-derived nominal interconnect model. The named copper requirements below assess layout and routing quality.

The shunt_ratio identity uses the actual R56 and R49 terminal voltage drops, with a ±0.2 mV bound in both ideal and parasitic simulations.

Complete the PCB layout for a 40 × 41 mm two-layer programmable, monitored I/O supply module. The schematic is frozen. `/app/design.kicad_pcb` already holds the complete circuit (all 27 footprints with their values, pad nets and 3D model declarations), the outline with its two mounting holes, and the 1.6 mm stackup. The three headers sit at their housing positions; the other 24 parts are parked outside the outline, and there is no copper yet. Place and route a finished, manufacturable board and save it back to `/app/design.kicad_pcb`.

The circuit, in the board's net names: J1 brings in `/V5`, `/V33` and common `/0`; J3 is the host port (`/SDA`, `/SCL`, enable request `/ENVA`, open-drain fault output `/ALERT`, `/0`); J4 feeds the load (`/OUT`, remote sense `/VSENSE`, `/0`). Regulator U31 (TPS73101, SOT-23-5) runs from `/V5`, is enabled by `/EN` and regulates `/FB`; its output `/RAW` passes through R56 (0.33 Ω guard) to `/SHUNT_H` and then R49 (0.15 Ω current shunt) to `/OUT`. The divider R34 (59 kΩ, `/OUT` to `/FB`) and R35 (24.3 kΩ, `/FB` to `/0`) samples `/OUT` after both resistors, so the load voltage excludes the shunt drop. DAC U20 (DAC081C081, SOT-23-6, on `/V33`) drives `/VDAC`, which injects current into `/FB` through R33 (49.9 kΩ), so a higher code gives a lower output. C82 (4.7 µF) and C59 decouple `/V5`, C83 (4.7 µF) holds up `/OUT`, and R42 and R58 (2.2 kΩ) discharge it. Monitor U21 (INA233, 0.5 mm-pitch MSOP-10, address straps on `/0`, open-drain alert `/MONALERT`) measures across R49 only: R30 (4.7 Ω) runs from R49's `/SHUNT_H` end to `/SENSE_P`, R54 (4.7 Ω) from its `/OUT` end to `/SENSE_N`, and C58 sits across the pair; its bus input `/BUSIN` is `/VSENSE` filtered by R60 (470 Ω) and C91 (1 nF), with D17 clamping `/VSENSE` to `/0`. C84, C55 and C56 bypass `/V33`, and R55 (10 kΩ) joins `/ENVA` to `/EN`. D19 (BAT54C) has its common cathode on `/MONALERT` and its anodes on `/EN` and `/ALERT`, so the monitor's latched over-current warning pulls both the regulator enable and the host ALERT line low until the host clears it.

## Submission

Finish `/app/design.kicad_pcb` in place. Submit this PCB file. The schematic, mechanical models, physical conditions and electrical requirements are under `/app/inputs/`.

## Acceptance

All published acceptance requirements are mandatory. When evaluation completes, the reward is 1 if every requirement passes and 0 if any requirement fails. There is no partial credit.

Preserve the components, references, values, packages, pad-to-net mapping, board outline, copper layers, stackup, keepouts and fixed component poses. Fixed components: J1, J3, J4.

Minimum fabrication dimensions (mm): track width 0.2; copper clearance 0.2; via diameter 0.6; drill diameter 0.3; annular ring 0.15; copper-to-edge clearance 0.25; hole clearance 0.25; silkscreen clearance 0.15; text height 0.8; text stroke 0.12. Connect every required net with actual copper and keep different nets isolated. Silkscreen clearance and text dimensions apply to the finished board.

Keep the PCB, component bodies and connector/control access volumes inside the permitted assembly space. Housing/access clearance is 0.3 mm. Components must not interpenetrate each other or the PCB. The enclosure and permitted space are supplied as `/app/inputs/board/enclosure.step` and `/app/inputs/board/permitted-assembly-space.step`.

Preserve the supplied schematic connectivity, including every physical pad that shares a logical pin or net. Every required connection must be made by actual copper.

The `rules` list in `/app/inputs/engineering-requirements.json` specifies the required component/pin endpoints, networks, measurement definitions, numerical limits and exceptions. Requirements cover functional paths, local feed/return connections, sensitive signals, reference returns, supply branches and board-wide routing.

Route on the existing copper layers using tracks, arcs, vias and permitted copper zones. Copper-zone and routing constraints are specified in `layout_conditions` in `/app/inputs/engineering-requirements.json`.

## Electrical requirements

The `electrical_conditions` object in `/app/inputs/engineering-requirements.json` supplies 13 operating cases, source and load conditions, analyses, measurement windows, device models and inclusive numerical limits. `{{DUT}}` denotes the circuit assembled from the submitted PCB.

Electrical acceptance uses the PCB R/L/C interconnect model and physical conditions in `/app/inputs/physical-contract.json`.

## Routing quality

Straight tracks must follow 45-degree increments within 0.5 degrees; arcs are permitted. Movable components must use 90-degree orientation increments; fixed poses remain unchanged. Component references must be visible on the component-side silkscreen, horizontal or vertical within 0.5 degrees of a 90-degree increment, and within 4.5 mm of the footprint pad envelope. Avoid removable staircases and unnecessary bends: a DRC-valid replacement must retain all published electrical-layout limits, endpoints and copper connectivity, while removing at least two bends without increasing length. Reference-plane tracks must be removed when their deletion preserves all refilled physical copper, vias and manufacturing constraints. Silkscreen must satisfy the published clearance and text dimensions.

## Routing limits

For paths governed by an endpoint budget, the allowed planar copper length is three times the endpoint distance plus 5 mm per nominated leg. Width, layer-transition, clearance, overlap, reference-return and whole-board routing limits are specified in the corresponding rules in `/app/inputs/engineering-requirements.json`.
