# reAM250 Lunar SLM Second-Pass Simplification v0

Purpose:
- Re-evaluate unavailable or over-broad first-pass BOM items after KB
  validation.
- Avoid creating new items when existing minimum KB items are adequate.
- Produce the second-pass recommended candidate BOM shape before YAML creation.

Input:
- First-pass item rows from `01`: `29`
- First-pass candidate functions represented by those rows: `21`
- Subsystem functions missing after KB check: `2`
- Minimum item functions missing after KB check: `2`

Output:
- Second-pass recommended BOM rows: `26`
- Existing/reuse rows: `24`
- New/import rows: `2`
- Explicit total quantity: `31`

## CSV Data

- `03_reAm250_lunar_second_pass_summary_v0.csv`: one row per second-pass
  output item. Folded or excluded first-pass candidate functions remain as rows
  with `Item name = none`. `Item name` is the first column and primary reading
  key. Columns include item name, record type, trace label, input candidate
  function role, input candidate KB item, input candidate quantity, decision, item
  quantity, item row count, item status, and reason note.

Row grain:
- One row per second-pass output item.
- Folded or excluded first-pass candidate functions remain as rows with
  `Record type = second_pass_no_output` and `Item name = none`.

Column notes:
- `Item name`: second-pass BOM item name. This is the primary reading key for
  the CSV; `none` means no standalone item remains after folding/exclusion.
- `Record type`: `second_pass_output_item` or `second_pass_no_output`.
- `Trace label`: first-pass trace label inherited from `01`.
- `Input function role`: first-pass function role being processed.
- `Input candidate KB item`: first-pass candidate item or item group.
- `Input candidate qty`: first-pass candidate quantity for that function. This
  is descriptive, not additive.
- `Decision`: second-pass action taken.
- `Item qty`: explicit quantity for the item; `0` for folded or
  excluded rows.
- `Item row count`: `1` for a retained output item row, `0` otherwise.
- `Item status`: existing/adapted/new/import/folded/excluded status.
- `Reason note`: short reason for the second-pass decision.

## Count Method

- The input rows are item rows from
  `01_reAm250_lunar_first_pass_summary_v0.csv`, grouped by their candidate
  role during second-pass reasoning.
- `Input candidate qty` is descriptive in this file and should not be summed,
  because a single first-pass candidate can expand into several second-pass
  output rows.
- `Item row count` is `1` for each second-pass BOM item row and `0` for
  folded or excluded rows.
- `Item qty` is the explicit quantity for the second-pass item. It is `0` for
  folded or excluded rows and is not a mass rollup.
- The second-pass summary CSV totals must match:
  - Unique input candidate functions: `21`
  - Item row count total: `26`
  - Item qty total: `31`

## Decision Notes

The CSV is the row-level decision table. For each row, `Decision` records the
second-pass action and `Reason note` records the row-specific reason.

The sections below are grouped explanations for related CSV rows. They are not a
separate one-row-per-item data source. When checking a specific output item,
trace from the CSV row first, then use the matching section below only for the
broader design rationale.

Record type meanings:
- `second_pass_output_item`: retained second-pass BOM output row.
- `second_pass_no_output`: first-pass candidate function folded into another
  output row or excluded from the minimal machine BOM.

## Second-Pass Decisions

### Laser Source

Finding:
- KB has `laser_power_control_system_v0`, but no actual fiber laser source
  module.

Decision:
- Keep an explicit missing/import item: `fiber_laser_source_module_imported_v0`.
- Do not hide it inside `laser_power_control_system_v0`.
- Do not attempt local manufacture in this BOM pass.

Reason:
- The laser is core to SLM. Removing it changes the machine class.
- Importing one explicit source module is more honest than pretending existing
  power electronics can provide the laser.

### Galvo Scanner and F-theta Optics

Finding:
- KB has alignment/metrology optics but no galvo scanner/F-theta print optics.

Decision:
- Keep an explicit missing/import item: `galvo_scanner_optics_module_imported_v0`.
- Do not create separate mirror, lens, bearing, motor, and control items yet.

Reason:
- This is a precision optical/electromechanical module. Splitting it prematurely
  would create many new precision gaps.

### Optics Purge / Dust Protection

Finding:
- The original terrestrial BOM implies protected optics in a sealed process
  environment, but lunar gas purge is undesirable.

Decision:
- Remove purge subsystem.
- Use `transparent_panel_set` as a replaceable protected/sacrificial process
  window at first-pass fidelity.
- If optical contamination becomes a bottleneck later, create
  `sacrificial_optical_window_v0`, not a broad `optics_purge_system`.

Reason:
- A purge system would reintroduce gas handling and seals intentionally removed
  for lunar vacuum operation.

### Dust Seals

Finding:
- A vague `dust_seal_kit_slm_v0` would hide dependencies.
- KB already has explicit bounded seal/gasket/feedthrough items.

Decision:
- Do not create `dust_seal_kit_slm_v0`.
- Use explicit existing items:
  - `sealing_gaskets`
  - `seal_o_ring_rubber`
  - `gasket_sheet_part_v0`
  - `electrical_feedthrough_vacuum`

Reason:
- Seal requirements remain visible without creating a miscellaneous kit.

### Z Axis / Recoater Axis

Finding:
- KB can provide linear motion primitives and larger precision stages.

Decision:
- Do not create `precision_z_axis_module_v0` initially.
- Compose the Z lift and recoater motion from existing rails, lead screws,
  precision motors, encoder/scale feedback, and proximity sensors.

Reason:
- Existing minimum items are sufficient. A new axis module only makes sense if
  this assembly repeats across many machines.

### Powder Handling

Finding:
- KB has `ebm_powder_handling_system_v0`, `powder_recoater_module_v0`,
  `ebm_build_platform_heated_v0`, and hopper/feed items.

Decision:
- Reuse these items.
- Do not create `slm_powder_feed_and_recovery_module_v0` unless the existing
  EBM item proves too semantically narrow during YAML insertion.

Reason:
- The current items are functionally close enough for first KB integration.

### Thermal Management

Finding:
- KB has radiator and thermal management items, but some existing notes mention
  pumps or fluid loops.

Decision:
- Prefer `thermal_management_system` or `radiator_panel_set` with BOM notes
  stating this application uses conductive/radiative heat rejection.
- Avoid `heat_rejection_system` if its pump/coolant-loop semantics are too broad
  for the lunar simplified machine.

Reason:
- No gas/liquid circulation loop should be added merely because the terrestrial
  BOM had heat exchanger/circulation components.

## Items Explicitly Avoided

- `dust_seal_kit_slm_v0`: too vague; use explicit seal items.
- `precision_z_axis_module_v0`: compose from existing primitives first.
- `slm_powder_feed_and_recovery_module_v0`: reuse/adapt EBM/hopper/recoater
  items first.
- `vacuum_service_port_kit_v0`: service-vacuum concept removed from lunar BOM.
- `sensor_suite_general`: too broad/imported for minimal sensors; use explicit
  endstop/encoder/temperature items where possible.

## Remaining New/Import Items

- `fiber_laser_source_module_imported_v0`
- `galvo_scanner_optics_module_imported_v0`

## Open Decision

`power_supply_high_voltage` exists and validates, but its notes describe testing
and specialized equipment, not necessarily a laser-grade high-current controlled
laser supply. If fidelity matters, create `laser_power_supply_module_imported_v0`
as part of the laser source module rather than overloading
`power_supply_high_voltage`.
