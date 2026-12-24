# Reviewed conflicts between principles (44)

Pairs were chosen by reading the records, not mined automatically. Notes are analyst judgement.

| A | B | Variable in tension | Why |
|---|---|---|---|
| TL-018 Width-normalised trace spacing for crosstalk | TL-021 Coupled length minimisation | trace_spacing | Wider spacing costs routing area and can force detours that lengthen parallel runs |
| TL-018 Width-normalised trace spacing for crosstalk | ECSS-041 Shorten high-speed and noise-sensitive routes | trace_length | Spacing for crosstalk versus shortest path |
| TL-024 Five-width spacing between differential pairs | MIX-002 Orientation-aware smooth half-perimeter wirelength | trace_spacing | Pair spacing versus wirelength and density |
| TL-019 Spacing of at least three dielectric heights | MIX-005 Bin-based component density equalisation | trace_spacing | Spacing demand versus density equalisation |
| TL-018 Width-normalised trace spacing for crosstalk | TL-019 Spacing of at least three dielectric heights | trace_spacing | Width-based and height-based spacing rules disagree unless w is about 1 to 1.5 h |
| TL-062 Outer-layer routing for high-speed pairs | AMD-042 Outermost stripline layers for high-speed signals | layer_choice | Outer-layer routing (no vias, no stub) versus outermost stripline (shielded, longer via) |
| TL-039 Ground stitching vias at signal layer changes | TL-045 Via count limits per interface | via_count | Stitching vias shorten return paths; via budgets and routability push the other way |
| TL-039 Ground stitching vias at signal layer changes | TL-044 Avoid slots from merged via clearances | via_count | More return vias versus antipad slots in the plane |
| AMD-017 Side vias and doubled vias on capacitor lands | TL-044 Avoid slots from merged via clearances | via_count | More capacitor vias versus plane perforation |
| TL-043 Large via antipad | TL-044 Avoid slots from merged via clearances | antipad_size | Large antipads cut via capacitance but merge into plane slots |
| TL-043 Large via antipad | TH-061 Large ground via with tight plane clearance for ESD | antipad_size | Large antipad for signal vias versus tight clearance for ESD ground vias (different nets) |
| TH-023 Limit thermal via drill to avoid solder wicking | TH-004 Thermal resistance of a plated through via | via_diameter | Small drill limits solder wicking; large barrel lowers thermal resistance |
| TH-023 Limit thermal via drill to avoid solder wicking | TH-061 Large ground via with tight plane clearance for ESD | via_diameter | Small thermal drill versus large ESD ground drill |
| TH-023 Limit thermal via drill to avoid solder wicking | ECSS-009 Via aspect ratio limit | via_diameter | Small drill raises aspect ratio |
| AMD-024 Capacitor board side follows plane depth | ECSS-009 Via aspect ratio limit | via_length | Via length and drill limits interact |
| EMC-029 Minimise switch-node copper area | TH-007 Copper weight versus dissipated power | copper_area | Small switch node for EMI versus copper for heat |
| EMC-029 Minimise switch-node copper area | TH-051 Short, wide switch-node copper between FETs | copper_area | Minimum switch-node area versus wide switch-node copper |
| TH-003 Minimum board area from target theta_JA and package theta_JC | TL-060 Minimum return loop area | board_area | Copper area for cooling versus compact loops |
| TH-012 Superpose temperature rise from multiple heat sources | EMC-011 Cluster power entry, regulator and microcontroller | component_distance | Spreading heat sources versus clustering power parts |
| TH-012 Superpose temperature rise from multiple heat sources | MIX-002 Orientation-aware smooth half-perimeter wirelength | component_distance | Spreading heat sources versus short wirelength |
| EMC-041 Inductor type and distance to sensitive circuitry | EMC-028 Input capacitor first and closest to VIN and PGND | component_distance | Keep inductors away from sensitive parts versus tight converter loops |
| EMC-035 Quiet and power grounds joined once at the thermal pad | EMC-005 Ground grid on two-layer boards with no dead-end copper | plane_continuity | Single-point join of split grounds versus continuous or gridded ground |
| EMC-007 Keep digital signals entirely over the digital ground region | TL-035 No routing across plane splits or voids | plane_continuity | Region partitioning creates boundaries that routes must not cross |
| ECSS-016 Gridded copper planes and their resistance penalty | TL-035 No routing across plane splits or voids | plane_continuity | Gridded planes for bonding versus solid reference planes |
| ECSS-050 Thermal relief between component holes and planes | TH-025 Solid plane connection for thermal vias | plane_continuity | Thermal relief for solderability versus solid heat path |
| MIX-054 Thermal relief spokes for solderability | TH-025 Solid plane connection for thermal vias | plane_continuity | Relief spokes versus solid thermal connection |
| TH-026 Scale center-pad stencil opening with stencil thickness | TH-035 Segmented center-pad paste coverage | solder_volume | 1:1 center-pad aperture versus 50 to 70% coverage |
| ECSS-008 Retain non-functional pads with limited removal | TL-043 Large via antipad | pad_size | Keep non-functional pads for reliability versus remove them for impedance |
| ECSS-005 Internal annular ring and internal pad size | TL-028 Lane-to-lane skew limits for PCIe | pad_size | Large pads for drill yield versus routing room |
| ECSS-005 Internal annular ring and internal pad size | MIX-028 Tracks that fit between BGA pads | pad_size | Annular ring versus tracks between BGA pads |
| AMD-037 Widest practical trace for resistive loss | MIX-028 Tracks that fit between BGA pads | trace_width | Wide traces for loss versus escape density |
| EMC-038 Power trace width of at least 15 mil per ampere | MIX-005 Bin-based component density equalisation | trace_width | Ampacity width versus density |
| TL-020 Low height above the reference plane | AMD-037 Widest practical trace for resistive loss | dielectric_height | Thin dielectric cuts crosstalk but forces narrow, lossier 50 ohm traces |
| TL-061 Closely spaced power and ground plane pair | ECSS-020 Interlayer insulation versus voltage | dielectric_height | Thin plane spacing versus insulation thickness |
| AMD-020 Plane pair spreading inductance | ECSS-013 Two-ply dielectric and thin-core restrictions between layers | dielectric_height | 50 to 75 um plane pairs versus two-ply minimum dielectric |
| AMD-008 Paralleling capacitors to divide inductance | MIX-012 Fewest decoupling capacitors that meet target impedance | decap_count | Parallel capacitors cut inductance; each adds cost and area |
| AMD-010 Anti-resonance peak avoidance between PDN stages | AMD-009 Mounted capacitor resonant frequency | decap_values | Mixed values widen coverage but create anti-resonance |
| AMD-014 Component keep-out around a BGA for rework | AMD-019 Decoupling loop area minimisation | component_distance | Rework keep-out versus minimum decoupling loop |
| EMC-059 High-frequency bypass capacitor distance and layer | MIX-055 Courtyard clearance between footprints | component_distance | Capacitor proximity versus courtyard clearance |
| TL-050 Bend segment length and jog leg spacing | TL-018 Width-normalised trace spacing for crosstalk | trace_length | Serpentine tuning adds length and self-coupling |
| TL-027 Intra-pair length mismatch limit | TL-033 Pair symmetry and short uncoupled breakout | trace_length | Length matching adds uncoupled sections |
| EMC-022 Bandwidth from edge rise time and edge slowing | TL-056 Metal delay and parasitic budget for a 96 MHz memory bus | rise_time | Slower edges cut emission but consume timing margin |
| EMC-027 Rounded trace corners have low EMI priority | TL-049 Obtuse bends instead of right angles | bend_angle | Source measurements give rounded corners low EMI priority; other notes require obtuse bends |
| MIX-012 Fewest decoupling capacitors that meet target impedance | AMD-018 No via sharing between capacitors | decap_count | Fewer capacitors versus unshared vias per capacitor |
