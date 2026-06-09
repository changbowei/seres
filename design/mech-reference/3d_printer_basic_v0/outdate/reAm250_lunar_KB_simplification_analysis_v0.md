# reAM250 Lunar SLM KB Simplification Analysis v0

Status:
- Superseded by the split document set:
  - `00_reAm250_lunar_simplification_overview_v0.md`
  - `01_reAm250_lunar_first_pass_simplification_v0.md`
  - `02_reAm250_lunar_KB_validation_v0.md`
  - `03_reAm250_lunar_second_pass_simplification_v0.md`

This file is retained as the earlier combined analysis draft.

Source:
- `reAm250_BoM_en_v1_1_0.pdf`
- `reAm250_BoM_en_v1_1_0.txt`
- First-pass simplification: `reAm250_lunar_simplified_SLM_BOM_v0.md`

Purpose:
- Execute the KB insertion workflow before writing YAML:
  1. Simplify the reAM250-style BOM under KB rules.
  2. Check whether current KB can provide each subsystem and minimum item.
  3. Re-simplify unavailable parts before proposing new KB entries.

Scope:
- Lunar-manufactured SLM / laser powder-bed printer.
- No Earth/test-only support equipment.
- No full vacuum pump or inert gas circulation system.
- No one-CAD-row-per-item modeling.

Validation note:
- Existing reuse candidates marked `validated` were checked with
  `.venv/bin/python -m src.cli validate --id item:<id>` or
  `.venv/bin/python -m src.cli validate --id recipe:<id>`.
- This document does not create KB YAML yet.

## 1. KB-Rule Simplified Candidate BOM

This table is the first KB-scale BOM candidate after removing lunar-unneeded
functions and collapsing vendor/CAD rows into bounded subsystems. Vague kits are
avoided except where the KB already has bounded standard kits.

| Candidate function | Candidate KB item | Qty | Unit | Source families | First-pass decision |
| --- | --- | ---: | --- | --- | --- |
| Machine datum frame | `structural_steel_frame` or `steel_frame_welded` | 1 | unit | rack chamber, base plates, square hollow sections, Bosch profiles | Reuse/adapt existing frame item; do not create SLM-specific frame unless mass demands it. |
| Dust-tight process enclosure | `enclosure_steel_large` + `transparent_panel_set` + explicit seals | 1 | set | chamber panels, covers, door, viewing windows | Reuse existing enclosure/window/seal parts; avoid pressure/vacuum chamber shell. |
| Robotic service hatch | `enclosure_steel_large` + `fastener_kit_medium` + `sealing_gaskets` | 1 | set | door plate, hinges, toggle clamps, handles | Fold into enclosure assembly; no separate item initially. |
| Fiber laser source | `fiber_laser_source_module_imported_v0` | 1 | unit | `70_dummy_laser_beam_source`, AFX-1000 | Missing; likely import. Keep as explicit critical gap, not hidden in laser control. |
| Laser power/control | `laser_power_control_system_v0` + `power_supply_high_voltage` or `power_supply_dc_controlled` | 1 | set | laser controller, power electronics | Reuse existing items; control exists but source does not. |
| Galvo scanner/F-theta optics | `galvo_scanner_optics_module_imported_v0` | 1 | unit | `51_dummy_scanner`, scanner flange, Raylase module, EOS flange | Missing; likely import or future precision-optics path. |
| Protected process window | `transparent_panel_set` or future `sacrificial_optical_window_v0` | 1 | unit | FLIR/OT/glass windows, schlieren glass | Reuse transparent panel for first pass; refine only if laser-grade optics matter. |
| Optics dust protection | `transparent_panel_set` as sacrificial window/shield | 1 | unit | optical covers, scanner covers, seals | Simplify from purge system to replaceable shield; avoid new purge subsystem. |
| Powder feed hopper/container | `hopper_feed_steel` or `hopper_feed_system` | 1 | unit | 2 L / 10 L powder containers, feed chutes | Reuse existing hopper item. |
| Powder handling and recovery | `ebm_powder_handling_system_v0` or subparts | 1 | set | powder containers, chutes, recovery path | Reuse/adapt EBM powder handling; it already models feed/recovery. |
| Heated build platform | `ebm_build_platform_heated_v0` | 1 | unit | lifting platform, build platform, heating plate | Reuse existing part and recipe. |
| Powder recoater | `powder_recoater_module_v0` | 1 | unit | blade, blade mount, conveyor belt, powder chute, brush seal | Reuse existing recoater module. |
| Z-axis lift | `linear_actuator_precision` or `linear_stage_xyz_precision` | 1 | set | linear rails, glass scale, gearbox, motor, end sensors | Reuse precision motion parts; prefer one-axis actuator over full XYZ stage if writing KB. |
| Recoater linear axis | `linear_guide_rails` + `lead_screw_assembly` + `stepper_motor_precision` | 1 | set | SMC rails, Nema 23 motor, belts, bearings | Compose from existing smallest items. |
| Position/end sensing | `proximity_sensor_inductive` + `encoder_optical_simple_v0` or `measuring_scale_linear` | 1 | set | end switches, inductive sensors, glass scale | Reuse existing sensor/scale items. |
| Thermal path/radiation | `thermal_management_system` or `radiator_panel_set` | 1 | set | heat exchanger, circulation pump, heating plate | Reuse passive/radiative thermal item; do not model gas/liquid circulation. |
| Cable/feedthrough interface | `assembled_cable_harness` + `electrical_feedthrough_vacuum` | 1 | set | cable feed-through, electricity feedthrough | Reuse explicit cable/feedthrough items. |
| Dust/door/window seals | `sealing_gaskets`, `seal_o_ring_rubber`, `gasket_sheet_part_v0` | 1 | set | silicone sealant, O-rings, brush/felt seals | Use explicit seal/gasket items; do not create `dust_seal_kit_slm_v0`. |
| Structural fasteners | `fastener_kit_medium` | 1 | unit/kg | DIN bolts, nuts, washers, retaining rings | Reuse bounded KB fastener kit. |
| Controller | `microcontroller_or_embedded_board` + `power_electronics_module` | 1 | set | motion/laser/sensor controls | Reuse existing controller/electronics items. |
| Calibration/alignment | `optical_metrology_tools` or `laser_alignment_system_imported` | 1 | set | glass scale, optical breadboard, alignment references | Reuse where needed; likely import-heavy. |

Removed from lunar BOM:
- Main vacuum pump and large vacuum plumbing.
- Oxygen monitoring package.
- Purge gas inlet/outlet, gas flow rectifier/diffuser/cyclone/filter loop.
- Human operator laser safety covers beyond fixed beam containment.
- Name tags, manual handles, duplicate lab diagnostic windows.

## 2. KB Availability Check

### Subsystem-Level Check

| Candidate subsystem | Existing KB equivalent | Recipe present | Validation status | Assessment |
| --- | --- | --- | --- | --- |
| Precision frame | `structural_steel_frame`, `steel_frame_welded` | yes | not all revalidated here | Available. Use `structural_steel_frame` for heavy datum frame or `steel_frame_welded` if mass is reduced. |
| Dust-tight enclosure | `enclosure_steel_large`; avoid `chamber_shell_sealed` unless pressure/vacuum sealing is required | yes | `chamber_shell_sealed` validated; `enclosure_steel_large` exists | Available with adaptation. Use large steel enclosure plus explicit seals/windows. |
| Laser source | none found | no | missing | Not available. Existing `laser_power_control_system_v0` is control/power, not the beam source. |
| Galvo scanner/F-theta optics | none found | no | missing | Not available. Existing optical metrology/alignment items are not a print scanner. |
| Laser control/power | `laser_power_control_system_v0`, `power_supply_high_voltage`, `power_supply_dc_controlled` | yes | `laser_power_control_system_v0` validated | Available as imported/control equipment, not local laser source manufacturing. |
| Protected window | `transparent_panel_set`; materials `aluminosilicate_glass`, `sapphire_crystal` | yes for panel/materials | `transparent_panel_set` validated | Available at coarse level. Laser-grade sacrificial window may need future refinement. |
| Powder handling/recovery | `ebm_powder_handling_system_v0`, `hopper_feed_system`, `hopper_feed_steel`, `sealed_bin_carousel_v0` | yes | `ebm_powder_handling_system_v0` validated | Available, though EBM-specific notes should be generalized for SLM. |
| Heated build platform | `ebm_build_platform_heated_v0` | yes | item and recipe validated | Available. Reuse as metal powder-bed heated platform. |
| Recoater | `powder_recoater_module_v0` | yes | item and recipe validated | Available. Reuse directly. |
| Z-axis precision lift | `linear_actuator_precision`, `linear_stage_xyz_precision`, `linear_guide_rails` | yes | `linear_stage_xyz_precision` validated | Available with adaptation. Prefer one-axis composition to avoid over-spec full XYZ stage. |
| Recoater axis | `linear_guide_rails`, `lead_screw_assembly`, `stepper_motor_precision`, `bearing_set` | yes | key items validated | Available. Compose in BOM instead of new axis module if needed. |
| Sensors | `proximity_sensor_inductive`, `encoder_optical_simple_v0`, `measuring_scale_linear`, `sensor_suite_general` | yes | key items validated except `sensor_suite_general` is import | Available. Avoid broad imported `sensor_suite_general` when minimal items suffice. |
| Thermal management | `thermal_management_system`, `radiator_panel_set`, `heat_rejection_system` | yes | `thermal_management_system`, `radiator_panel_set`, `heat_rejection_system` validated | Available. Prefer passive/radiator item, not fluid circulation. |
| Cable/feedthrough | `assembled_cable_harness`, `electrical_feedthrough_vacuum` | yes | both validated | Available. |
| Seals/gaskets | `sealing_gaskets`, `seal_o_ring_rubber`, `gasket_sheet_part_v0`, `seal_set_high_temp` | yes | key items validated | Available. Use explicit seal items rather than a vague dust seal kit. |
| Fasteners | `fastener_kit_medium`, `fastener_kit_small`, `fastener_kit_large` | yes | small/medium validated | Available as bounded kits. |
| Controller/electronics | `microcontroller_or_embedded_board`, `power_electronics_module`, `temperature_controller_basic` | yes | microcontroller/electronics checked by file presence; some recipes validated earlier | Available but electronics-heavy; may be import or partial local manufacture depending phase. |
| Alignment/metrology | `optical_metrology_tools`, `laser_alignment_system_imported`, `optical_square_set`, `measuring_scale_linear` | yes | some import-heavy | Available but often import-heavy. Keep only if needed for build/maintenance closure. |

### Minimum Item-Level Check

Use these existing minimum items before creating new SLM-specific parts:

| Function | Existing minimum item(s) | Status |
| --- | --- | --- |
| Frame stock / structure | `structural_steel_frame`, `steel_frame_welded`, `steel_frame_heavy_duty` | Exists; choose by mass range. |
| Sheet enclosure | `enclosure_steel_large`, `chamber_shell_sealed` | Exists; prefer `enclosure_steel_large` for non-pressure dust enclosure. |
| Window/panel | `transparent_panel_set`, `aluminosilicate_glass`, `sapphire_crystal` | Exists; use `transparent_panel_set` unless optical-quality window becomes a bottleneck. |
| Linear rails | `linear_guide_rails` | Exists and validated. |
| Lead screw | `lead_screw_assembly` | Exists and validated. |
| Precision actuator | `linear_actuator_precision` | Exists. |
| Multi-axis stage | `linear_stage_xyz_precision` | Exists and validated, but over-broad for one Z axis. |
| Motor | `stepper_motor_precision`, `drive_motor_medium` | Exists; use `stepper_motor_precision` for axes, not heavy drive motor. |
| Gear reducer | `gearbox_reducer_medium`, `gearbox_reducer_small` | Exists; use only if needed. |
| Bearings | `bearing_set`, `bearing_set_heavy`, `bearing_set_sealed` | Exists; choose by load and environment. |
| Encoder/scale | `encoder_optical_simple_v0`, `measuring_scale_linear`, `encoder_magnetic_v0` | Exists. |
| Endstop/proximity | `proximity_sensor_inductive` | Exists and validated. |
| Powder feed | `hopper_feed_steel`, `hopper_feed_system` | Exists. |
| Powder recoater | `powder_recoater_module_v0` | Exists and validated. |
| Heated build platform | `ebm_build_platform_heated_v0` | Exists and validated. |
| Powder recovery | `ebm_powder_handling_system_v0`, `sealed_bin_carousel_v0` | Exists; may need note adaptation from EBM to SLM. |
| O-rings | `seal_o_ring_rubber` | Exists and validated. |
| Gaskets | `sealing_gaskets`, `gasket_sheet_part_v0` | Exists and validated. |
| High-temp seal | `seal_set_high_temp` | Exists. |
| Cable harness | `assembled_cable_harness`, `wiring_harness` | Exists; `assembled_cable_harness` validated. |
| Electrical feedthrough | `electrical_feedthrough_vacuum` | Exists and validated. |
| Thermal/radiator | `thermal_management_system`, `radiator_panel_set` | Exists and validated. |
| Controller | `microcontroller_or_embedded_board` | Exists. |
| Power electronics | `power_electronics_module`, `power_supply_dc_controlled`, `power_supply_high_voltage` | Exists; validation checked for DC/HV supplies. |
| Laser control | `laser_power_control_system_v0` | Exists and validated. |
| Laser source | none found | Missing. |
| Galvo scanner/F-theta optics | none found | Missing. |

## 3. Second-Round Simplification for Unavailable Parts

### Laser Source

Finding:
- KB has `laser_power_control_system_v0`, but no actual fiber laser source module.

Second-round decision:
- Keep an explicit missing/import item: `fiber_laser_source_module_imported_v0`.
- Do not hide it inside `laser_power_control_system_v0`.
- Do not attempt local manufacture in this BOM pass; laser source closure is a
  separate high-complexity technology path.

Rationale:
- The laser is core to SLM. Removing it changes the machine class.
- Importing one explicit source module is more honest than pretending existing
  power electronics can provide the laser.

### Galvo Scanner and F-theta Optics

Finding:
- KB has alignment/metrology optics but no galvo scanner/F-theta print optics.

Second-round decision:
- Keep an explicit missing/import item: `galvo_scanner_optics_module_imported_v0`.
- Do not create separate mirror, lens, bearing, motor, and control items yet.

Rationale:
- This is a precision optical/electromechanical module. Splitting it prematurely
  would create many new precision gaps.
- Current KB can support optical alignment tools, not the scanner itself.

### Optics Purge / Dust Protection

Finding:
- Original reAM250 includes optical covers/windows and a terrestrial enclosed
  process environment. Lunar gas purge is undesirable.

Second-round decision:
- Remove purge subsystem.
- Use `transparent_panel_set` as a replaceable protected/sacrificial process
  window at first-pass fidelity.
- If optical contamination becomes a bottleneck later, create a specific
  `sacrificial_optical_window_v0`, not a broad `optics_purge_system`.

Rationale:
- A purge system would reintroduce gas handling and seals we intentionally
  removed for lunar vacuum operation.

### Dust Seals

Finding:
- A vague `dust_seal_kit_slm_v0` would hide dependencies.
- KB already has explicit bounded seal/gasket items.

Second-round decision:
- Do not create `dust_seal_kit_slm_v0`.
- Use explicit existing items:
  - `sealing_gaskets`
  - `seal_o_ring_rubber`
  - `gasket_sheet_part_v0`
  - `electrical_feedthrough_vacuum` where wires pass through the enclosure

Rationale:
- This respects the user's concern that vague kits should not enter KB.

### Z Axis / Recoater Axis

Finding:
- KB can provide linear motion primitives and larger precision stages.

Second-round decision:
- Do not create `precision_z_axis_module_v0` initially.
- Compose the Z lift from:
  - `linear_actuator_precision` or `linear_guide_rails`
  - `lead_screw_assembly`
  - `stepper_motor_precision`
  - `encoder_optical_simple_v0` or `measuring_scale_linear`
  - `proximity_sensor_inductive`

Rationale:
- Existing minimum items are sufficient. A new module only makes sense if this
  assembly repeats across many machines.

### Powder Handling

Finding:
- KB has `ebm_powder_handling_system_v0`, `powder_recoater_module_v0`,
  `ebm_build_platform_heated_v0`, and hopper/feed items.

Second-round decision:
- Reuse these items but update notes later if they are placed in SLM BOM:
  the function is metal powder-bed handling, not necessarily EBM-specific.
- Do not create `slm_powder_feed_and_recovery_module_v0` unless the existing
  EBM item is too semantically narrow.

Rationale:
- The current items are functionally close enough for first KB integration.

### Thermal Management

Finding:
- KB has radiator and thermal management items, some of which include pumps or
  fluid loops in notes.

Second-round decision:
- Prefer `thermal_management_system` or `radiator_panel_set` with BOM notes
  stating this application uses conductive/radiative heat rejection.
- Avoid `heat_rejection_system` if its pump/coolant-loop semantics are too broad
  for the lunar simplified machine.

Rationale:
- No gas/liquid circulation loop should be added merely because the terrestrial
  BOM had heat exchanger/circulation components.

## 4. Recommended KB Insertion Shape

Candidate machine:
- `metal_powder_bed_fusion_printer_lunar_v0`

Candidate BOM should primarily reuse existing items:

| BOM item | Qty | Why |
| --- | ---: | --- |
| `structural_steel_frame` | 1 | Precision datum/support structure; existing heavy frame. |
| `enclosure_steel_large` | 1 | Dust-tight process enclosure; no vacuum chamber. |
| `transparent_panel_set` | 1 | Process viewing/protected optics window. |
| `fiber_laser_source_module_imported_v0` | 1 | New/import; actual laser source missing. |
| `laser_power_control_system_v0` | 1 | Existing laser control/power subsystem. |
| `galvo_scanner_optics_module_imported_v0` | 1 | New/import; print scanner optics missing. |
| `ebm_build_platform_heated_v0` | 1 | Existing heated metal powder-bed platform. |
| `powder_recoater_module_v0` | 1 | Existing recoater. |
| `hopper_feed_steel` | 1 | Existing powder feed container/hopper. |
| `sealed_bin_carousel_v0` | 1 | Existing sealed recovery/collection bin; use if recovery is modeled. |
| `linear_actuator_precision` | 1 | Z-axis lift. |
| `linear_guide_rails` | 1 | Recoater axis guide. |
| `lead_screw_assembly` | 1 | Recoater or Z motion drive. |
| `stepper_motor_precision` | 2 | Z/recoater motion. |
| `encoder_optical_simple_v0` | 1 | Position feedback. |
| `proximity_sensor_inductive` | 2 | Home/endstop sensing. |
| `assembled_cable_harness` | 1 | Power/signal wiring. |
| `electrical_feedthrough_vacuum` | 1 | Dust/vacuum-compatible cable interface. |
| `thermal_management_system` | 1 | Conductive/radiative thermal path; note no pump loop. |
| `sealing_gaskets` | 1 | Door/window/enclosure gaskets. |
| `seal_o_ring_rubber` | 4 | Specific O-ring seals where needed. |
| `gasket_sheet_part_v0` | 1 | Cut flat gasket stock. |
| `fastener_kit_medium` | 1 | Bounded standard hardware kit. |
| `microcontroller_or_embedded_board` | 1 | Motion/process controller. |
| `power_electronics_module` | 1 | Motor/sensor/control power electronics. |
| `power_supply_high_voltage` | 1 | Candidate laser/HV supply if within capability; otherwise replace with import. |

Items to avoid in the first KB BOM:
- `dust_seal_kit_slm_v0`: too vague; use explicit seal items.
- `precision_z_axis_module_v0`: compose from existing primitives first.
- `slm_powder_feed_and_recovery_module_v0`: reuse/adapt EBM/hopper/recoater items first.
- `vacuum_service_port_kit_v0`: service-vacuum concept removed from lunar BOM.
- `sensor_suite_general`: too broad/imported for minimal sensors; use explicit
  endstop/encoder/temperature items where possible.

New/import items that remain after simplification:
- `fiber_laser_source_module_imported_v0`
- `galvo_scanner_optics_module_imported_v0`

Open decision:
- Whether `power_supply_high_voltage` is close enough for the SLM laser source.
  It exists and validates, but its notes describe testing/specialized equipment,
  not necessarily a laser-grade high-current/controlled optical power supply. If
  fidelity matters, create `laser_power_supply_module_imported_v0` as part of
  the laser source module rather than overloading `power_supply_high_voltage`.
