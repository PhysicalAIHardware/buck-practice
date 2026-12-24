# Principles by evaluation cost, RL role and representation

Cost tiers are assigned from the form of the expression, not benchmarked.

## T0: constant-time closed form per object (130)

| ID | Principle | RL role (primary, secondary) | Representation | Type |
|---|---|---|---|---|
| TL-001 | Surface microstrip characteristic impedance | dense_reward, verification_criterion | continuous_geometry, layered_graph | engineering_approximation |
| TL-002 | Symmetric stripline characteristic impedance | dense_reward, verification_criterion | continuous_geometry, layered_graph | engineering_approximation |
| TL-003 | Trace width synthesis for a target impedance | action_mask, planning_heuristic | layered_graph, continuous_geometry | engineering_approximation |
| TL-004 | Edge-coupled microstrip differential impedance | dense_reward, verification_criterion | continuous_geometry | engineering_approximation |
| TL-005 | Edge-coupled stripline differential impedance | dense_reward, verification_criterion | continuous_geometry | engineering_approximation |
| TL-006 | Microstrip propagation delay per length | observation_feature, verification_criterion | continuous_geometry, layered_graph | engineering_approximation |
| TL-007 | Stripline propagation delay per length | observation_feature, verification_criterion | continuous_geometry, layered_graph | fundamental_physical |
| TL-008 | Guided wavelength and electrical length | observation_feature, planning_heuristic | netlist_graph, continuous_geometry | engineering_approximation |
| TL-009 | Intrinsic capacitance and inductance per length | observation_feature, verification_criterion | circuit_matrix, continuous_geometry | engineering_approximation |
| TL-010 | Impedance sensitivity from the LC line model | planning_heuristic, observation_feature | circuit_matrix, continuous_geometry | fundamental_physical |
| TL-011 | Propagation delay of a capacitively loaded line | dense_reward, verification_criterion | netlist_graph, circuit_matrix | engineering_approximation |
| TL-012 | Apparent impedance of a loaded line | dense_reward, verification_criterion | netlist_graph, circuit_matrix | engineering_approximation |
| TL-013 | Maximum unterminated stub length | feasibility_constraint, dense_reward | netlist_graph, continuous_geometry | engineering_approximation |
| TL-014 | Reflection coefficient at source and load | dense_reward, verification_criterion | circuit_matrix, netlist_graph | fundamental_physical |
| TL-016 | Series RC termination capacitor floor | verification_criterion | circuit_matrix, netlist_graph | empirical_heuristic |
| TL-017 | Series source termination | verification_criterion, dense_reward | circuit_matrix, netlist_graph | engineering_approximation |
| TL-020 | Low height above the reference plane | planning_heuristic, verification_criterion | layered_graph | empirical_heuristic |
| TL-027 | Intra-pair length mismatch limit | feasibility_constraint, dense_reward | netlist_graph, continuous_geometry | device_specific |
| TL-028 | Lane-to-lane skew limits for PCIe | feasibility_constraint, verification_criterion | netlist_graph | device_specific |
| TL-029 | CSI D-PHY skew as a fraction of unit interval | feasibility_constraint, verification_criterion | netlist_graph, continuous_geometry | device_specific |
| TL-030 | Interface impedance windows | feasibility_constraint, verification_criterion | continuous_geometry, netlist_graph | device_specific |
| TL-031 | Maximum total trace length per serial interface | feasibility_constraint, dense_reward | netlist_graph, geometric_graph | device_specific |
| TL-034 | Routing angle relative to the glass weave | dense_reward, planning_heuristic | continuous_geometry | empirical_heuristic |
| TL-041 | Via stub length limit | feasibility_constraint, action_mask | layered_graph | empirical_heuristic |
| TL-042 | Quarter-wave resonance of via stubs | dense_reward, verification_criterion | layered_graph, continuous_geometry | engineering_approximation |
| TL-043 | Large via antipad | dense_reward, verification_criterion | layered_graph | empirical_heuristic |
| TL-045 | Via count limits per interface | action_mask, feasibility_constraint | netlist_graph, layered_graph | device_specific |
| TL-046 | Equal via count within a pair | feasibility_constraint | netlist_graph | empirical_heuristic |
| TL-049 | Obtuse bends instead of right angles | action_mask, feasibility_constraint | continuous_geometry, geometric_graph | empirical_heuristic |
| TL-051 | No stubs or test points on serial links | action_mask, feasibility_constraint | netlist_graph, geometric_graph | device_specific |
| TL-052 | Connector entry layer that avoids pin stubs | action_mask, planning_heuristic | layered_graph, heterogeneous_graph | empirical_heuristic |
| TL-053 | Match delay rather than length across layer types | dense_reward, verification_criterion | layered_graph, netlist_graph | engineering_approximation |
| TL-054 | Same-layer routing of a signal group | planning_heuristic, dense_reward | layered_graph, netlist_graph | empirical_heuristic |
| TL-055 | Matched clock fan-out from a driver | dense_reward, verification_criterion | netlist_graph, geometric_graph | empirical_heuristic |
| TL-056 | Metal delay and parasitic budget for a 96 MHz memory bus | feasibility_constraint, dense_reward | netlist_graph, continuous_geometry | device_specific |
| TL-057 | Total capacitive load budget | feasibility_constraint, dense_reward | netlist_graph, circuit_matrix | device_specific |
| TL-058 | Place timing-critical memories nearest the controller | planning_heuristic, dense_reward | netlist_graph, geometric_graph | device_specific |
| TL-059 | Ground bounce from shared return inductance | dense_reward, observation_feature | circuit_matrix, netlist_graph | fundamental_physical |
| TL-061 | Closely spaced power and ground plane pair | planning_heuristic, verification_criterion | layered_graph | empirical_heuristic |
| TL-062 | Outer-layer routing for high-speed pairs | planning_heuristic, dense_reward | layered_graph | device_specific |
| TL-064 | Constant trace width along the line | action_mask, dense_reward | continuous_geometry, netlist_graph | empirical_heuristic |
| EMC-001 | Trace length limit as a fraction of wavelength | dense_reward, verification_criterion | geometric_graph | empirical_heuristic |
| EMC-002 | EMI net triage by switching rate | observation_feature, planning_heuristic | netlist_graph | empirical_heuristic |
| EMC-003 | Supply and RF trace length-to-width ratio of at most 3:1 | feasibility_constraint, dense_reward | geometric_graph | empirical_heuristic |
| EMC-011 | Cluster power entry, regulator and microcontroller | dense_reward, planning_heuristic | geometric_graph | empirical_heuristic |
| EMC-017 | Conditions that trigger termination | verification_criterion, planning_heuristic | netlist_graph | empirical_heuristic |
| EMC-018 | Ground return count in connectors and cables | feasibility_constraint, verification_criterion | netlist_graph | empirical_heuristic |
| EMC-020 | Enclosure slot length limit of 4 inches | verification_criterion, feasibility_constraint | continuous_geometry | empirical_heuristic |
| EMC-022 | Bandwidth from edge rise time and edge slowing | observation_feature, planning_heuristic | netlist_graph | engineering_approximation |
| EMC-023 | Image plane reduces effective loop area | dense_reward, planning_heuristic | layered_graph | engineering_approximation |
| EMC-027 | Rounded trace corners have low EMI priority | planning_heuristic | continuous_geometry | empirical_heuristic |
| EMC-037 | Placement order for a buck converter | planning_heuristic, supervision_source | heterogeneous_graph | empirical_heuristic |
| EMC-038 | Power trace width of at least 15 mil per ampere | feasibility_constraint, action_mask | geometric_graph | empirical_heuristic |
| EMC-040 | Switching loops circulate in the same direction | dense_reward, verification_criterion | geometric_graph | empirical_heuristic |
| EMC-042 | Ground plane between power and signal layers | planning_heuristic, dense_reward | layered_graph | empirical_heuristic |
| EMC-043 | External Miller clamp FET placed at the power transistor gate | dense_reward, planning_heuristic | geometric_graph | device_specific |
| EMC-045 | Microstrip trace inductance | dense_reward, observation_feature | continuous_geometry | engineering_approximation |
| EMC-046 | Microstrip trace capacitance, impedance and delay from L and C | dense_reward, observation_feature | continuous_geometry | engineering_approximation |
| EMC-048 | Via inductance | dense_reward, observation_feature | layered_graph | engineering_approximation |
| EMC-049 | Via capacitance to a plane | dense_reward, observation_feature | layered_graph | engineering_approximation |
| EMC-051 | Place driver, connector and source resistor together | dense_reward, planning_heuristic | geometric_graph | empirical_heuristic |
| AMD-005 | Bulk capacitor consolidation by equal ESR and ESL | feasibility_constraint, planning_heuristic | circuit_matrix | engineering_approximation |
| AMD-006 | Decoupling capacitor ESR window | feasibility_constraint, verification_criterion | netlist_graph, circuit_matrix | device_specific |
| AMD-007 | Smallest package or largest value capacitor selection | planning_heuristic, dense_reward | circuit_matrix | empirical_heuristic |
| AMD-008 | Paralleling capacitors to divide inductance | dense_reward, observation_feature | circuit_matrix | fundamental_physical |
| AMD-009 | Mounted capacitor resonant frequency | observation_feature, dense_reward | circuit_matrix | fundamental_physical |
| AMD-020 | Plane pair spreading inductance | dense_reward, planning_heuristic | layered_graph | engineering_approximation |
| AMD-023 | High transient supplies near the device surface | planning_heuristic, dense_reward | layered_graph | engineering_approximation |
| AMD-024 | Capacitor board side follows plane depth | planning_heuristic, action_mask | layered_graph | engineering_approximation |
| AMD-036 | Low-loss laminate by length and data rate | planning_heuristic, observation_feature | netlist_graph | empirical_heuristic |
| AMD-038 | Impedance tolerance improves with trace width | observation_feature, dense_reward | continuous_geometry | engineering_approximation |
| AMD-042 | Outermost stripline layers for high-speed signals | planning_heuristic, dense_reward | layered_graph | empirical_heuristic |
| AMD-051 | Return loss to excess capacitance conversion | verification_criterion, observation_feature | circuit_matrix | empirical_heuristic |
| TH-001 | Junction-to-ambient thermal budget | feasibility_constraint, dense_reward | continuous_geometry, heterogeneous_graph | fundamental_physical |
| TH-002 | Minimum board area per watt under natural convection | feasibility_constraint, planning_heuristic | continuous_geometry, occupancy_grid | empirical_heuristic |
| TH-003 | Minimum board area from target theta_JA and package theta_JC | feasibility_constraint, planning_heuristic | continuous_geometry, occupancy_grid | engineering_approximation |
| TH-004 | Thermal resistance of a plated through via | dense_reward, observation_feature | continuous_geometry, geometric_graph | fundamental_physical |
| TH-006 | Lateral thermal resistance of a copper plane | dense_reward, observation_feature | continuous_geometry, circuit_matrix | fundamental_physical |
| TH-007 | Copper weight versus dissipated power | feasibility_constraint, planning_heuristic | layered_graph | empirical_heuristic |
| TH-009 | Vertical thermal resistance between copper layers through FR-4 | observation_feature, dense_reward | continuous_geometry, layered_graph | fundamental_physical |
| TH-010 | Board surface to air thermal resistance | observation_feature, dense_reward | continuous_geometry, occupancy_grid | engineering_approximation |
| TH-011 | Attach the heat sink on the lowest-resistance side of the junction | planning_heuristic, terminal_reward | continuous_geometry, heterogeneous_graph | engineering_approximation |
| TH-014 | Forced-convection heat transfer coefficient for a board | observation_feature, planning_heuristic | continuous_geometry | engineering_approximation |
| TH-015 | Natural-convection velocity over a warm board | observation_feature | continuous_geometry | engineering_approximation |
| TH-016 | Effect of buried planes on junction-to-ambient resistance | planning_heuristic, observation_feature | layered_graph | empirical_heuristic |
| TH-017 | Altitude derating of thermal resistance | verification_criterion, feasibility_constraint | continuous_geometry | empirical_heuristic |
| TH-018 | Junction temperature with a top heat sink in parallel with the board path | verification_criterion, observation_feature | continuous_geometry, heterogeneous_graph | engineering_approximation |
| TH-019 | Thermal interface resistance | observation_feature | continuous_geometry | fundamental_physical |
| TH-020 | Verify junction temperature with psi metrics, not theta_JC | verification_criterion, supervision_source | continuous_geometry | engineering_approximation |
| TH-026 | Scale center-pad stencil opening with stencil thickness | planning_heuristic, verification_criterion | continuous_geometry | device_specific |
| TH-032 | Match board thermal pad to package exposed pad | feasibility_constraint, verification_criterion | continuous_geometry | manufacturing_requirement |
| TH-033 | Stencil aperture area ratio | feasibility_constraint, verification_criterion | continuous_geometry | manufacturing_requirement |
| TH-034 | Stencil aperture aspect ratio | feasibility_constraint, verification_criterion | continuous_geometry | manufacturing_requirement |
| TH-036 | Lead aperture reduction at fine pitch | verification_criterion, planning_heuristic | continuous_geometry | manufacturing_requirement |
| TH-044 | Via current capacity | feasibility_constraint, dense_reward | continuous_geometry, netlist_graph | empirical_heuristic |
| TH-054 | ESD clamp voltage with parasitic inductance | dense_reward, verification_criterion | continuous_geometry, circuit_matrix | fundamental_physical |
| TH-061 | Large ground via with tight plane clearance for ESD | dense_reward | continuous_geometry, layered_graph | empirical_heuristic |
| ECSS-002 | Etch-tolerance compensation of drawn width and spacing | feasibility_constraint, observation_feature | continuous_geometry | manufacturing_requirement |
| ECSS-005 | Internal annular ring and internal pad size | feasibility_constraint, action_mask | continuous_geometry, layered_graph | manufacturing_requirement |
| ECSS-006 | External annular ring and external pad size | feasibility_constraint, action_mask | continuous_geometry | manufacturing_requirement |
| ECSS-007 | Pad diameter from annular ring, drill and finished hole | planning_heuristic, observation_feature | continuous_geometry | engineering_approximation |
| ECSS-008 | Retain non-functional pads with limited removal | feasibility_constraint, verification_criterion | layered_graph | manufacturing_requirement |
| ECSS-009 | Via aspect ratio limit | action_mask, feasibility_constraint | layered_graph, continuous_geometry | manufacturing_requirement |
| ECSS-010 | Board thickness and layer count ceilings by resin system | feasibility_constraint, action_mask | layered_graph | manufacturing_requirement |
| ECSS-011 | Symmetric stackup about the mid-plane | dense_reward, verification_criterion | layered_graph | manufacturing_requirement |
| ECSS-013 | Two-ply dielectric and thin-core restrictions between layers | feasibility_constraint, action_mask | layered_graph | manufacturing_requirement |
| ECSS-014 | Worst-case dielectric thickness from tolerance and copper roughness | feasibility_constraint, planning_heuristic | layered_graph | engineering_approximation |
| ECSS-015 | Finished copper thickness for design calculations | observation_feature, planning_heuristic | layered_graph | manufacturing_requirement |
| ECSS-026 | Track temperature and temperature-rise limits | feasibility_constraint, dense_reward | hybrid, geometric_graph | manufacturing_requirement |
| ECSS-027 | Track ampacity in vacuum: closed-form fit | feasibility_constraint, dense_reward | hybrid, geometric_graph | engineering_approximation |
| ECSS-028 | Ampacity corrections for outer layers and thin boards | feasibility_constraint, observation_feature | hybrid, layered_graph | engineering_approximation |
| ECSS-030 | Via current capacity by equivalent copper section | feasibility_constraint, action_mask | geometric_graph, circuit_matrix | engineering_approximation |
| ECSS-032 | Minimum copper weight for power distribution | planning_heuristic, feasibility_constraint | layered_graph, netlist_graph | empirical_heuristic |
| ECSS-041 | Shorten high-speed and noise-sensitive routes | dense_reward, planning_heuristic | netlist_graph, geometric_graph | empirical_heuristic |
| ECSS-046 | Component-free strip along board edges | action_mask, dense_reward | occupancy_grid, continuous_geometry | manufacturing_requirement |
| ECSS-048 | Minimum pad-to-via track length for SMT fan-out | feasibility_constraint, action_mask | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-049 | Track neck-down and length at soldered pads | feasibility_constraint, action_mask | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-051 | Land pattern dimensions from component tolerances | planning_heuristic, verification_criterion | continuous_geometry | engineering_approximation |
| ECSS-052 | Area-array pad diameter by pitch | feasibility_constraint, planning_heuristic | continuous_geometry | manufacturing_requirement |
| ECSS-053 | Flex bend radius relative to thickness | feasibility_constraint, planning_heuristic | continuous_geometry, layered_graph | manufacturing_requirement |
| ECSS-057 | Annular ring and pad size on flex layers | feasibility_constraint, action_mask | continuous_geometry, layered_graph | manufacturing_requirement |
| ECSS-059 | Microvia aspect ratio, diameter, span and pad size | action_mask, feasibility_constraint | layered_graph | manufacturing_requirement |
| MIX-015 | Crystal load capacitance including board stray | verification_criterion, observation_feature | circuit_matrix, continuous_geometry | fundamental_physical |
| MIX-016 | Oscillator gain margin of at least five | feasibility_constraint, verification_criterion | circuit_matrix | device_specific |
| MIX-017 | Frequency error from stray-capacitance variation | verification_criterion, observation_feature | circuit_matrix | engineering_approximation |
| MIX-022 | Core regulator output capacitors with bounded ESR | feasibility_constraint, verification_criterion | netlist_graph | device_specific |
| MIX-027 | Ground plane adjacent to power plane and to each high-speed layer | feasibility_constraint, planning_heuristic | layered_graph | empirical_heuristic |
| MIX-028 | Tracks that fit between BGA pads | feasibility_constraint, planning_heuristic | continuous_geometry | manufacturing_requirement |
| MIX-031 | Two-inch boundary between lumped and transmission-line traces | planning_heuristic, observation_feature | netlist_graph | empirical_heuristic |
| MIX-049 | Minimum annular ring on pads and vias | feasibility_constraint, action_mask | geometric_graph | manufacturing_requirement |

## T1: local geometric query (142)

| ID | Principle | RL role (primary, secondary) | Representation | Type |
|---|---|---|---|---|
| TL-015 | Parallel termination at the load | dense_reward, verification_criterion | netlist_graph, geometric_graph | engineering_approximation |
| TL-018 | Width-normalised trace spacing for crosstalk | dense_reward, feasibility_constraint | geometric_graph, continuous_geometry | empirical_heuristic |
| TL-019 | Spacing of at least three dielectric heights | dense_reward, feasibility_constraint | geometric_graph, layered_graph | empirical_heuristic |
| TL-021 | Coupled length minimisation | dense_reward, observation_feature | geometric_graph, continuous_geometry | engineering_approximation |
| TL-022 | Combined spacing and coupled-length crosstalk score | dense_reward, observation_feature | geometric_graph, continuous_geometry | engineering_approximation |
| TL-023 | Orthogonal routing on adjacent signal layers | dense_reward, planning_heuristic | layered_graph, geometric_graph | empirical_heuristic |
| TL-024 | Five-width spacing between differential pairs | feasibility_constraint, dense_reward | geometric_graph, continuous_geometry | empirical_heuristic |
| TL-025 | Keep-out from other and periodic signals | feasibility_constraint, action_mask | geometric_graph, heterogeneous_graph | device_specific |
| TL-026 | Pair separation larger than twice the pair gap | feasibility_constraint, dense_reward | geometric_graph, continuous_geometry | empirical_heuristic |
| TL-032 | Length compensation at the mismatched end | dense_reward, verification_criterion | continuous_geometry, geometric_graph | empirical_heuristic |
| TL-033 | Pair symmetry and short uncoupled breakout | feasibility_constraint, dense_reward | continuous_geometry, geometric_graph | device_specific |
| TL-035 | No routing across plane splits or voids | feasibility_constraint, action_mask | layered_graph, occupancy_grid | engineering_approximation |
| TL-036 | Clearance from plane voids | feasibility_constraint, dense_reward | layered_graph, geometric_graph | empirical_heuristic |
| TL-037 | Clearance from the reference plane edge | action_mask, feasibility_constraint | layered_graph, geometric_graph | empirical_heuristic |
| TL-038 | Stitching capacitors at unavoidable split crossings | verification_criterion, dense_reward | heterogeneous_graph, geometric_graph | empirical_heuristic |
| TL-039 | Ground stitching vias at signal layer changes | feasibility_constraint, dense_reward | heterogeneous_graph, layered_graph | empirical_heuristic |
| TL-044 | Avoid slots from merged via clearances | dense_reward, action_mask | geometric_graph, occupancy_grid | empirical_heuristic |
| TL-047 | Small in-line parts with voided reference below | verification_criterion | layered_graph, heterogeneous_graph | empirical_heuristic |
| TL-048 | Partial void under ESD and EMI parts | verification_criterion, dense_reward | layered_graph, heterogeneous_graph | empirical_heuristic |
| TL-050 | Bend segment length and jog leg spacing | feasibility_constraint, dense_reward | continuous_geometry | empirical_heuristic |
| TL-063 | Keep-out around clock sources and noisy parts | action_mask, dense_reward | heterogeneous_graph, geometric_graph | empirical_heuristic |
| EMC-007 | Keep digital signals entirely over the digital ground region | feasibility_constraint, action_mask | continuous_geometry | empirical_heuristic |
| EMC-009 | Ferrite bead and capacitor PI filter ordering at the IC supply | verification_criterion, planning_heuristic | netlist_graph | empirical_heuristic |
| EMC-010 | I/O pin noise filter: series resistor at the pin and capacitor side selection | dense_reward, planning_heuristic | heterogeneous_graph | empirical_heuristic |
| EMC-013 | Crystal keepout of 1 inch | action_mask, dense_reward | geometric_graph | empirical_heuristic |
| EMC-014 | Minimise oscillator and program-control input loops | dense_reward, verification_criterion | continuous_geometry | empirical_heuristic |
| EMC-015 | Local ground island beneath the microcontroller | dense_reward, verification_criterion | continuous_geometry | empirical_heuristic |
| EMC-016 | Crosstalk scaling with parallel run and spacing | dense_reward, observation_feature | geometric_graph | engineering_approximation |
| EMC-019 | Connector I/O capacitors to a wide chassis-bonded ground | verification_criterion, dense_reward | heterogeneous_graph | empirical_heuristic |
| EMC-021 | Differential-mode radiated field of a small current loop | dense_reward, verification_criterion | circuit_matrix | engineering_approximation |
| EMC-024 | No plane cut beneath the high-current switching path | feasibility_constraint, action_mask | continuous_geometry | empirical_heuristic |
| EMC-025 | Input-capacitor loop area versus switch spike and emission | dense_reward, supervision_source | continuous_geometry | device_specific |
| EMC-026 | Input LC filter between converter and long leads | verification_criterion, planning_heuristic | heterogeneous_graph | empirical_heuristic |
| EMC-028 | Input capacitor first and closest to VIN and PGND | dense_reward, planning_heuristic | geometric_graph | empirical_heuristic |
| EMC-029 | Minimise switch-node copper area | dense_reward | continuous_geometry | empirical_heuristic |
| EMC-030 | RC snubber placed directly across SW and PGND | dense_reward, planning_heuristic | geometric_graph | empirical_heuristic |
| EMC-031 | Output capacitor closes the inductor-to-PGND loop | dense_reward | geometric_graph | empirical_heuristic |
| EMC-032 | Route the converter power stage without vias | action_mask, dense_reward | layered_graph | empirical_heuristic |
| EMC-033 | Feedback trace separation from inductor and noisy copper | dense_reward, planning_heuristic | occupancy_grid | empirical_heuristic |
| EMC-034 | Feedback divider and small-signal parts at the IC pins | dense_reward | geometric_graph | empirical_heuristic |
| EMC-035 | Quiet and power grounds joined once at the thermal pad | verification_criterion, feasibility_constraint | layered_graph | empirical_heuristic |
| EMC-041 | Inductor type and distance to sensitive circuitry | dense_reward, action_mask | geometric_graph | empirical_heuristic |
| EMC-044 | Commutation-loop inductance limits turn-off overshoot | dense_reward, verification_criterion | circuit_matrix | engineering_approximation |
| EMC-047 | Plane-pair capacitance | dense_reward, observation_feature | layered_graph | fundamental_physical |
| EMC-050 | Return current distribution beneath a trace | dense_reward, observation_feature | continuous_geometry | engineering_approximation |
| EMC-052 | Rail-to-rail capacitor and midpoint ground for differential drivers | verification_criterion, dense_reward | geometric_graph | empirical_heuristic |
| EMC-056 | Coplanar ground clearance and stitching pitch along traces | feasibility_constraint, dense_reward | continuous_geometry | empirical_heuristic |
| EMC-059 | High-frequency bypass capacitor distance and layer | feasibility_constraint, dense_reward | geometric_graph | empirical_heuristic |
| EMC-060 | Supply vias enter the capacitor before the IC pin | verification_criterion, dense_reward | layered_graph | empirical_heuristic |
| EMC-061 | Stray capacitance at the inverting input | dense_reward, verification_criterion | circuit_matrix | engineering_approximation |
| EMC-062 | Clear all planes under sensitive amplifier nodes | dense_reward, verification_criterion | layered_graph | empirical_heuristic |
| EMC-063 | Capacitive load pole at amplifier output | dense_reward, verification_criterion | circuit_matrix | engineering_approximation |
| AMD-011 | Capacitor placement within one fortieth of a wavelength | dense_reward, planning_heuristic | geometric_graph | empirical_heuristic |
| AMD-012 | Mid-frequency ceramics within two electrical inches | feasibility_constraint, dense_reward | geometric_graph | device_specific |
| AMD-014 | Component keep-out around a BGA for rework | action_mask, feasibility_constraint | continuous_geometry, occupancy_grid | manufacturing_requirement |
| AMD-015 | VREF capacitor per pin | feasibility_constraint, dense_reward | netlist_graph, geometric_graph | device_specific |
| AMD-016 | Capacitor vias abutting lands | dense_reward, feasibility_constraint | continuous_geometry | empirical_heuristic |
| AMD-017 | Side vias and doubled vias on capacitor lands | dense_reward, planning_heuristic | continuous_geometry | empirical_heuristic |
| AMD-018 | No via sharing between capacitors | action_mask, feasibility_constraint | heterogeneous_graph | empirical_heuristic |
| AMD-019 | Decoupling loop area minimisation | dense_reward, observation_feature | geometric_graph | fundamental_physical |
| AMD-021 | Interplane capacitance estimate | observation_feature | layered_graph, continuous_geometry | engineering_approximation |
| AMD-025 | VCC and GND via proximity | dense_reward, observation_feature | geometric_graph | fundamental_physical |
| AMD-029 | Ground rather than power as signal reference | planning_heuristic, dense_reward | layered_graph | empirical_heuristic |
| AMD-032 | Receiver stub length limit | feasibility_constraint, dense_reward | geometric_graph | empirical_heuristic |
| AMD-037 | Widest practical trace for resistive loss | dense_reward, observation_feature | continuous_geometry | engineering_approximation |
| AMD-039 | Differential impedance and width to spacing limit | feasibility_constraint, dense_reward | continuous_geometry, em_field | empirical_heuristic |
| AMD-040 | Avoid broadside-coupled pairs at 10 Gb/s | action_mask, feasibility_constraint | layered_graph | empirical_heuristic |
| AMD-041 | Route critical serial pairs first, straight and short | dense_reward, planning_heuristic | geometric_graph, occupancy_grid | empirical_heuristic |
| AMD-044 | Pair length matching at bends and transitions | dense_reward, verification_criterion | continuous_geometry, geometric_graph | engineering_approximation |
| AMD-047 | GSSG differential via geometry with proportional scaling | planning_heuristic, observation_feature | continuous_geometry, em_field | device_specific |
| AMD-052 | No P/N crossover vias | action_mask, planning_heuristic | netlist_graph, geometric_graph | empirical_heuristic |
| TH-005 | Fill the exposed pad with a parallel thermal via array | dense_reward, planning_heuristic | continuous_geometry, geometric_graph | empirical_heuristic |
| TH-008 | Keep heat-spreading copper unbroken across the heat flow | dense_reward, observation_feature | continuous_geometry, occupancy_grid | empirical_heuristic |
| TH-021 | Solderable thermal land under an exposed-pad package | feasibility_constraint, action_mask | continuous_geometry | device_specific |
| TH-022 | Adequate thermal via count with diminishing returns | planning_heuristic, observation_feature | continuous_geometry, geometric_graph | empirical_heuristic |
| TH-023 | Limit thermal via drill to avoid solder wicking | feasibility_constraint, action_mask | continuous_geometry | manufacturing_requirement |
| TH-024 | Component-side solder mask cap as an option for open thermal vias | verification_criterion, planning_heuristic | continuous_geometry | manufacturing_requirement |
| TH-025 | Solid plane connection for thermal vias | feasibility_constraint, action_mask | continuous_geometry, layered_graph | empirical_heuristic |
| TH-027 | Minimum soldered fraction of the exposed pad | verification_criterion | continuous_geometry | empirical_heuristic |
| TH-028 | Non-solder-mask-defined perimeter lands | verification_criterion, planning_heuristic | continuous_geometry | manufacturing_requirement |
| TH-029 | QFN land toe and heel extension | feasibility_constraint, verification_criterion | continuous_geometry | manufacturing_requirement |
| TH-030 | Fine-pitch QFN pad width window | feasibility_constraint, action_mask | continuous_geometry | manufacturing_requirement |
| TH-031 | Clearance between center pad and lead lands | feasibility_constraint, action_mask | continuous_geometry | manufacturing_requirement |
| TH-035 | Segmented center-pad paste coverage | feasibility_constraint, verification_criterion | continuous_geometry | manufacturing_requirement |
| TH-037 | Routing and via keep-out at QFN pin 1 | action_mask, feasibility_constraint | continuous_geometry, occupancy_grid | device_specific |
| TH-045 | Gate-drive trace width and length | feasibility_constraint, dense_reward | continuous_geometry, netlist_graph | empirical_heuristic |
| TH-046 | Pair high-side gate and switch-node traces | dense_reward, observation_feature | continuous_geometry, geometric_graph | empirical_heuristic |
| TH-047 | Bulk capacitor at the power entry with multiple vias | dense_reward, planning_heuristic | heterogeneous_graph, continuous_geometry | empirical_heuristic |
| TH-051 | Short, wide switch-node copper between FETs | dense_reward, terminal_reward | continuous_geometry, heterogeneous_graph | empirical_heuristic |
| TH-053 | Shunt resistor position in the power path | planning_heuristic, dense_reward | heterogeneous_graph, netlist_graph | empirical_heuristic |
| TH-055 | TVS close to the connector and protected IC far away | dense_reward, planning_heuristic | heterogeneous_graph, netlist_graph | empirical_heuristic |
| TH-056 | No stub between protected line and TVS | feasibility_constraint, dense_reward | netlist_graph, continuous_geometry | engineering_approximation |
| TH-057 | Keep unprotected traces out of the connector-to-TVS zone | action_mask, feasibility_constraint | continuous_geometry, occupancy_grid | empirical_heuristic |
| TH-058 | Limit corner sharpness on ESD and switching traces | feasibility_constraint, action_mask | continuous_geometry | empirical_heuristic |
| TH-059 | Reach the TVS pin before any via to the protected IC | feasibility_constraint, action_mask | netlist_graph, geometric_graph, layered_graph | empirical_heuristic |
| TH-060 | Low-inductance TVS ground connection | dense_reward, planning_heuristic | continuous_geometry, layered_graph | empirical_heuristic |
| TH-062 | Chassis ground point next to TVS and connector | planning_heuristic, dense_reward | heterogeneous_graph, continuous_geometry | empirical_heuristic |
| ECSS-001 | Minimum track width and spacing versus copper thickness | feasibility_constraint, action_mask | continuous_geometry, geometric_graph | manufacturing_requirement |
| ECSS-003 | Confine fine-pitch tracks to short low-voltage escapes | feasibility_constraint, dense_reward | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-004 | Centre tracks between array pads and exit before turning | dense_reward, verification_criterion | continuous_geometry, geometric_graph | manufacturing_requirement |
| ECSS-016 | Gridded copper planes and their resistance penalty | planning_heuristic, observation_feature | occupancy_grid, layered_graph | empirical_heuristic |
| ECSS-017 | Minimum copper and dielectric feature size against slivers | verification_criterion, feasibility_constraint | continuous_geometry, occupancy_grid | manufacturing_requirement |
| ECSS-018 | Voltage-dependent spacing between internal conductors | feasibility_constraint, action_mask | geometric_graph, continuous_geometry | engineering_approximation |
| ECSS-019 | External spacing with and without conformal coating | feasibility_constraint, action_mask | geometric_graph, continuous_geometry | engineering_approximation |
| ECSS-020 | Interlayer insulation versus voltage | feasibility_constraint, verification_criterion | layered_graph, geometric_graph | engineering_approximation |
| ECSS-021 | Conductor clearance to hole wall and board edge | feasibility_constraint, action_mask | continuous_geometry, geometric_graph | manufacturing_requirement |
| ECSS-022 | Hole-wall to hole-wall spacing and registration allowance | feasibility_constraint, action_mask | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-023 | Double-insulation spacing for critical nets | feasibility_constraint, action_mask | heterogeneous_graph, geometric_graph | manufacturing_requirement |
| ECSS-024 | Interlayer double insulation by three methods | feasibility_constraint, planning_heuristic | layered_graph, geometric_graph | manufacturing_requirement |
| ECSS-025 | No large floating metal | feasibility_constraint, verification_criterion | netlist_graph, continuous_geometry | manufacturing_requirement |
| ECSS-029 | Parallel tracks closer than 25 mm share heating | feasibility_constraint, dense_reward | geometric_graph, hybrid | engineering_approximation |
| ECSS-031 | Ampacity allowance for copper-anchored short necks | feasibility_constraint, planning_heuristic | geometric_graph, hybrid | empirical_heuristic |
| ECSS-033 | Redundant vias and minimal layer changes on critical nets | feasibility_constraint, action_mask | netlist_graph, layered_graph | manufacturing_requirement |
| ECSS-034 | Route controlled-impedance tracks on one layer without vias | dense_reward, action_mask | layered_graph, netlist_graph | empirical_heuristic |
| ECSS-036 | Constant spacing in differential pairs | feasibility_constraint, dense_reward | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-037 | Differential pair escape in 1 mm pitch arrays | action_mask, feasibility_constraint | continuous_geometry, geometric_graph | manufacturing_requirement |
| ECSS-042 | Isolate highly sensitive signals by spacing or shielding | dense_reward, verification_criterion | geometric_graph, heterogeneous_graph | empirical_heuristic |
| ECSS-044 | Surface copper clearance to edges, holes and hardware | feasibility_constraint, action_mask | continuous_geometry, geometric_graph | manufacturing_requirement |
| ECSS-045 | Component spacing and lead clearance | action_mask, feasibility_constraint | geometric_graph, occupancy_grid | manufacturing_requirement |
| ECSS-047 | Pad-to-pad and body-to-pad spacing | action_mask, feasibility_constraint | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-050 | Thermal relief between component holes and planes | feasibility_constraint, verification_criterion | continuous_geometry, layered_graph | manufacturing_requirement |
| ECSS-054 | Keep bends free of vias, corners and terminations | action_mask, feasibility_constraint | geometric_graph, continuous_geometry | manufacturing_requirement |
| ECSS-055 | Flex edge clearance and reinforcement strip | feasibility_constraint, action_mask | continuous_geometry | manufacturing_requirement |
| ECSS-056 | Flex conductor insulation versus voltage | feasibility_constraint, action_mask | geometric_graph, layered_graph | manufacturing_requirement |
| ECSS-058 | Heat sink edge margins, webs and thickness | feasibility_constraint, action_mask | layered_graph, continuous_geometry | manufacturing_requirement |
| ECSS-060 | Microvia-layer dielectric window | feasibility_constraint, action_mask | layered_graph, geometric_graph | manufacturing_requirement |
| MIX-008 | Disjunctive non-overlap of rotatable rectangles | feasibility_constraint, action_mask | continuous_geometry | fundamental_physical |
| MIX-010 | Component-centric reward: passives near their supply pin without overlap | dense_reward, action_mask | netlist_graph, occupancy_grid | empirical_heuristic |
| MIX-011 | Passive-to-nearest-pin total wirelength | terminal_reward, dense_reward | netlist_graph, geometric_graph | engineering_approximation |
| MIX-018 | Crystal and load capacitors close to the oscillator pins, symmetric | dense_reward, planning_heuristic | geometric_graph, netlist_graph | empirical_heuristic |
| MIX-019 | Grounded guard ring around the crystal circuit | verification_criterion, dense_reward | continuous_geometry, occupancy_grid | empirical_heuristic |
| MIX-020 | Dedicated local ground area under the oscillator | verification_criterion, planning_heuristic | layered_graph, continuous_geometry | empirical_heuristic |
| MIX-021 | One 100 nF capacitor per VDD pin plus one bulk capacitor | feasibility_constraint, dense_reward | netlist_graph, geometric_graph | device_specific |
| MIX-023 | Memory bus trace length limit before termination | feasibility_constraint, dense_reward | netlist_graph, geometric_graph | device_specific |
| MIX-024 | Memory bus length matching to the clock | verification_criterion, dense_reward | netlist_graph | device_specific |
| MIX-026 | Isolate memory clock and address lanes from data | feasibility_constraint, dense_reward | geometric_graph, layered_graph | empirical_heuristic |
| MIX-048 | Path delay as the sum of track, via and die delays | verification_criterion, dense_reward | layered_graph, netlist_graph | engineering_approximation |
| MIX-050 | Solder mask web and mask-to-copper clearance | feasibility_constraint, verification_criterion | geometric_graph | manufacturing_requirement |
| MIX-051 | Copper and component clearance to the board edge | action_mask, feasibility_constraint | continuous_geometry, occupancy_grid | manufacturing_requirement |
| MIX-052 | Minimum web between drilled holes | action_mask, feasibility_constraint | geometric_graph | manufacturing_requirement |
| MIX-054 | Thermal relief spokes for solderability | verification_criterion, feasibility_constraint | continuous_geometry, heterogeneous_graph | empirical_heuristic |
| MIX-055 | Courtyard clearance between footprints | action_mask, feasibility_constraint | continuous_geometry, occupancy_grid | manufacturing_requirement |

## T2: global graph or geometry pass (20)

| ID | Principle | RL role (primary, secondary) | Representation | Type |
|---|---|---|---|---|
| TL-040 | No overlap of unrelated planes | dense_reward, verification_criterion | layered_graph, occupancy_grid | empirical_heuristic |
| TL-060 | Minimum return loop area | dense_reward, terminal_reward | occupancy_grid, layered_graph | engineering_approximation |
| EMC-005 | Ground grid on two-layer boards with no dead-end copper | dense_reward, verification_criterion | layered_graph | empirical_heuristic |
| EMC-008 | Single-point supply distribution to avoid shared impedance | dense_reward, planning_heuristic | netlist_graph | empirical_heuristic |
| EMC-012 | Functional zoning ordered by circuit speed | planning_heuristic, dense_reward | geometric_graph | empirical_heuristic |
| AMD-004 | Bulk capacitor sharing across I/O banks | feasibility_constraint, verification_criterion | netlist_graph | device_specific |
| AMD-013 | Concentric placement priority around the device | planning_heuristic, dense_reward | heterogeneous_graph, geometric_graph | empirical_heuristic |
| AMD-031 | Fly-by multi-drop topology with far-end termination | feasibility_constraint, planning_heuristic | netlist_graph, geometric_graph | empirical_heuristic |
| TH-012 | Superpose temperature rise from multiple heat sources | dense_reward, observation_feature | circuit_matrix, geometric_graph | engineering_approximation |
| TH-043 | Minimise high-current loop area and path length | dense_reward, terminal_reward | heterogeneous_graph, continuous_geometry | engineering_approximation |
| TH-052 | Kelvin and differential routing of sense signals | feasibility_constraint, verification_criterion | netlist_graph, continuous_geometry | empirical_heuristic |
| ECSS-012 | Homogeneous copper distribution and dummy fill | dense_reward, terminal_reward | occupancy_grid, layered_graph | manufacturing_requirement |
| MIX-001 | Smooth same-layer net-crossing penalty | dense_reward, observation_feature | geometric_graph, netlist_graph | engineering_approximation |
| MIX-002 | Orientation-aware smooth half-perimeter wirelength | dense_reward, terminal_reward | netlist_graph, continuous_geometry | engineering_approximation |
| MIX-003 | Scheduled multi-objective placement cost | dense_reward, planning_heuristic | hybrid, geometric_graph | engineering_approximation |
| MIX-004 | Routed pin-pair fraction as routability criterion | terminal_reward, verification_criterion | netlist_graph, occupancy_grid | engineering_approximation |
| MIX-005 | Bin-based component density equalisation | dense_reward, observation_feature | occupancy_grid | engineering_approximation |
| MIX-006 | Max-margin separation of net convex hulls | dense_reward, planning_heuristic | geometric_graph, netlist_graph | engineering_approximation |
| MIX-009 | Total half-perimeter wirelength plus net-length spread | dense_reward, terminal_reward | netlist_graph, geometric_graph | engineering_approximation |
| MIX-053 | Creepage distance between nets at different potential | feasibility_constraint, verification_criterion | continuous_geometry, geometric_graph | manufacturing_requirement |

## T3: 2D field or sparse linear solve (10)

| ID | Principle | RL role (primary, secondary) | Representation | Type |
|---|---|---|---|---|
| AMD-001 | PDN target impedance from ripple budget | verification_criterion, terminal_reward | circuit_matrix | engineering_approximation |
| AMD-002 | Frequency-resolved transient current extraction | verification_criterion, supervision_source | circuit_matrix | fundamental_physical |
| AMD-003 | Substitute decoupling network impedance mask | verification_criterion, terminal_reward | circuit_matrix | device_specific |
| AMD-010 | Anti-resonance peak avoidance between PDN stages | terminal_reward, verification_criterion | circuit_matrix | engineering_approximation |
| AMD-046 | Reference plane clearing under SMT pads | verification_criterion, planning_heuristic | em_field, layered_graph | engineering_approximation |
| TH-013 | Board thermal resistance lattice | terminal_reward, verification_criterion | circuit_matrix, occupancy_grid | engineering_approximation |
| MIX-007 | Spectral seed placement from the netlist graph | planning_heuristic, observation_feature | netlist_graph | engineering_approximation |
| MIX-012 | Fewest decoupling capacitors that meet target impedance | verification_criterion, terminal_reward | circuit_matrix, em_field | engineering_approximation |
| MIX-013 | Step reward from frequency points brought under target impedance | dense_reward, terminal_reward | circuit_matrix, hybrid | engineering_approximation |
| MIX-014 | Pick capacitor whose resonance matches the worst impedance peak | planning_heuristic, supervision_source | circuit_matrix | empirical_heuristic |

## T4: 3D full-wave, CFD or transient (2)

| ID | Principle | RL role (primary, secondary) | Representation | Type |
|---|---|---|---|---|
| AMD-045 | Plane cutouts at differential bends | verification_criterion, supervision_source | em_field, continuous_geometry | empirical_heuristic |
| AMD-050 | Excess capacitance and inductance from TDR | verification_criterion, supervision_source | em_field | fundamental_physical |
