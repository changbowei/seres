# reAM250 Lunar SLM KB Validation v0

Purpose:
- Check whether the first-pass candidate BOM can be provided by existing KB
  items and recipes.
- Check both subsystem-level and minimum item-level availability.

Validation command pattern:

```bash
.venv/bin/python -m src.cli validate --id item:<id>
.venv/bin/python -m src.cli validate --id recipe:<id>
```

## CSV Data

The validation data is stored in one CSV file so subsystem checks, minimum-item
checks, and representative command checks stay in one auditable table.

- `02_reAm250_lunar_KB_validation_summary_v0.csv`: one row per validation
  record. `Check level` distinguishes `subsystem`, `minimum_item`, and
  `command` rows.

Row grain:
- One row per validation record.
- `Check level = subsystem` rows answer whether a first-pass functional
  subsystem has an equivalent or adaptable KB representation.
- `Check level = minimum_item` rows answer whether the smaller item-level
  building blocks already exist in the KB.
- `Check level = command` rows record representative validation commands that
  passed.

Column notes:
- `Record type`: `availability_check`, `validation_command`, or
  `validation_gap`.
- `Check level`: `subsystem`, `minimum_item`, or `command`.
- `Target`: subsystem/function/id being checked.
- `Existing KB reference`: matching or adaptable KB item(s), if any.
- `Recipe present`: whether an existing recipe was found or inferred from
  validation/search.
- `Validation status`: available, adaptable, missing, or passed.
- `Assessment`: short interpretation of the check result.
- `Validated id` / `Validated id type`: command-level validation target and
  whether it was an item or recipe.

## Validation Summary

CSV records:
- Total rows: `78`
- Subsystem check rows: `18`
- Minimum-item check rows: `28`
- Representative command rows: `32`
- Validation gap rows: `1`

Subsystem availability:
- Subsystem functions checked: `18`
- Available or adaptable from KB: `16`
- Missing: `2`
- Availability rate: `88.9%`

Minimum item availability:
- Minimum item functions checked for retained candidate functions: `27`
- Available from KB: `25`
- Missing: `2`
- Availability rate: `92.6%`
- Additional not-found candidate excluded before second-pass BOM: `1`

Validation command results:
- Representative validation command rows passed: `32`
- Candidate not found and excluded from recommended BOM: `1`
- Missing function classes after search: `2`

Known not-found candidate:
- `position_sensor_set`: not used in the second-pass recommended BOM; replaced by
  explicit `proximity_sensor_inductive`, `encoder_optical_simple_v0`, or
  `measuring_scale_linear`. This is recorded as `Record type = validation_gap`
  and `Validation status = not_found_excluded` in the CSV.

Missing function classes:
- Laser source.
- Galvo scanner / F-theta print optics.

## Validation Conclusions

- KB can provide most mechanical, powder, motion, seal, thermal, cable, and
  control primitives.
- KB cannot currently provide the actual SLM laser source or galvo/F-theta print
  optics.
- Existing `laser_power_control_system_v0` should not be treated as the laser
  source.
- Existing optical metrology and laser alignment tools should not be treated as
  the print scanner.
