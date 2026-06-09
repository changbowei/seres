# reAM250 Original BOM Trace Labels v0

Purpose:
- Back-mark simplification labels onto the parsed original reAM250 BOM.
- Preserve row-level traceability before converting source rows into KB-scale
  candidate items.
- Keep the complete 401-row trace table in CSV only.

Source:
- `reAm250_BoM_en_v1_1_0.txt`

Parse result:
- Parsed original BOM rows: `401`
- Parsed original total quantity: `1097`

## CSV Data

- `04_reAm250_original_BOM_trace_labels_v0.csv`: complete original BOM trace
  table, one row per parsed source BOM row.
- `04_reAm250_original_BOM_trace_label_summary_v0.csv`: row and quantity totals
  by trace label. This is a derived summary of
  `04_reAm250_original_BOM_trace_labels_v0.csv`, not an independent source of
  truth.

## Column Notes

`04_reAm250_original_BOM_trace_labels_v0.csv` columns:
- `Row`: sequential parsed BOM row number.
- `Source line`: line number in `reAm250_BoM_en_v1_1_0.txt`.
- `Number`: source BOM number.
- `Qty`: source `NUMBER OF ITEMS` value.
- `Trace label`: function family assigned to the original source row.
- `Simplification layer`: exact first-pass outcome for that source row.
- `Candidate replacement`: KB-scale item or module representing the source row
  after simplification. This is `none` when the source row is fully deleted.
- `Classification basis`: short reason for the label assignment.
- `Original extracted text`: source text parsed from the PDF-derived TXT file.

Row grain:
- `04_reAm250_original_BOM_trace_labels_v0.csv` has one row per parsed source
  BOM row from `reAm250_BoM_en_v1_1_0.txt`.
- `04_reAm250_original_BOM_trace_label_summary_v0.csv` has one row per
  `Trace label` and is derived from the primary row-level trace file.

## Trace Label Notes

These notes use the exact `Trace label` values from
`04_reAm250_original_BOM_trace_label_summary_v0.csv`.

- `cable_feedthrough_mapped_to_feedthrough_item`: source rows for electrical
  feedthrough/interface parts retained as explicit feedthrough items.
- `diagnostic_windows_cameras`: source rows for viewing windows, diagnostic
  access, or camera-related components mapped into protected window/diagnostic
  rows in later BOM passes.
- `fasteners`: source rows for screws, washers, nuts, and similar vendor
  fasteners collapsed into bounded fastener rows.
- `laser_scanner`: source rows for laser, scanner, and print-optics functions
  retained as explicit KB gaps or imported precision modules.
- `misc_folded_to_nearest_subsystem`: source rows without a stronger label
  folded into the nearest retained subsystem when needed.
- `motion_axes`: source rows for linear motion, axis actuation, position
  feedback, and related mechanical guides.
- `powder_handling_build_platform`: source rows for powder feed, recoating,
  recovery, build platform, and powder containers.
- `purge_gas_oxygen_removed`: source rows for oxygen monitoring, purge gas, gas
  injection, and gas safety functions removed in the lunar first pass.
- `seals_gaskets`: source rows for explicit seals, O-rings, and gasket parts
  mapped to existing seal/gasket KB items.
- `structure_enclosure_access`: source rows for frame, panels, enclosure,
  access doors, mounts, and non-pressure structural interfaces.
- `vacuum_gas_associated_support_removed`: support rows counted with the removed
  terrestrial vacuum/gas interface family.
- `vacuum_pump_plumbing_removed`: source rows for vacuum pumps, KF/DN pipework,
  valves, hoses, fittings, and large chamber evacuation plumbing removed in the
  lunar first pass.

Important parsing note:
- The PDF-to-text extraction wraps some long CAD file names onto the line before
  the BOM row. Use `Source line` and `Original extracted text` to inspect
  questionable labels against the original TXT/PDF.
- Rows marked `vacuum_gas_associated_support_removed` are the least certain
  members of the first-pass deletion family. They were counted with the removed
  terrestrial vacuum/gas subsystem because they sit in the same gas/vacuum
  interface blocks, but they should be reviewed first if the deletion boundary
  is tightened.
