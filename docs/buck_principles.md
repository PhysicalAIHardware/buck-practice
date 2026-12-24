# Where each design principle is used in the buck converter score

All 304 principles, sorted by use. I assigned these by hand from each principle's text; no engineer has reviewed them. One check often covers many principles, because simulating the board captures their effect directly.

| Use | Count |
|---|---|
| Always enforced | 19 |
| Pass/fail check | 39 |
| Efficiency score | 8 |
| Starting hint | 12 |
| Applies, NOT covered | 37 |
| Does not apply | 189 |

## Always enforced (19)

| ID | Principle | How or why |
|---|---|---|
| TL-020 | Low height above the reference plane | bottom layer is ground copper beneath the parts |
| TL-049 | Obtuse bends instead of right angles | router bends at 45 degrees |
| EMC-023 | Image plane reduces effective loop area | bottom layer is ground copper beneath the parts |
| EMC-042 | Ground plane between power and signal layers | bottom layer is ground copper beneath the parts |
| EMC-052 | Rail-to-rail capacitor and midpoint ground for differential drivers | input capacitors are part of the circuit; bulk capacitor gets two ground vias |
| TH-005 | Fill the exposed pad with a parallel thermal via array | six vias under the chip into a solid ground layer |
| TH-021 | Solderable thermal land under an exposed-pad package | six vias under the chip into a solid ground layer |
| TH-022 | Adequate thermal via count with diminishing returns | six vias under the chip into a solid ground layer |
| TH-025 | Solid plane connection for thermal vias | six vias under the chip into a solid ground layer |
| TH-047 | Bulk capacitor at the power entry with multiple vias | input capacitors are part of the circuit; bulk capacitor gets two ground vias |
| ECSS-001 | Minimum track width and spacing versus copper thickness | router keeps 0.2 mm clearance and 0.3 mm minimum width; KiCad rechecks |
| ECSS-021 | Conductor clearance to hole wall and board edge | copper keeps 0.5 mm from the board edge |
| ECSS-044 | Surface copper clearance to edges, holes and hardware | copper keeps 0.5 mm from the board edge |
| ECSS-045 | Component spacing and lead clearance | illegal positions are blocked before the policy chooses |
| ECSS-046 | Component-free strip along board edges | illegal positions are blocked before the policy chooses |
| ECSS-047 | Pad-to-pad and body-to-pad spacing | router keeps 0.2 mm clearance and 0.3 mm minimum width; KiCad rechecks |
| MIX-008 | Disjunctive non-overlap of rotatable rectangles | illegal positions are blocked before the policy chooses |
| MIX-051 | Copper and component clearance to the board edge | copper keeps 0.5 mm from the board edge |
| MIX-055 | Courtyard clearance between footprints | illegal positions are blocked before the policy chooses |

## Pass/fail check (39)

| ID | Principle | How or why |
|---|---|---|
| TL-018 | Width-normalised trace spacing for crosstalk | estimated noise on the voltage-sensing line |
| TL-019 | Spacing of at least three dielectric heights | estimated noise on the voltage-sensing line |
| TL-021 | Coupled length minimisation | estimated noise on the voltage-sensing line |
| TL-022 | Combined spacing and coupled-length crosstalk score | estimated noise on the voltage-sensing line |
| TL-035 | No routing across plane splits or voids | ground layer with its cuts is modelled; bad return paths raise wobble |
| TL-036 | Clearance from plane voids | ground layer with its cuts is modelled; bad return paths raise wobble |
| TL-037 | Clearance from the reference plane edge | ground layer with its cuts is modelled; bad return paths raise wobble |
| TL-059 | Ground bounce from shared return inductance | ground layer with its cuts is modelled; bad return paths raise wobble |
| TL-060 | Minimum return loop area | ground layer with its cuts is modelled; bad return paths raise wobble |
| EMC-016 | Crosstalk scaling with parallel run and spacing | estimated noise on the voltage-sensing line |
| EMC-024 | No plane cut beneath the high-current switching path | ground layer with its cuts is modelled; bad return paths raise wobble |
| EMC-025 | Input-capacitor loop area versus switch spike and emission | loop inductance from the copper drives the voltage-spike check |
| EMC-031 | Output capacitor closes the inductor-to-PGND loop | output capacitor connections drive the wobble check |
| EMC-033 | Feedback trace separation from inductor and noisy copper | estimated noise on the voltage-sensing line |
| EMC-038 | Power trace width of at least 15 mil per ampere | current in every power track, from the simulation |
| EMC-044 | Commutation-loop inductance limits turn-off overshoot | loop inductance from the copper drives the voltage-spike check |
| EMC-045 | Microstrip trace inductance | loop inductance from the copper drives the voltage-spike check |
| EMC-048 | Via inductance | loop inductance from the copper drives the voltage-spike check |
| EMC-050 | Return current distribution beneath a trace | ground layer with its cuts is modelled; bad return paths raise wobble |
| AMD-008 | Paralleling capacitors to divide inductance | output capacitor connections drive the wobble check |
| AMD-019 | Decoupling loop area minimisation | loop inductance from the copper drives the voltage-spike check |
| TH-001 | Junction-to-ambient thermal budget | heat model, hottest part at most 125 C |
| TH-006 | Lateral thermal resistance of a copper plane | heat model, hottest part at most 125 C |
| TH-008 | Keep heat-spreading copper unbroken across the heat flow | heat model, hottest part at most 125 C |
| TH-009 | Vertical thermal resistance between copper layers through FR-4 | heat model, hottest part at most 125 C |
| TH-010 | Board surface to air thermal resistance | heat model, hottest part at most 125 C |
| TH-012 | Superpose temperature rise from multiple heat sources | heat model, hottest part at most 125 C |
| TH-013 | Board thermal resistance lattice | heat model, hottest part at most 125 C |
| TH-015 | Natural-convection velocity over a warm board | heat model, hottest part at most 125 C |
| TH-043 | Minimise high-current loop area and path length | loop inductance from the copper drives the voltage-spike check |
| TH-044 | Via current capacity | current in every via, from the simulation |
| ECSS-026 | Track temperature and temperature-rise limits | current in every power track, from the simulation |
| ECSS-027 | Track ampacity in vacuum: closed-form fit | current in every power track, from the simulation |
| ECSS-028 | Ampacity corrections for outer layers and thin boards | current in every power track, from the simulation |
| ECSS-030 | Via current capacity by equivalent copper section | current in every via, from the simulation |
| ECSS-031 | Ampacity allowance for copper-anchored short necks | current in every power track, from the simulation |
| ECSS-032 | Minimum copper weight for power distribution | current in every power track, from the simulation |
| ECSS-042 | Isolate highly sensitive signals by spacing or shielding | estimated noise on the voltage-sensing line |
| MIX-004 | Routed pin-pair fraction as routability criterion | every connection must be made |

## Efficiency score (8)

| ID | Principle | How or why |
|---|---|---|
| EMC-003 | Supply and RF trace length-to-width ratio of at most 3:1 | copper loss |
| EMC-032 | Route the converter power stage without vias | number of vias (conflicts with current capacity, which wins) |
| AMD-037 | Widest practical trace for resistive loss | copper loss |
| TH-002 | Minimum board area per watt under natural convection | temperature margin against area used |
| TH-003 | Minimum board area from target theta_JA and package theta_JC | temperature margin against area used |
| ECSS-033 | Redundant vias and minimal layer changes on critical nets | number of vias (conflicts with current capacity, which wins) |
| MIX-009 | Total half-perimeter wirelength plus net-length spread | total track length |
| MIX-011 | Passive-to-nearest-pin total wirelength | total track length |

## Starting hint (12)

| ID | Principle | How or why |
|---|---|---|
| EMC-011 | Cluster power entry, regulator and microcontroller | pull weights of the rule-based designer the policy first copies |
| EMC-012 | Functional zoning ordered by circuit speed | pull weights of the rule-based designer the policy first copies |
| EMC-028 | Input capacitor first and closest to VIN and PGND | pull weights of the rule-based designer the policy first copies |
| EMC-029 | Minimise switch-node copper area | pull weights of the rule-based designer the policy first copies |
| EMC-034 | Feedback divider and small-signal parts at the IC pins | pull weights of the rule-based designer the policy first copies |
| EMC-037 | Placement order for a buck converter | order in which parts are placed |
| EMC-059 | High-frequency bypass capacitor distance and layer | pull weights of the rule-based designer the policy first copies |
| AMD-013 | Concentric placement priority around the device | pull weights of the rule-based designer the policy first copies |
| TH-051 | Short, wide switch-node copper between FETs | pull weights of the rule-based designer the policy first copies |
| MIX-002 | Orientation-aware smooth half-perimeter wirelength | pull distance used by that designer |
| MIX-007 | Spectral seed placement from the netlist graph | order in which parts are placed |
| MIX-010 | Component-centric reward: passives near their supply pin without overlap | pull weights of the rule-based designer the policy first copies |

## Applies, NOT covered (37)

| ID | Principle | How or why |
|---|---|---|
| EMC-001 | Trace length limit as a fraction of wavelength | radio interference is not simulated |
| EMC-002 | EMI net triage by switching rate | radio interference is not simulated |
| EMC-009 | Ferrite bead and capacitor PI filter ordering at the IC supply | no input filter in this circuit |
| EMC-014 | Minimise oscillator and program-control input loops | magnetic field of the coil on the sensing line is not modelled |
| EMC-021 | Differential-mode radiated field of a small current loop | radio interference is not simulated |
| EMC-022 | Bandwidth from edge rise time and edge slowing | radio interference is not simulated |
| EMC-026 | Input LC filter between converter and long leads | no input filter in this circuit |
| EMC-030 | RC snubber placed directly across SW and PGND | no snubber in this circuit |
| EMC-035 | Quiet and power grounds joined once at the thermal pad | single quiet/power ground joining point is not modelled |
| EMC-040 | Switching loops circulate in the same direction | loop direction is not scored |
| EMC-041 | Inductor type and distance to sensitive circuitry | magnetic field of the coil on the sensing line is not modelled |
| TH-004 | Thermal resistance of a plated through via | soldering and factory detail; a manufacturer should review it |
| TH-007 | Copper weight versus dissipated power | fixed by the board recipe, assumed typical |
| TH-023 | Limit thermal via drill to avoid solder wicking | soldering and factory detail; a manufacturer should review it |
| TH-024 | Component-side solder mask cap as an option for open thermal vias | soldering and factory detail; a manufacturer should review it |
| TH-026 | Scale center-pad stencil opening with stencil thickness | soldering and factory detail; a manufacturer should review it |
| TH-027 | Minimum soldered fraction of the exposed pad | soldering and factory detail; a manufacturer should review it |
| TH-032 | Match board thermal pad to package exposed pad | soldering and factory detail; a manufacturer should review it |
| TH-033 | Stencil aperture area ratio | soldering and factory detail; a manufacturer should review it |
| TH-034 | Stencil aperture aspect ratio | soldering and factory detail; a manufacturer should review it |
| TH-035 | Segmented center-pad paste coverage | soldering and factory detail; a manufacturer should review it |
| TH-052 | Kelvin and differential routing of sense signals | sensing line is not forced to start at the output capacitor |
| ECSS-002 | Etch-tolerance compensation of drawn width and spacing | soldering and factory detail; a manufacturer should review it |
| ECSS-009 | Via aspect ratio limit | fixed by the board recipe, assumed typical |
| ECSS-011 | Symmetric stackup about the mid-plane | fixed by the board recipe, assumed typical |
| ECSS-012 | Homogeneous copper distribution and dummy fill | soldering and factory detail; a manufacturer should review it |
| ECSS-014 | Worst-case dielectric thickness from tolerance and copper roughness | fixed by the board recipe, assumed typical |
| ECSS-015 | Finished copper thickness for design calculations | fixed by the board recipe, assumed typical |
| ECSS-017 | Minimum copper and dielectric feature size against slivers | soldering and factory detail; a manufacturer should review it |
| ECSS-020 | Interlayer insulation versus voltage | fixed by the board recipe, assumed typical |
| ECSS-048 | Minimum pad-to-via track length for SMT fan-out | soldering and factory detail; a manufacturer should review it |
| ECSS-050 | Thermal relief between component holes and planes | soldering and factory detail; a manufacturer should review it |
| ECSS-051 | Land pattern dimensions from component tolerances | soldering and factory detail; a manufacturer should review it |
| MIX-049 | Minimum annular ring on pads and vias | fixed by the board recipe, assumed typical |
| MIX-050 | Solder mask web and mask-to-copper clearance | soldering and factory detail; a manufacturer should review it |
| MIX-052 | Minimum web between drilled holes | fixed by the board recipe, assumed typical |
| MIX-054 | Thermal relief spokes for solderability | soldering and factory detail; a manufacturer should review it |

## Does not apply (189)

| ID | Principle | How or why |
|---|---|---|
| TL-001 | Surface microstrip characteristic impedance | no impedance-controlled lines |
| TL-002 | Symmetric stripline characteristic impedance | no impedance-controlled lines |
| TL-003 | Trace width synthesis for a target impedance | no impedance-controlled lines |
| TL-004 | Edge-coupled microstrip differential impedance | no paired signals |
| TL-005 | Edge-coupled stripline differential impedance | no paired signals |
| TL-006 | Microstrip propagation delay per length | no high-speed data lines |
| TL-007 | Stripline propagation delay per length | no high-speed data lines |
| TL-008 | Guided wavelength and electrical length | tracks are short for these signals |
| TL-009 | Intrinsic capacitance and inductance per length | concerns a part or situation this board does not have |
| TL-010 | Impedance sensitivity from the LC line model | no impedance-controlled lines |
| TL-011 | Propagation delay of a capacitively loaded line | no high-speed data lines |
| TL-012 | Apparent impedance of a loaded line | no impedance-controlled lines |
| TL-013 | Maximum unterminated stub length | tracks are short for these signals |
| TL-014 | Reflection coefficient at source and load | no high-speed data lines |
| TL-015 | Parallel termination at the load | no high-speed data lines |
| TL-016 | Series RC termination capacitor floor | no high-speed data lines |
| TL-017 | Series source termination | no high-speed data lines |
| TL-023 | Orthogonal routing on adjacent signal layers | no digital buses |
| TL-024 | Five-width spacing between differential pairs | no paired signals |
| TL-025 | Keep-out from other and periodic signals | no digital buses |
| TL-026 | Pair separation larger than twice the pair gap | no paired signals |
| TL-027 | Intra-pair length mismatch limit | no paired signals |
| TL-028 | Lane-to-lane skew limits for PCIe | no high-speed data lines |
| TL-029 | CSI D-PHY skew as a fraction of unit interval | no high-speed data lines |
| TL-030 | Interface impedance windows | no impedance-controlled lines |
| TL-031 | Maximum total trace length per serial interface | concerns a part or situation this board does not have |
| TL-032 | Length compensation at the mismatched end | no paired signals |
| TL-033 | Pair symmetry and short uncoupled breakout | no paired signals |
| TL-034 | Routing angle relative to the glass weave | no paired signals |
| TL-038 | Stitching capacitors at unavoidable split crossings | concerns a part or situation this board does not have |
| TL-039 | Ground stitching vias at signal layer changes | concerns a part or situation this board does not have |
| TL-040 | No overlap of unrelated planes | concerns a part or situation this board does not have |
| TL-041 | Via stub length limit | concerns a part or situation this board does not have |
| TL-042 | Quarter-wave resonance of via stubs | concerns a part or situation this board does not have |
| TL-043 | Large via antipad | concerns a part or situation this board does not have |
| TL-044 | Avoid slots from merged via clearances | concerns a part or situation this board does not have |
| TL-045 | Via count limits per interface | concerns a part or situation this board does not have |
| TL-046 | Equal via count within a pair | no paired signals |
| TL-047 | Small in-line parts with voided reference below | no high-speed data lines |
| TL-048 | Partial void under ESD and EMI parts | concerns a part or situation this board does not have |
| TL-050 | Bend segment length and jog leg spacing | concerns a part or situation this board does not have |
| TL-051 | No stubs or test points on serial links | no high-speed data lines |
| TL-052 | Connector entry layer that avoids pin stubs | concerns a part or situation this board does not have |
| TL-053 | Match delay rather than length across layer types | no high-speed data lines |
| TL-054 | Same-layer routing of a signal group | no high-speed data lines |
| TL-055 | Matched clock fan-out from a driver | no high-speed data lines |
| TL-056 | Metal delay and parasitic budget for a 96 MHz memory bus | no high-speed data lines |
| TL-057 | Total capacitive load budget | no high-speed data lines |
| TL-058 | Place timing-critical memories nearest the controller | concerns a part or situation this board does not have |
| TL-061 | Closely spaced power and ground plane pair | needs more layers or parts this board lacks |
| TL-062 | Outer-layer routing for high-speed pairs | needs more layers or parts this board lacks |
| TL-063 | Keep-out around clock sources and noisy parts | concerns a part or situation this board does not have |
| TL-064 | Constant trace width along the line | no impedance-controlled lines |
| EMC-005 | Ground grid on two-layer boards with no dead-end copper | concerns a part or situation this board does not have |
| EMC-007 | Keep digital signals entirely over the digital ground region | concerns a part or situation this board does not have |
| EMC-008 | Single-point supply distribution to avoid shared impedance | concerns a part or situation this board does not have |
| EMC-010 | I/O pin noise filter: series resistor at the pin and capacitor side selection | concerns a part or situation this board does not have |
| EMC-013 | Crystal keepout of 1 inch | concerns a part or situation this board does not have |
| EMC-015 | Local ground island beneath the microcontroller | concerns a part or situation this board does not have |
| EMC-017 | Conditions that trigger termination | tracks are short for these signals |
| EMC-018 | Ground return count in connectors and cables | concerns a part or situation this board does not have |
| EMC-019 | Connector I/O capacitors to a wide chassis-bonded ground | concerns a part or situation this board does not have |
| EMC-020 | Enclosure slot length limit of 4 inches | no flexible board or enclosure |
| EMC-027 | Rounded trace corners have low EMI priority | concerns a part or situation this board does not have |
| EMC-043 | External Miller clamp FET placed at the power transistor gate | concerns a part or situation this board does not have |
| EMC-046 | Microstrip trace capacitance, impedance and delay from L and C | no impedance-controlled lines |
| EMC-047 | Plane-pair capacitance | concerns a part or situation this board does not have |
| EMC-049 | Via capacitance to a plane | concerns a part or situation this board does not have |
| EMC-051 | Place driver, connector and source resistor together | concerns a part or situation this board does not have |
| EMC-056 | Coplanar ground clearance and stitching pitch along traces | no paired signals |
| EMC-060 | Supply vias enter the capacitor before the IC pin | written for large digital chips |
| EMC-061 | Stray capacitance at the inverting input | concerns a part or situation this board does not have |
| EMC-062 | Clear all planes under sensitive amplifier nodes | needs more layers or parts this board lacks |
| EMC-063 | Capacitive load pole at amplifier output | concerns a part or situation this board does not have |
| AMD-001 | PDN target impedance from ripple budget | concerns a part or situation this board does not have |
| AMD-002 | Frequency-resolved transient current extraction | concerns a part or situation this board does not have |
| AMD-003 | Substitute decoupling network impedance mask | written for large digital chips |
| AMD-004 | Bulk capacitor sharing across I/O banks | written for large digital chips |
| AMD-005 | Bulk capacitor consolidation by equal ESR and ESL | written for large digital chips |
| AMD-006 | Decoupling capacitor ESR window | written for large digital chips |
| AMD-007 | Smallest package or largest value capacitor selection | written for large digital chips |
| AMD-009 | Mounted capacitor resonant frequency | concerns a part or situation this board does not have |
| AMD-010 | Anti-resonance peak avoidance between PDN stages | concerns a part or situation this board does not have |
| AMD-011 | Capacitor placement within one fortieth of a wavelength | written for large digital chips |
| AMD-012 | Mid-frequency ceramics within two electrical inches | concerns a part or situation this board does not have |
| AMD-014 | Component keep-out around a BGA for rework | package or process not on this board |
| AMD-015 | VREF capacitor per pin | written for large digital chips |
| AMD-016 | Capacitor vias abutting lands | written for large digital chips |
| AMD-017 | Side vias and doubled vias on capacitor lands | concerns a part or situation this board does not have |
| AMD-018 | No via sharing between capacitors | written for large digital chips |
| AMD-020 | Plane pair spreading inductance | needs more layers or parts this board lacks |
| AMD-021 | Interplane capacitance estimate | concerns a part or situation this board does not have |
| AMD-023 | High transient supplies near the device surface | needs more layers or parts this board lacks |
| AMD-024 | Capacitor board side follows plane depth | written for large digital chips |
| AMD-025 | VCC and GND via proximity | concerns a part or situation this board does not have |
| AMD-029 | Ground rather than power as signal reference | concerns a part or situation this board does not have |
| AMD-031 | Fly-by multi-drop topology with far-end termination | no high-speed data lines |
| AMD-032 | Receiver stub length limit | no high-speed data lines |
| AMD-036 | Low-loss laminate by length and data rate | tracks are short for these signals |
| AMD-038 | Impedance tolerance improves with trace width | no impedance-controlled lines |
| AMD-039 | Differential impedance and width to spacing limit | no paired signals |
| AMD-040 | Avoid broadside-coupled pairs at 10 Gb/s | no paired signals |
| AMD-041 | Route critical serial pairs first, straight and short | concerns a part or situation this board does not have |
| AMD-042 | Outermost stripline layers for high-speed signals | needs more layers or parts this board lacks |
| AMD-044 | Pair length matching at bends and transitions | no paired signals |
| AMD-045 | Plane cutouts at differential bends | no impedance-controlled lines |
| AMD-046 | Reference plane clearing under SMT pads | no impedance-controlled lines |
| AMD-047 | GSSG differential via geometry with proportional scaling | concerns a part or situation this board does not have |
| AMD-050 | Excess capacitance and inductance from TDR | tracks are short for these signals |
| AMD-051 | Return loss to excess capacitance conversion | no high-speed data lines |
| AMD-052 | No P/N crossover vias | no paired signals |
| TH-011 | Attach the heat sink on the lowest-resistance side of the junction | concerns a part or situation this board does not have |
| TH-014 | Forced-convection heat transfer coefficient for a board | concerns a part or situation this board does not have |
| TH-016 | Effect of buried planes on junction-to-ambient resistance | needs more layers or parts this board lacks |
| TH-017 | Altitude derating of thermal resistance | concerns a part or situation this board does not have |
| TH-018 | Junction temperature with a top heat sink in parallel with the board path | concerns a part or situation this board does not have |
| TH-019 | Thermal interface resistance | concerns a part or situation this board does not have |
| TH-020 | Verify junction temperature with psi metrics, not theta_JC | concerns a part or situation this board does not have |
| TH-028 | Non-solder-mask-defined perimeter lands | package or process not on this board |
| TH-029 | QFN land toe and heel extension | package or process not on this board |
| TH-030 | Fine-pitch QFN pad width window | package or process not on this board |
| TH-031 | Clearance between center pad and lead lands | package or process not on this board |
| TH-036 | Lead aperture reduction at fine pitch | package or process not on this board |
| TH-037 | Routing and via keep-out at QFN pin 1 | package or process not on this board |
| TH-045 | Gate-drive trace width and length | concerns a part or situation this board does not have |
| TH-046 | Pair high-side gate and switch-node traces | concerns a part or situation this board does not have |
| TH-053 | Shunt resistor position in the power path | concerns a part or situation this board does not have |
| TH-054 | ESD clamp voltage with parasitic inductance | low voltage, not space hardware |
| TH-055 | TVS close to the connector and protected IC far away | concerns a part or situation this board does not have |
| TH-056 | No stub between protected line and TVS | concerns a part or situation this board does not have |
| TH-057 | Keep unprotected traces out of the connector-to-TVS zone | concerns a part or situation this board does not have |
| TH-058 | Limit corner sharpness on ESD and switching traces | concerns a part or situation this board does not have |
| TH-059 | Reach the TVS pin before any via to the protected IC | concerns a part or situation this board does not have |
| TH-060 | Low-inductance TVS ground connection | concerns a part or situation this board does not have |
| TH-061 | Large ground via with tight plane clearance for ESD | concerns a part or situation this board does not have |
| TH-062 | Chassis ground point next to TVS and connector | concerns a part or situation this board does not have |
| ECSS-003 | Confine fine-pitch tracks to short low-voltage escapes | concerns a part or situation this board does not have |
| ECSS-004 | Centre tracks between array pads and exit before turning | concerns a part or situation this board does not have |
| ECSS-005 | Internal annular ring and internal pad size | concerns a part or situation this board does not have |
| ECSS-006 | External annular ring and external pad size | concerns a part or situation this board does not have |
| ECSS-007 | Pad diameter from annular ring, drill and finished hole | concerns a part or situation this board does not have |
| ECSS-008 | Retain non-functional pads with limited removal | concerns a part or situation this board does not have |
| ECSS-010 | Board thickness and layer count ceilings by resin system | needs more layers or parts this board lacks |
| ECSS-013 | Two-ply dielectric and thin-core restrictions between layers | needs more layers or parts this board lacks |
| ECSS-016 | Gridded copper planes and their resistance penalty | needs more layers or parts this board lacks |
| ECSS-018 | Voltage-dependent spacing between internal conductors | low voltage, not space hardware |
| ECSS-019 | External spacing with and without conformal coating | low voltage, not space hardware |
| ECSS-022 | Hole-wall to hole-wall spacing and registration allowance | concerns a part or situation this board does not have |
| ECSS-023 | Double-insulation spacing for critical nets | low voltage, not space hardware |
| ECSS-024 | Interlayer double insulation by three methods | low voltage, not space hardware |
| ECSS-025 | No large floating metal | concerns a part or situation this board does not have |
| ECSS-029 | Parallel tracks closer than 25 mm share heating | concerns a part or situation this board does not have |
| ECSS-034 | Route controlled-impedance tracks on one layer without vias | no impedance-controlled lines |
| ECSS-036 | Constant spacing in differential pairs | no paired signals |
| ECSS-037 | Differential pair escape in 1 mm pitch arrays | no paired signals |
| ECSS-041 | Shorten high-speed and noise-sensitive routes | no high-speed data lines |
| ECSS-049 | Track neck-down and length at soldered pads | concerns a part or situation this board does not have |
| ECSS-052 | Area-array pad diameter by pitch | package or process not on this board |
| ECSS-053 | Flex bend radius relative to thickness | no flexible board or enclosure |
| ECSS-054 | Keep bends free of vias, corners and terminations | no flexible board or enclosure |
| ECSS-055 | Flex edge clearance and reinforcement strip | no flexible board or enclosure |
| ECSS-056 | Flex conductor insulation versus voltage | low voltage, not space hardware |
| ECSS-057 | Annular ring and pad size on flex layers | concerns a part or situation this board does not have |
| ECSS-058 | Heat sink edge margins, webs and thickness | concerns a part or situation this board does not have |
| ECSS-059 | Microvia aspect ratio, diameter, span and pad size | concerns a part or situation this board does not have |
| ECSS-060 | Microvia-layer dielectric window | needs more layers or parts this board lacks |
| MIX-001 | Smooth same-layer net-crossing penalty | concerns a part or situation this board does not have |
| MIX-003 | Scheduled multi-objective placement cost | concerns a part or situation this board does not have |
| MIX-005 | Bin-based component density equalisation | concerns a part or situation this board does not have |
| MIX-006 | Max-margin separation of net convex hulls | concerns a part or situation this board does not have |
| MIX-012 | Fewest decoupling capacitors that meet target impedance | written for large digital chips |
| MIX-013 | Step reward from frequency points brought under target impedance | written for large digital chips |
| MIX-014 | Pick capacitor whose resonance matches the worst impedance peak | written for large digital chips |
| MIX-015 | Crystal load capacitance including board stray | concerns a part or situation this board does not have |
| MIX-016 | Oscillator gain margin of at least five | concerns a part or situation this board does not have |
| MIX-017 | Frequency error from stray-capacitance variation | concerns a part or situation this board does not have |
| MIX-018 | Crystal and load capacitors close to the oscillator pins, symmetric | concerns a part or situation this board does not have |
| MIX-019 | Grounded guard ring around the crystal circuit | concerns a part or situation this board does not have |
| MIX-020 | Dedicated local ground area under the oscillator | concerns a part or situation this board does not have |
| MIX-021 | One 100 nF capacitor per VDD pin plus one bulk capacitor | written for large digital chips |
| MIX-022 | Core regulator output capacitors with bounded ESR | concerns a part or situation this board does not have |
| MIX-023 | Memory bus trace length limit before termination | concerns a part or situation this board does not have |
| MIX-024 | Memory bus length matching to the clock | no high-speed data lines |
| MIX-026 | Isolate memory clock and address lanes from data | no digital buses |
| MIX-027 | Ground plane adjacent to power plane and to each high-speed layer | needs more layers or parts this board lacks |
| MIX-028 | Tracks that fit between BGA pads | package or process not on this board |
| MIX-031 | Two-inch boundary between lumped and transmission-line traces | tracks are short for these signals |
| MIX-048 | Path delay as the sum of track, via and die delays | no high-speed data lines |
| MIX-053 | Creepage distance between nets at different potential | low voltage, not space hardware |
