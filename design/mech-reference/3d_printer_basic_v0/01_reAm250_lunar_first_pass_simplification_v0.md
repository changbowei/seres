# reAM250 Lunar SLM First-Pass Simplification v0

Purpose:
- Remove lunar-unneeded functions from the original reAM250 BOM.
- Collapse vendor/CAD rows into KB-scale candidate functions.
- Produce the first candidate BOM before checking the KB.

Source:
- `reAm250_BoM_en_v1_1_0.txt`

Input scale:
- Parsed original BOM line items: `401`
- Parsed total original item quantity: `1097`

Output scale:
- First-pass item rows: `29`
- Removed trace-label rows: `3`
- Major removed function families: `6`

## CSV Data

The tabular data for this pass is stored in one CSV file so row counts,
quantities, trace labels, and candidate mappings can be filtered and audited
without duplicating tables in Markdown.

- `01_reAm250_lunar_first_pass_summary_v0.csv`: item-first table with one row
  per first-pass candidate item. Removed trace-label families remain as rows
  with `Item name = none`. Columns include item name, record type, trace label,
  function role, item quantity, trace accounting counts, decision, alternate
  item, item status, and reason note.
- `04_reAm250_original_BOM_trace_labels_v0.csv`: original BOM row-level
  back-marking; use this for detailed source-row traceability.

Row grain:
- `01_reAm250_lunar_first_pass_summary_v0.csv` has one row per first-pass
  candidate item.
- Deleted source families remain as one row per removed `Trace label` with
  `Item name = none` and `Item qty = 0`.
- `Record type = first_pass_added_dependency` rows are KB dependencies added by
  modeling rather than parsed from the source BOM.

Column notes:
- `Item name`: first-pass candidate item name. This is the primary reading key
  for the CSV. Use `none` only for removed source families.
- `Record type`: distinguishes source trace-label rows from modeling-added
  dependency rows.
- `Trace label`: source function family or modeling bucket used for
  traceability.
- `Function role`: human-readable role the item serves inside the candidate
  machine. This is not a source trace bucket.
- `Item qty`: first-pass item quantity. This is additive for item rows.
- `Trace input row count` / `Trace input qty`: parsed source BOM row and
  quantity counts for the trace label. These values repeat across split item
  rows and are only additive where `Trace accounting row = yes`.
- `Trace output item rows`: number of first-pass item rows produced by that
  trace label. It is only additive where `Trace accounting row = yes`.
- `Trace accounting row`: marks the single row per trace label that carries the
  count contribution for source-row accounting.
- `Decision`: first-pass action taken for that item/function.
- `Alternate item`: acceptable alternate if the primary item fit is too narrow
  or too broad.
- `Item status`: candidate, adapted candidate, import gap, removed, folded
  candidate, bounded kit, or added dependency status.
- `Reason note`: short reason for the decision.

## Count Method

- Original rows were counted from parsed BOM lines in
  `reAm250_BoM_en_v1_1_0.txt`.
- `Original qty` is the sum of the source `NUMBER OF ITEMS` field inside each
  traceability bucket.
- Each parsed source row is assigned to one bucket only. This prevents double
  counting and makes leftover/miscellaneous rows visible.
- `control_electrical_dependencies_added` has original row/quantity count `0`
  because it is not a parsed source BOM trace label.
- The first-pass summary CSV totals must match:
  - Trace accounting input row count total: `401`
  - Trace accounting input qty total: `1097`
  - Trace accounting output item rows total: `29`
  - Item qty total: `29`
  - CSV row total: `32`

## Reason Notes

Each note below corresponds to one `Trace label` in
`01_reAm250_lunar_first_pass_summary_v0.csv`. Labels that produce several
items appear as several CSV rows.

`vacuum_pump_plumbing_removed`:
- Decision: Delete from lunar candidate BOM.
- Reason: Lunar ambient vacuum replaces the pump and large KF/DN pipe network.

`purge_gas_oxygen_removed`:
- Decision: Delete from lunar candidate BOM.
- Reason: Lunar vacuum has negligible oxygen; purge/gas loop is not part of the lunar machine.

`vacuum_gas_associated_support_removed`:
- Decision: Delete with removed terrestrial vacuum/gas interface.
- Reason: Support, mount, seal, and adjacent transfer-block rows disappear with the terrestrial vacuum/gas interface.

`structure_enclosure_access`:
- Decision: Map structural/enclosure/access rows to frame and enclosure candidates.
- Reason: Preserve frame/enclosure functions without preserving every CAD plate/profile/access row.
- Function roles: Machine datum frame; Dust-tight process enclosure; Robotic service hatch.
- First-pass item names: `structural_steel_frame`; `enclosure_steel_large`; `robotic_service_hatch_candidate`.

`powder_handling_build_platform`:
- Decision: Map powder-bed rows to powder/feed/build/recoater candidates.
- Reason: Use existing powder-bed adjacent items before creating SLM-specific modules.
- Function roles: Powder feed hopper/container; Powder handling and recovery; Heated build platform; Powder recoater.
- First-pass item names: `hopper_feed_steel`; `ebm_powder_handling_system_v0`; `ebm_build_platform_heated_v0`; `powder_recoater_module_v0`.

`motion_axes`:
- Decision: Map motion CAD rows to axis and sensing candidates.
- Reason: Use existing motion primitives rather than creating a broad axis module.
- Function roles: Z-axis lift; Recoater linear axis; Position/end sensing.
- First-pass item names: `linear_actuator_precision`; `linear_guide_rails`; `lead_screw_assembly`; `stepper_motor_precision`; `proximity_sensor_inductive`; `encoder_optical_simple_v0`.

`diagnostic_windows_cameras`:
- Decision: Map diagnostic and window rows to protected window candidates.
- Reason: Keep one protected process/window path; remove duplicate lab diagnostic access.
- Function roles: Protected process window; Optics dust protection.
- First-pass item names: `transparent_panel_set`.

`laser_scanner`:
- Decision: Map laser/scanner rows to explicit critical candidates.
- Reason: Core SLM laser/scanner functions stay visible as first-pass gaps.
- Function roles: Fiber laser source; Galvo scanner/F-theta optics.
- First-pass item names: `fiber_laser_source_module_imported_v0`; `galvo_scanner_optics_module_imported_v0`.

`fasteners`:
- Decision: Collapse vendor-specific fasteners.
- Reason: KB should use a bounded fastener kit instead of vendor bolt/nut/washer rows.
- Function roles: Structural fasteners.
- First-pass item names: `fastener_kit_medium`.

`seals_gaskets`:
- Decision: Map explicit seal/gasket source rows to seal candidate.
- Reason: Keep seal requirements explicit; avoid a vague seal kit.
- Function roles: Dust/door/window seals.
- First-pass item names: `sealing_gaskets`; `seal_o_ring_rubber`; `gasket_sheet_part_v0`.

`misc_folded_to_nearest_subsystem`:
- Decision: Map miscellaneous remnants only where they carry a retained function.
- Reason: Most miscellaneous rows are covered by nearby subsystems; only thermal path remains explicit here.
- Function roles: Thermal path/radiation.
- First-pass item names: `thermal_management_system`.

`cable_feedthrough_mapped_to_feedthrough_item`:
- Decision: Map source rows to explicit interface candidate.
- Reason: Feedthrough remains useful in lunar vacuum/dust environment.
- Function roles: Cable/feedthrough interface.
- First-pass item names: `assembled_cable_harness`; `electrical_feedthrough_vacuum`.

`control_electrical_dependencies_added`:
- Decision: Add explicit KB dependencies for simulation clarity.
- Reason: These are modeling dependencies, not parsed source BOM trace rows.
- Function roles: Laser power/control; Controller; Calibration/alignment.
- First-pass item names: `laser_power_control_system_v0`; `power_supply_high_voltage`; `microcontroller_or_embedded_board`; `power_electronics_module`; `optical_metrology_tools`.

## First-Pass Decisions

Removed from the candidate lunar BOM:
- Main vacuum pump and most vacuum pipe network.
- Oxygen monitoring package.
- Purge gas inlet/outlet.
- Gas flow rectifier/diffuser/cyclone/filter loop.
- Human operator laser safety covers beyond fixed beam containment.
- Name tags, manual handles, duplicate lab diagnostic windows.

Mapped into KB-scale candidate functions:
- Structural frame, enclosure panels, base plates, profiles, and access
  hardware.
- Powder feed, powder bed, recoater, chutes, containers, belts, and powder
  recovery rows.
- Motion axes, guide rails, shafts, motors, couplings, sensors, pulleys, and
  bearings.
- Diagnostic windows, camera mounts, optical windows, and lab viewing hardware.
- Vendor-specific fasteners and explicit seal/gasket rows.

Kept as explicit first-pass gaps:
- `fiber_laser_source_module_imported_v0`
- `galvo_scanner_optics_module_imported_v0`

## Caveats

- This pass still uses candidate names. The second pass decides whether to
  create them, reuse existing items, or remove them.
- Row-level deletion review should use
  `04_reAm250_original_BOM_trace_labels_v0.csv`, not a duplicated subset table
  in this file.
