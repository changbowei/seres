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
- First-pass candidate functional rows: `21`
- Major removed function families: `6`

## CSV Data

The tabular data for this pass is stored in one CSV file so row counts,
quantities, trace labels, and candidate mappings can be filtered and audited
without duplicating tables in Markdown.

- `01_reAm250_lunar_first_pass_summary_v0.csv`: one row per first-pass
  trace label, plus one `control_electrical_dependencies_added` row for
  dependencies added by KB modeling rather than parsed from the source BOM.
  Columns include record type, trace label, input row/quantity counts, output
  row/quantity counts, decision, candidate functions, primary candidate KB item,
  alternate candidate KB item, future refinement, and reason note.
- `04_reAm250_original_BOM_trace_labels_v0.csv`: original BOM row-level
  back-marking; use this for detailed source-row traceability.

Row grain:
- `01_reAm250_lunar_first_pass_summary_v0.csv` has one row per first-pass
  `Trace label`.
- It also has one `Record type = first_pass_added_dependency` row for KB
  dependencies added by modeling rather than parsed from the source BOM.

Column notes:
- `Record type`: distinguishes source trace-label rows from modeling-added
  dependency rows.
- `Trace label`: source function family or modeling bucket used for
  traceability.
- `Input row count` / `Input qty`: parsed source BOM row and quantity counts.
  These are additive in this CSV.
- `Output row count` / `Output qty`: first-pass candidate function row and
  quantity counts.
- `Decision`: first-pass action taken for that trace label.
- `Candidate functions`: human-readable first-pass candidate functions created
  from the trace label.
- `Primary candidate KB item`: preferred KB item or item group for the
  candidate function.
- `Alternate candidate KB item`: acceptable alternate if the primary fit is
  too narrow or too broad.
- `Future refinement`: future item name or modeling refinement, not part of the
  current candidate BOM.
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
  - Input row count total: `401`
  - Input qty total: `1097`
  - Output row count total: `21`
  - Output qty total: `21`

## Reason Notes

Each note below corresponds to exactly one row in `01_reAm250_lunar_first_pass_summary_v0.csv`.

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
- First-pass candidate functions: Machine datum frame; Dust-tight process enclosure; Robotic service hatch.

`powder_handling_build_platform`:
- Decision: Map powder-bed rows to powder/feed/build/recoater candidates.
- Reason: Use existing powder-bed adjacent items before creating SLM-specific modules.
- First-pass candidate functions: Powder feed hopper/container; Powder handling and recovery; Heated build platform; Powder recoater.

`motion_axes`:
- Decision: Map motion CAD rows to axis and sensing candidates.
- Reason: Use existing motion primitives rather than creating a broad axis module.
- First-pass candidate functions: Z-axis lift; Recoater linear axis; Position/end sensing.

`diagnostic_windows_cameras`:
- Decision: Map diagnostic and window rows to protected window candidates.
- Reason: Keep one protected process/window path; remove duplicate lab diagnostic access.
- First-pass candidate functions: Protected process window; Optics dust protection.

`laser_scanner`:
- Decision: Map laser/scanner rows to explicit critical candidates.
- Reason: Core SLM laser/scanner functions stay visible as first-pass gaps.
- First-pass candidate functions: Fiber laser source; Galvo scanner/F-theta optics.

`fasteners`:
- Decision: Collapse vendor-specific fasteners.
- Reason: KB should use a bounded fastener kit instead of vendor bolt/nut/washer rows.
- First-pass candidate functions: Structural fasteners.

`seals_gaskets`:
- Decision: Map explicit seal/gasket source rows to seal candidate.
- Reason: Keep seal requirements explicit; avoid a vague seal kit.
- First-pass candidate functions: Dust/door/window seals.

`misc_folded_to_nearest_subsystem`:
- Decision: Map miscellaneous remnants only where they carry a retained function.
- Reason: Most miscellaneous rows are covered by nearby subsystems; only thermal path remains explicit here.
- First-pass candidate functions: Thermal path/radiation.

`cable_feedthrough_mapped_to_feedthrough_item`:
- Decision: Map source rows to explicit interface candidate.
- Reason: Feedthrough remains useful in lunar vacuum/dust environment.
- First-pass candidate functions: Cable/feedthrough interface.

`control_electrical_dependencies_added`:
- Decision: Add explicit KB dependencies for simulation clarity.
- Reason: These are modeling dependencies, not parsed source BOM trace rows.
- First-pass candidate functions: Laser power/control; Controller; Calibration/alignment.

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
