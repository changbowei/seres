# reAM250 Lunar SLM Simplification Overview v0

Audience:
- KB maintainers and data creators deciding whether and how to add the
  reAM250-derived lunar SLM printer to the KB.

Detailed files:
- `01_reAm250_lunar_first_pass_simplification_v0.md`
- `02_reAm250_lunar_KB_validation_v0.md`
- `03_reAm250_lunar_second_pass_simplification_v0.md`
- `04_reAm250_original_BOM_trace_labels_v0.md`

CSV data tables:
- `01_reAm250_lunar_first_pass_summary_v0.csv`
- `02_reAm250_lunar_KB_validation_summary_v0.csv`
- `03_reAm250_lunar_second_pass_summary_v0.csv`
- `04_reAm250_original_BOM_trace_label_summary_v0.csv`
- `04_reAm250_original_BOM_trace_labels_v0.csv`

Source files:
- `reAm250_BoM_en_v1_1_0.pdf`
- `reAm250_BoM_en_v1_1_0.txt`

## Executive Summary

The original reAM250 BOM is a high-fidelity terrestrial SLM / laser powder-bed
machine BOM. It includes many parts that are not useful for a lunar-manufactured
machine: full vacuum pumping hardware, inert-gas/purge plumbing, oxygen
monitoring, human operator covers, duplicate lab diagnostic windows, and
vendor-specific fastener/seal/fitting rows.

After lunar and KB-rule simplification, the candidate KB BOM should not mirror
the original CAD BOM. It should model a lunar metal powder-bed fusion printer at
KB dependency-graph fidelity, mostly reusing existing KB items.

Final recommendation:
- Add a new machine later, not `3d_printer_basic_v0`.
- Candidate machine ID: `metal_powder_bed_fusion_printer_lunar_v0`.
- Candidate BOM item rows after second-round simplification: `26`.
- Existing/reusable KB BOM rows: `24`.
- New/import rows still required: `2`.

The two remaining core gaps are:
- `fiber_laser_source_module_imported_v0`
- `galvo_scanner_optics_module_imported_v0`

These should remain explicit. They are core SLM functions and should not be
hidden inside generic electronics, laser control, or optical metrology items.

## Quantitative Summary

Original extracted reAM250 BOM:
- Parsed line items: `401`
- Parsed total item quantity: `1097`
- Count method: lines matching a BOM row pattern in `reAm250_BoM_en_v1_1_0.txt`.

First-round simplification:
- Candidate item rows: `29`
- Removed trace-label rows: `3`
- Removed major function families: `6`
- Line-item compression to first-pass item rows: `401 -> 29` (`92.8%` fewer rows)

KB validation / availability:
- Subsystem functions checked: `18`
- Subsystems available or adaptable from KB: `16`
- Subsystems missing: `2`
- Subsystem availability: `88.9%`
- Minimum item functions checked for retained candidate functions: `27`
- Minimum item functions available from KB: `25`
- Minimum item functions missing: `2`
- Minimum-item availability: `92.6%`
- Additional not-found candidate excluded before second-pass BOM: `1`
- Representative validation command rows passed: `32`
- Candidate validation not-found and excluded from second-pass BOM: `1`
  (`position_sensor_set`; replaced by explicit sensor items)

Second-round simplification:
- Second-pass recommended BOM rows: `26`
- Second-pass total explicit quantity: `31`
- Second-pass existing/reuse rows: `24`
- Second-pass new/import rows: `2`
- Second-pass BOM row compression: `401 -> 26` (`93.5%` fewer rows)
- Second-pass explicit quantity compression: `1097 -> 31` (`97.2%` fewer counted units)

## Where To Inspect Details

Use the CSV files as the table sources:
- First-pass source reduction and candidate item rows:
  `01_reAm250_lunar_first_pass_summary_v0.csv`
- KB availability checks:
  `02_reAm250_lunar_KB_validation_summary_v0.csv`
- Second-pass output items and folded/excluded rows:
  `03_reAm250_lunar_second_pass_summary_v0.csv`
- Original source row labels:
  `04_reAm250_original_BOM_trace_labels_v0.csv`

The final recommended BOM shape is represented by rows in
`03_reAm250_lunar_second_pass_summary_v0.csv` where
`Record type = second_pass_output_item`. The rows with
`Record type = second_pass_no_output` document first-pass candidates that were
folded or excluded.

## Open Decisions Before YAML

1. Decide whether `power_supply_high_voltage` is acceptable for the laser power
   path, or whether the laser source import should include its own power module.
2. Decide whether `ebm_powder_handling_system_v0` should be reused as-is or
   generalized later to a neutral metal powder-bed handling item.
3. Decide whether `thermal_management_system` notes need a local override to
   state conductive/radiative heat rejection and no pump loop.
4. If writing actual KB YAML, validate every touched item and recipe after edits.
