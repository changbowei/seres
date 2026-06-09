# Lunar Simplified SLM Printer BOM v0

Status:
- Earlier first-pass design reference.
- Current organized version:
  - `00_reAm250_lunar_simplification_overview_v0.md`
  - `01_reAm250_lunar_first_pass_simplification_v0.md`
  - `02_reAm250_lunar_KB_validation_v0.md`
  - `03_reAm250_lunar_second_pass_simplification_v0.md`

Source:
- `design/mech-reference/3d_printer_basic_v0/reAm250_BoM_en_v1_1_0.pdf`
- Extracted text: `reAm250_BoM_en_v1_1_0.txt`

Purpose:
- Derive a simplified lunar-environment SLM / laser powder-bed printer BOM from
  the reAM250-style high-fidelity BOM.
- This is a design reference, not a KB entity yet.

Assumptions:
- Machine operates in an already-vacuum lunar environment, inside a dust-tight
  process enclosure rather than a full terrestrial vacuum chamber.
- Oxygen removal, purge gas plumbing, and operator safety covers are reduced.
- Powder containment, laser optics cleanliness, thermal control, and precision
  motion are still required.
- The design favors subsystem-level KB modeling over one CAD-row-per-item
  modeling.

## Function Simplification Rationale

| Original function in reAM250 BOM | Lunar simplification | Reason |
| --- | --- | --- |
| Full vacuum chamber with many KF/DN seals, clamps, flanges, valves, and pipe sections | Replace with dust-tight process enclosure plus only necessary cable/powder interfaces | Ambient lunar vacuum removes the need to pump down a large chamber. Sealing is still needed for powder and optics cleanliness, not pressure retention. |
| Vacuum pump and large external vacuum plumbing | Remove completely from the lunar build BOM | Lunar ambient provides vacuum; the lunar-manufactured machine should not carry a pump for this function. |
| Oxygen sensors and purge/flow gas distribution | Remove oxygen monitoring and purge distribution | Lunar vacuum has negligible oxygen. Oxidation risk moves to feedstock handling and leaks, not normal chamber atmosphere. |
| Gas outlet, gas inlet, flow rectifier, diffuser, circulation pump, heat exchanger | Remove active gas circulation loop | No inert-gas recirculation is required if printing in vacuum. Heat rejection must use conduction/radiation instead of convective gas cooling. |
| Human access door seals, handles, multiple optical/schlieren windows, safety covers | Simplify to robotic service hatch and one protected process-view window | Lunar system is assumed remotely operated. Keep only access needed for maintenance and optical monitoring. |
| Extensive laser safety cover set | Reduce to fixed beam enclosure and interlocked maintenance cover | No nearby operator during print; still protect optics and prevent uncontrolled beam paths during servicing. |
| Heavy floor/support frame | Downsize static support, but preserve precision datum frame | Lunar gravity lowers static load, but launch, thermal distortion, and recoater/axis precision still drive stiffness. |
| Full commercial vendor-specific fastener and seal inventory | Aggregate into reusable fastener, seal, and fitting kits | KB should model tractable subsystem dependencies, not vendor-row proliferation. |

## Simplified BOM

| Group | Simplified item | Qty | Unit | Based on source rows / families | Keep / simplify / remove | Notes |
| --- | --- | ---: | --- | --- | --- | --- |
| Structure | Precision datum frame and base | 1 | set | rack chamber, plates, square hollow sections, Bosch profiles, base plates | Simplify | Keep one stiff frame. Reduce nonessential enclosure panels and overbuilt terrestrial support frame. |
| Structure | Dust-tight process enclosure | 1 | set | chamber panels, door plate, seals, covers | Simplify | Replace vacuum-rated pressure chamber with dust-tight powder enclosure. Use fewer seals and service openings. |
| Structure | Robotic service hatch | 1 | unit | seal door, hinges, handles, toggle clamps | Simplify | Manual handles and multiple door fittings can be replaced by one simple hatch/fastener interface. |
| Optics | Fiber laser source module | 1 | unit | `70_dummy_laser_beam_source`, AFX-1000 | Keep | Core SLM capability. Treat as imported or high-complexity module in early KB phases. |
| Optics | Galvo scanner and F-theta optics module | 1 | unit | `51_dummy_scanner`, scanner flange, Raylase module, EOS flange | Keep | Core beam steering subsystem. Keep as one replaceable optical module. |
| Optics | Protected optical window | 1 | unit | FLIR/OT/glass windows, schlieren glass | Simplify | Keep one protected process-view/beam window; remove duplicate terrestrial diagnostic windows. |
| Optics | Optics purge or dust shield micro-system | 1 | set | optical covers, window seals, scanner covers | Simplify | Small local dust protection may be needed even without bulk chamber gas. |
| Powder handling | Powder feed container | 1 | unit | 2 L and 10 L powder containers | Simplify | Use one feed hopper/container instead of multiple vendor containers. |
| Powder handling | Build powder bed and build platform | 1 | set | lifting platform, build platform, heating plate, pressing plate, spring blocks | Keep | Core powder-bed process. Retain heated build plate if thermal stress control is needed. |
| Powder handling | Powder spreading / recoater assembly | 1 | set | blade, blade mount, conveyor belt, powder chute, brush seal | Keep | Core SLM layer deposition. May use simpler blade/roller depending regolith or metal powder behavior. |
| Powder handling | Overflow/recovery bin | 1 | unit | powder chutes, powder container extensions | Simplify | Needed for powder recovery; simplify plumbing and container interfaces. |
| Motion | Z-axis precision lift | 1 | set | linear guide slide/rail, glass scale, gearbox, B&R motor, end sensors | Keep | Critical for layer thickness. Can replace commercial glass scale with lunar-compatible encoder later. |
| Motion | Recoater linear axis | 1 | set | SMC linear guides, Nema 23 motor, belts, pulleys, bearings | Keep | Critical for powder spreading. Aggregate rails, belts, bearings, and motor into one axis set. |
| Motion | Motor and gearbox set | 2 | set | B&R motor/gearbox, Nema 23 motor, couplings | Simplify | Use generic motor/gearbox set for Z and recoater axes. |
| Sensors | Minimal process sensor suite | 1 | set | temperature sensor, inductive sensors | Simplify | Keep temperature and home/endstop sensing. Remove oxygen and pressure instrumentation from the lunar build BOM. |
| Sensors | Oxygen sensor package | 0 | unit | A19N and FCX-TR oxygen sensors | Remove | Not normally needed in ambient lunar vacuum; reconsider only for sealed inert-atmosphere variant. |
| Thermal | Conductive heat path and radiator interface | 1 | set | heat exchanger, circulation pump, heating plate | Simplify | Replace gas/liquid circulation details with conduction straps, radiator plate, and build-plate heater. |
| Vacuum/gas | Main vacuum pump | 0 | unit | Pfeiffer Duo35 pump | Remove | Lunar vacuum replaces roughing pump. Do not include a vacuum pump in the lunar-manufactured machine BOM. |
| Vacuum/gas | KF/DN pipe, valve, flange, and clamp network | 1 | minimal interface kit | ISO-KF/DN16/DN40/DN63/DN100 fittings, many seals and clamps | Strongly simplify | Keep only fittings required for cable/feedstock interfaces. Remove large purge/exhaust/circulation network. |
| Vacuum/gas | Gas inlet/outlet, diffuser, flow rectifier, cyclone/filter loop | 0 | set | gas outlet, gas inlet, diffusor, flow rectifier, cyclone separator, filters | Remove | No bulk process gas loop in the vacuum-printing lunar variant. |
| Electrical | Power electronics and laser power supply | 1 | set | implied laser/motor/control electronics | Keep | Core electrical subsystem. Model as imported initially unless local electronics closure is targeted. |
| Electrical | Feedthrough and cable harness kit | 1 | set | electricity feedthrough, cable feed-through, SKINTOP MULTI-M | Simplify | Keep dust/thermal-compatible cable routing; reduce vacuum-rated feedthrough count. |
| Controls | Motion and process controller | 1 | unit | motors, sensors, scanner, laser controls | Keep | Required for synchronized laser scan, Z lift, recoater, and safety interlocks. |
| Fasteners | Structural fastener kit | 1 | kit | DIN bolts, nuts, clamps, retaining rings | Simplify | Aggregate into reusable kit; do not model each screw size as a separate KB item. |
| Seals | Dust/seal kit | 1 | kit | silicone sealant, O-rings, brush/felt seals | Simplify | Keep for powder containment and optical isolation; reduce vacuum-pressure sealing requirements. |
| Metrology | Calibration artifacts and alignment tools | 1 | set | glass scale, mounts, optical breadboard references | Keep | Needed for scanner alignment, layer-height calibration, and axis verification. |
| Safety | Human laser safety cover set | 0 | set | scanner covers and laser safety panels | Remove | Not part of the autonomous lunar-manufactured machine. Keep only fixed beam containment integrated into the optics module. |

## Removed Components

| Source component family | Treatment | Rationale |
| --- | --- | --- |
| Main vacuum pump and most vacuum pipe network | Remove | Lunar ambient vacuum provides the process environment. |
| Oxygen transmitters and full oxygen monitoring | Remove | Normal lunar operation has no chamber oxygen atmosphere. |
| Gas circulation pump, heat exchanger, diffuser, flow rectifier, cyclone separator, large filter loop | Remove or replace with thermal/radiator interface | No purge-gas circulation loop in simplified vacuum printing. |
| Multiple diagnostic optical windows and camera mounts | Reduce | Keep one protected monitoring path; omit nonessential lab diagnostics. |
| Many vendor-specific KF/DN fittings and seals | Collapse into minimal cable/feedstock interface kit | Preserve dependency structure without vendor-row proliferation. |
| Manual handles, door hardware, name tags, operator covers | Remove or simplify | Robotic/remote operation reduces human-interface hardware. |

## Candidate KB Mapping

This design should map to a new machine rather than replace `3d_printer_basic_v0`.

Candidate machine ID:
- `metal_powder_bed_fusion_printer_lunar_v0`

Candidate subsystem parts:
- `slm_precision_frame_lunar_v0`
- `slm_dust_tight_process_enclosure_v0`
- `laser_scanner_module_imported_v0`
- `slm_powder_feed_and_recovery_module_v0`
- `slm_build_platform_heated_v0`
- `slm_recoater_axis_module_v0`
- `precision_z_axis_module_v0`
- `slm_process_sensor_suite_v0`
- `slm_thermal_radiator_interface_v0`
- `vacuum_service_port_kit_v0`
- `dust_seal_kit_slm_v0`
- `slm_power_and_control_module_v0`

KB modeling note:
- Use existing generic parts where possible under the 5x rule.
- Treat laser/scanner/control electronics as imports unless they are top
  contributors or explicitly targeted for local manufacture.
- Do not convert every original CAD row into a KB item.
