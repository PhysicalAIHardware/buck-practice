# From PCB engineering literature to executable design knowledge

24 December 2026

## Summary

**The dataset exists and is usable with care.** It holds 304 distinct, page-cited PCB design principles in your JSON schema, from openly available sources. Before correction, 6.6% contained a major error even though every citation was valid. All known errors were fixed, but the fixes were not re-audited and no engineer has reviewed the set.

**The five named textbooks, IPC and JEDEC are not in it.** I found no legal open copies, so nothing here is attributed to their text.

**In the experiment, extra knowledge in the reward did not help.** On one small synthetic problem (placing 8 decoupling capacitors):

- Removing illegal moves improved RL.
- Adding a distance rule to the reward made it worse, and adding a cheap physics model made no measurable difference.
- A simple placement rule that needs no simulation matched the best single-shot RL policy.

**Checking the solver mattered more than choosing the algorithm.** My first simulation model depended on mesh size. It gave plausible but wrong rankings until a convergence test exposed it. All results here come from the corrected model.

**Novelty:** extraction alone is a weak claim. An audited, scoped, executable rule set, combined with controlled evidence of when it helps, is defensible.

| Deliverable | Where |
|---|---|
| 1. Annotated bibliography | Section 2, [books and standards](dataset/bibliography_books_standards.json) |
| 2. Taxonomy | Section 3 |
| 3, 5. Database and JSON dataset | [principles.json](dataset/principles.json), [annotations.json](dataset/annotations.json), [schema](dataset/principle.schema.json) |
| 4. Formula catalogue | Section 4, [full catalogue](docs/formula_catalogue.md) |
| 6. Cost classification | Section 6, [full list](docs/cost_and_rl_roles.md) |
| 7. Dependency graph | Section 7, [dependency_graph.json](dataset/dependency_graph.json) |
| 8. Extraction pipeline | Section 9 |
| 9. RL environment | Section 10 |
| 10. Research gaps | Section 11 |
| 11. Hypotheses | Section 12 |
| 12. Experiment | Section 13, [code and commands](experiment/README.md) |

## 1. How to read the evidence

| Label | Meaning |
|---|---|
| **[V]** | Checked by the deep-research workflow: three independent verifiers per claim, all confirming that the source says it |
| **[R]** | Read in the cited document during this project, without three-way verification |
| **[M]** | Measured here; scripts and results are in `experiment/` |
| **[P]** | Proposed here; not established in the literature |

A vote or an anchor check confirms what a source *says*. It does not show that the rule is generally accurate.

## 2. Bibliography (deliverable 1)

### 2.1 Sources actually read and used in the dataset

| Source | Used for | Principles |
|---|---|---|
| [ECSS-Q-ST-70-12C](https://ecss.nl/wp-content/uploads/standards/ecss-q/ECSS-Q-ST-70-12C14July2014.pdf), 173 pages | Spacing, annular ring, ampacity, insulation, flex, stackup. The only full standard that was openly available. It is for space hardware, so its limits are conservative | 55 |
| [AMD UG483](https://docs.amd.com/v/u/en-US/ug483_7Series_PCB) | Power delivery, capacitor mounting, via transitions | 41 |
| [TI SPRAAR7J](https://www.ti.com/lit/an/spraar7j/spraar7j.pdf) | Interface-scoped limits for USB, PCIe, SATA and HDMI | 29 |
| [TI SZZA009](https://www.ti.com/lit/an/szza009/szza009.pdf) | EMI layout | 18 |
| [TI SNVA419C](https://www.ti.com/lit/an/snva419c/snva419c.pdf) | Board thermal resistance models | 15 |
| [TI SLYP173](https://www.ti.com/lit/ml/slyp173/slyp173.pdf) | Trace, via and plane parasitics | 14 |
| [NXP AN2536](https://www.nxp.com/docs/en/application-note/AN2536.pdf) | Impedance and memory-bus case study | 11 |
| [TI AN-905 / SNLA035](https://www.ti.com/lit/an/snla035b/snla035b.pdf) | Closed-form line equations | 10 |
| [TI SLUA271C](https://www.ti.com/lit/an/slua271c/slua271c.pdf), [SLVA680A](https://www.ti.com/lit/an/slva680a/slva680a.pdf), [SLVA959B](https://www.ti.com/lit/an/slva959b/slva959b.pdf), [SLYT614](https://www.ti.com/lit/an/slyt614/slyt614.pdf) | QFN assembly, ESD, motor drivers, buck converters | 10, 9, 8, 8 |
| [KiCad 10 PCB Editor manual](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html) (relevant sections only) | Machine-checkable constraint types | 8 |
| [TI SCAA082A](https://www.ti.com/lit/an/scaa082a/scaa082a.pdf), [NXP AN12298](https://www.nxp.com/docs/en/application-note/AN12298.pdf), [ST AN2867](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf), [ST AN4488](https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf), other TI notes and four placement papers | Return paths, crosstalk, oscillators, placement objectives | 68 combined |

Per-source counts are in [stats.json](dataset/stats.json).

**Not obtained:** Analog Devices tutorials (the site timed out), Intel application notes (links dead) and Micron notes. These vendors are therefore not represented.

### 2.2 Textbooks and paywalled standards

**I did not read any of the five textbooks you named, or any IPC or JEDEC standard.** No legal open copy was found. The scores below are my judgement from titles, publisher contents pages and abstracts. Use them as a purchase priority, not a content review. All 35 entries are in [bibliography_books_standards.json](dataset/bibliography_books_standards.json).

| Score | Title | Why it matters for automation |
|---|---|---|
| 5 | Bogatin, *Signal and Power Integrity – Simplified* (3rd ed., 2018) | Directly about board-level signal and power integrity |
| 5 | Johnson & Graham, *High-Speed Digital Design* (1993) | Contents track layout tasks closely; its speeds are dated |
| 5 | Ott, *Electromagnetic Compatibility Engineering* (2009) | Dedicated layout, stackup and mixed-signal coverage |
| 5 | Smith & Bogatin, *Principles of Power Integrity for PDN Design* (2017) | Every listed chapter bears on power-network decisions |
| 5 | Archambeault, *PCB Design for Real-World EMI Control* (2002) | The most PCB-specific EMI title found |
| 4 | Ritchey, *Right the First Time* (Vol. 1, 2003) | Stackup and fabrication practice. Sold by the author at $25 a volume, not free |
| 4 | Paul, *Introduction to EMC* (3rd ed., 2022) | Quantitative EMC, broader than layout |
| 4 | Hall & Heck; Johnson & Graham, *Signal Propagation*; Paul, *Inductance*; Wadell; Coombs | Channel models, inductance, formula collections, process |
| 3 | Pozar; Swaminathan & Engin; Paul, *Multiconductor Lines*; Ruehli et al., *PEEC*; Novak & Miller | Solver and model building |
| 2 | Miano & Maffucci, *Transmission Lines and Lumped Circuits* (2001) | Theory of line models; no layout chapter in its contents. Useful for model reduction |

**Standards to buy first:** IPC-2221C (December 2023, supersedes B), IPC-2152 (current capacity) and IEC 60664-1 (insulation distances).

## 3. Principle database (deliverables 2, 3 and 5)

**Contents:** 304 distinct principles, merged from 357 raw records. Each uses your exact schema, in [principles.json](dataset/principles.json). Extra fields (RL role, representation, cost tier, who wrote the formula, variant sources) are in [annotations.json](dataset/annotations.json), keyed by `id`.

**Taxonomy and counts**

| Branch | Categories |
|---|---|
| Geometry and connectivity | component placement 34, trace routing 18, via geometry 25, layer stackup 19 |
| Signal behaviour | transmission lines 6, impedance control 12, signal integrity 10, crosstalk 10, differential pairs 16, timing 12 |
| Return current and emission | grounding and return paths 17, EMC 17 |
| Power | power integrity 10, decoupling 20, parasitics 12 |
| Heat | thermal 26 |
| Build and survive | manufacturing and assembly 25, mechanical 6, reliability 9 |
| Cost | **0** |

No source gave a standalone cost principle, so I left that category empty. Cost appears only as a consequence of 25 other principles. Fabricator price data would be the right source.

**What kind of knowledge it is**

| Type | Count |
|---|---|
| Empirical heuristic | 122 |
| Engineering approximation | 76 |
| Manufacturing requirement | 58 |
| Device-specific | 29 |
| Fundamental physical | 19 |

Only 6% is physics in the strict sense. A system that treats the whole set as physical law would be wrong most of the time.

### 3.1 Extraction accuracy

Every record was first tied to a short text match on its cited page, and all 304 passed. Separate auditor agents, which had not done the extraction, then compared every record with its page.

| Audit result | Records | Share |
|---|---|---|
| No demonstrable error | 226 | 74% |
| Minor error | 58 | 19% |
| Major error (a tool would enforce something the source does not say) | 20 | 6.6% |

All 78 were corrected; each change and reason is in [audit_log.json](dataset/audit_log.json). The corrections were not audited a second time, and no human expert has reviewed the set.

**A correct citation does not mean a correct rule.** The 20 major errors all had valid page citations. Most fell into three patterns:

- **An example became a limit.** One result of 65 fF was recorded as a ceiling (AMD-045).
- **One option became mandatory.** One of three permitted insulation methods was made the only one (ECSS-056).
- **Scope was lost.** A clock-matching rule for two interfaces was applied to a third (MIX-024).

### 3.2 Errors in the sources themselves

| Source | Problem | How it was caught |
|---|---|---|
| AN2536, impedance equations | Prints "log" where only the natural log reproduces its own example: 49.8 Ω, against 21.6 Ω with base 10 **[V]** | Re-running the worked example |
| SLYP173 against AN-905 | Same stripline coupling coefficient printed as 0.347 and 0.374 | Comparing sources |
| SLYP173 | Plane capacitance of 0.5 pF/cm² is about 10 times off its own formula | Unit check |
| SLVA959B, Eq. 4 | Thermal-via figure uses diameters as radii | Recalculation |
| AN2536 | Capacitor ESR limit printed as 400 mΩ in one section and 400 Ω in another **[R]** | Internal consistency |

An extraction pipeline therefore needs numerical checks as well as language understanding.

## 4. Mathematical formulation catalogue (deliverable 4)

The full table is in [formula_catalogue.md](docs/formula_catalogue.md). Each row states who wrote the maths:

| Origin | Count | Use |
|---|---|---|
| Equation printed in the source | 63 | Usable within its stated range |
| Rule stated in words, inequality written here | 181 | Threshold is from the source; the form is ours |
| **Proposed proxy** | 60 | Measurable stand-in for qualitative advice; **not validated** |

225 were classed as differentiable and 293 as incrementally evaluable at extraction. Both are classifications from the form of the expression, not benchmarks. "Differentiable" ignores kinks and discrete layer changes.

**Core equations**

| Quantity | Expression | Validity | ID |
|---|---|---|---|
| Microstrip impedance | `Z0 = 60/sqrt(0.475*er+0.67) * ln(4h/(0.67(0.8w+t)))` | `w <= 2h`, about 3% error per source | TL-001 |
| Edge-coupled differential impedance | `Zdiff = 2*Z0*(1-0.48*exp(-0.96*s/h))` | Uniform coupled microstrip | TL-004 |
| Loaded-line impedance | `Z0' = Z0/sqrt(CD*Z0/Td + 1)` | Evenly distributed small loads | TL-012 |
| Via inductance | `L = (h/5)(1+ln(4h/d))` nH, mm | Ignores the return via | EMC-048 |
| Return current density | `i(D) = I0/(pi*h) / (1+(D/h)^2)` | Solid plane, high frequency | EMC-050 |
| Target impedance | `Z = ripple*Vdd/I_transient` | Flat-target assumption | AMD-001 |
| Track ampacity | `I = k0*dT^k1*(c1*A)^(m0*dT^m1)` | Vacuum; corrections for outer layers | ECSS-027 |
| Board thermal network | `G*T = P` | Lumped cells | TH-013 |

Thirteen automated tests cover these formulas and the dataset's completeness, including worked examples printed in the sources; all pass.

**Accuracy warning.** One comparison found that the IPC-2141 microstrip formula deviates by up to 44% over a wide range of `w/h`, but by under 2.1% near 50 Ω ([Microstrip formulas comparison](https://f4inx.github.io/posts/microstrip-formulas-comparison.html), a blog) **[R]**. An optimizer moves away from the range where a formula was tested, so validity ranges must be enforced as constraints.

**Where no reliable formula exists.** Radiated emission, plane-split effects and "keep noisy parts away" depend on full 3D current paths and attached cables. The dataset uses labelled proxies such as loop area and uncovered trace length.

## 5. Representing the board (section 5 of the brief)

| Representation | Principles (primary) | Best for | Minimum information |
|---|---|---|---|
| Continuous geometry | 98 | Widths, gaps, pads, impedance | Shapes, stackup, material constants |
| Geometric graph | 53 | Proximity, spacing, loops | Positions, net classes |
| Layered graph | 53 | Vias, planes, layer changes | Layer order, plane nets, via spans |
| Netlist graph | 45 | Topology, termination, counts | Connectivity, pin roles |
| Circuit matrix | 27 | Impedance networks, heat | Element values, frequency range, power |
| Heterogeneous graph | 15 | Rules mixing parts, nets and regions | Typed nodes and edges |
| Occupancy grid | 6 | Density, legality masks | Outlines, keep-outs |
| Hybrid / field | 7 | Fields, resonances | Full 3D geometry and materials |

**Proposed core [P]:** exact geometry as the source of truth, with a typed graph (component, pin, net, segment, via, plane region) derived from it for learning. Circuit matrices are attached per physics domain, and grids are used only for masks. The most common missing inputs are pin roles, edge rates, currents and stackup, which KiCad files often do not carry.

## 6. Evaluation cost and numerical methods (deliverable 6, section 7 of the brief)

| Tier | Meaning | Principles |
|---|---|---|
| T0 | Constant-time closed form | 130 |
| T1 | Local geometry query | 142 |
| T2 | Whole-graph or whole-board pass | 20 |
| T3 | 2D field or sparse linear solve | 10 |
| T4 | 3D field, airflow or transient simulation | 2 |

So 89% can be checked after every edit. The full list is in [cost_and_rl_roles.md](docs/cost_and_rl_roles.md). Cheap does not mean accurate: the few T3 and T4 checks cover effects that the cheap ones only approximate.

### 6.1 Measured on the decoupling problem [M]

Test model: a 49 × 40 mm power–ground plane pair, 24 frequencies from 0.1 to 100 MHz, single CPU thread.

| Technique | Cost | Error | Reading |
|---|---|---|---|
| Full sparse solve per layout | 164 ms | Reference | |
| Low-rank (Woodbury) update | 0.05 ms, after 0.70 s of tabulation | 4e-13 | About 3,300 times faster per layout; pays off after about 5 layouts |
| Krylov reduction, order 24 (from 5,959) | 0.5 ms sweep, 13 ms build | 0.5% | Full sweep takes 374 ms |
| Krylov reduction, order 48 | 1.3 ms sweep, 17 ms build | 2e-7 | Needs a structure-preserving basis; my unsplit version failed at odd orders |
| Gradient by automatic differentiation | 5 ms for 8 sensitivities | 3e-9 against finite differences | Exact for continuous parameters |

**How well do cheap models rank layouts?** Spearman correlation with the accurate model, one board, 500 layouts per set:

| Cheap model | Random layouts | Layouts already near the pins |
|---|---|---|
| Coarse mesh (one ninth of the cells) | 0.996 | 0.97 |
| Sum of log-distances to nearest pin | 0.83 | **0.47** |

The distance rule separates bad from good but is poor at choosing among good layouts, which is where an optimizer spends its time.

### 6.2 Technique by technique

| Technique | Mathematics | Suitable PCB problems | Main limitation |
|---|---|---|---|
| Closed forms | Fitted or conformal expressions | Impedance, delay, via and trace parasitics | Fail outside the fitted range |
| Incremental low-rank update | `(A+UVᵀ)⁻¹` by the Woodbury identity | Adding or moving capacitors, vias, shunts, heat sources | Changing plane shape is not low rank |
| Sparse direct solve | LU or Cholesky with reuse | Planes, thermal grids, IR drop | Factor again when topology changes |
| Projection model reduction | `Vᵀ(A+sE)V` with a Krylov basis | Frequency sweeps, transient power delivery | Fixed geometry; many ports reduce the gain |
| Parametric reduction | Basis valid over a parameter range | Stackup and geometry sweeps | Large moves leave the trained range |
| Adjoint sensitivity | One extra solve gives all gradients | Width, position and value tuning | Discrete choices need relaxation |
| Differentiable placement | Smoothed wirelength, density, crossings | Global placement | Published PCB versions omit electrical physics |
| Multi-fidelity | Cheap filter, accurate check | Any expensive objective | Cheap ranking can fail near the optimum (6.1) |
| Learned surrogates | Regression on solver data | Fixed-family impedance or crosstalk | Costly labels; poor outside the training range |

**Published reference points**

- **Structured model reduction** of power networks gave 50 to 200 times faster transient simulation with errors of about 5 to 10 mV ([Carlucci et al., 2024](https://iris.polito.it/bitstream/11583/2985818/1/jnl-2024-access-apis-IEEE.pdf)) **[R]**.
- **A neural impedance predictor** ran in about 0.1 s against 10 to 30 s for its boundary-element reference. It needed 1.3 million samples, about a week to generate ([Zhang et al., 2021](https://arxiv.org/pdf/2106.10693)) **[R]**.
- **Parametric reduction for PEEC models** can preserve stability and passivity across a design range ([IBM Research abstract](https://research.ibm.com/publications/physics-based-passivity-preserving-parameterized-model-order-reduction-for-peec-circuit-analysis)) **[R]**.
- **The same tabulate-then-attach idea** is already used for decoupling optimization ([Zhang et al., IEEE TMTT 2023](https://par.nsf.gov/servlets/purl/10465812)) **[R]**. Low-rank updating is therefore not new in itself.

## 7. Dependencies between design choices and consequences (deliverable 7)

[dependency_graph.json](dataset/dependency_graph.json) holds 355 nodes and 1,288 edges: design variable → principle → physical consequence, plus input and conflict links.

![Number of principles linking each design variable to each physical consequence](docs/dependency_matrix.png)

The graph shows which variables are pulled both ways:

| Variable | Principles pushing up | Principles pushing down |
|---|---|---|
| Via count | 21 | 23 |
| Copper area | 21 | 12 |
| Component distance | 12 | 41 |
| Dielectric height | 7 | 14 |
| Trace width | 23 | 8 |
| Trace length | 2 | 58 |

Via count is the most contested. A fixed via penalty, common in routing rewards, takes one side of a genuine trade-off.

## 8. Conflicts (section 8 of the brief)

The 44 reviewed conflicts are in [conflicts.md](docs/conflicts.md). They need three different treatments **[P]**:

| Kind | Example | Representation |
|---|---|---|
| **Real trade-off** | Small switch node for EMI against copper for heat | Pareto front, or minimize one with a limit on the other |
| **Different scope** | Large antipads on signal vias, tight clearance on ESD ground vias | Condition the rule on net class; no trade-off remains |
| **Sources disagree** | Crosstalk spacing of 2–3W, 4W, 5W or 3H | Keep each with its scope and test against a field solver |

Your six examples:

| Conflict | Formulation |
|---|---|
| Short routes against crosstalk | `min (L, sum X_ij)`, with clearance as a hard limit |
| Wide traces against density | Minimum width from current and loss; density as the objective |
| Few vias against short return paths | Exempt stitching vias from the via penalty; limit signal vias per net |
| Small board against heat | `min area` subject to junction temperature limit |
| Cost against signal integrity | Discrete stackup options; one Pareto front per option |
| Proximity against interference | Hard limits for loops; separation only for listed noisy–sensitive pairs |

**Some common rules are themselves disputed.** One EMC reference argues that splitting ground planes is almost always counterproductive, that the 20-H rule is a legend, and that chamfered corners generally give no advantage ([LearnEMC](https://learnemc.com/some-of-the-worst-emc-design-guidelines)) **[R]**. TI's measurements in SLYT614 also give rounded corners low priority (EMC-027). Another study limits the benefit of nearby capacitors to certain spacings and plane thicknesses ([abstract only](https://scholarsmine.mst.edu/faculty_work/1672/)) **[R]**.

## 9. Extraction pipeline architecture (deliverable 8)

Stages 1 to 7 were run in this project with language-model agents and the scripts in `tools/`. Stage 8 is proposed.

| Stage | Input → output | Check that must pass |
|---|---|---|
| 1. Acquire | Legal open documents → page-indexed text and images | Source, revision and access status recorded |
| 2. Extract | Pages → candidate records in the schema | Schema validation; every threshold carries its scope |
| 3. Anchor | Record → matched phrase on the cited page | Phrase found automatically (304 of 304) |
| 4. Recompute | Equations → source's own worked examples | Number reproduced; units consistent |
| 5. Merge | 357 raw → 304 distinct | Variants kept as linked sources, not averaged |
| 6. Adversarial audit | Record + page → error verdict | Auditor did not write the record |
| 7. Compile | Suitable rules → KiCad custom rules | Fires on a violating board, silent on a good one, canary rule proves the file loaded |
| 8. Expert review **[P]** | Audited records → accepted, scoped, rejected | Engineer sign-off, logged |

**The canary matters.** While testing stage 7, KiCad silently ignored an entire rules file because one angle was written `135deg` instead of `135`. The check then reported no violations, which looked like success. The seven compiled rules ([example file](docs/usb3_example.kicad_dru)) now all fire on a bad board and give no false alarms on a good one **[M]**.

## 10. RL environment architecture (deliverable 9)

### 10.1 Structure [P]

```
Planner        stackup, regions, net classes, rule selection by scope     (LLM or search)
   |
Placement      component → position, side, rotation                       (graph policy)
   |
Routing        segment, via, layer                                        (router or RL)
   |
Rule engine    masks | hard checks | dense terms     from principles.json, each edit
   |
Physics ladder closed form → low-rank update → sparse or reduced model → full-wave
   |
Sign-off       KiCad DRC + independent solver; never used as a training signal
```

- **State:** typed graph, local raster for masks, stackup, active rules with their scope, remaining budget.
- **Action:** place, move, route or add a via; the mask comes from hard geometric rules.
- **Reward:** true objective at the end, potential-based shaping on the way, and separate cost signals for limits.
- **Transition:** exact geometry update plus incremental physics update.

### 10.2 Role of each principle

| Primary role | Count | Use |
|---|---|---|
| Feasibility constraint | 100 | Hard limit; reject or repair |
| Dense reward | 92 | Shaping only, not the final objective |
| Verification criterion | 36 | Checked at sign-off |
| Planning heuristic | 31 | Ordering and initialization |
| Action mask | 26 | Remove illegal moves |
| Observation feature | 15 | Shown to the policy |
| Terminal reward | 4 | Complete-board physics |
| Supervision for a learned model | 0 (secondary role for 7) | Labels should come from solvers, not from rules of thumb |

Roles are assigned per principle by judgement, not by experiment.

### 10.3 Learning methods

| Method | Good fit | Caution |
|---|---|---|
| Action masking | Hard geometric rules | The practice has a published theoretical justification ([Huang & Ontañón](https://arxiv.org/abs/2006.14171)) **[R]**; a wrong mask hides good designs |
| Potential-based shaping | Heuristics | Leaves the optimal policy unchanged ([Ng, Harada & Russell](https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf)) **[R]**, but does not promise faster learning (section 13) |
| Constrained RL | Temperature, impedance and emission limits | Holds on average, so a final hard check is still needed |
| Hierarchical RL | Plan, place, route | Early errors carry forward |
| Graph networks | Boards of different sizes | Need geometry on the edges, not only connectivity |
| LLM agents | Choosing rules, reading datasheets, repair | Should propose, with tools deciding |
| Multi-objective RL | Real trade-offs (section 8) | Fixed weights hide the choice made |

### 10.4 How it can go wrong

| Failure | Mechanism | Defence |
|---|---|---|
| Proxy exploited | Distance score improves while one supply pin is left unserved | Judge on physics; use the proxy only as shaping |
| Solver exploited | Optimizer finds layouts that the numerical error favours | Convergence tests before training; second solver |
| Rule used out of scope | USB limit applied to a slow net | Scope is a precondition in code |
| Penalty paid | A violation is cheaper than fixing it | Hard mask or rejection |
| Silent checker | Rules file fails to load, so everything passes | Canary violation in every run |
| Formula range left | Optimizer moves to where the fit is wrong | Enforce validity limits |

I hit the second and fifth of these while building this project; the experiment demonstrates the first.

## 11. Existing research and gaps (deliverable 10)

### 11.1 What has been done

**Placement and routing**

- [PCBWorld](https://arxiv.org/abs/2607.05915) is an RL environment built on KiCad with 38 design-rule checks. Its best-of-5 clean-pass rate against Freerouting was 0.86 vs 0.80 on small boards, 0.44 vs 0.76 on medium and 0.02 vs 0.48 on large **[R]**.
- [PCBRouteAgent](https://arxiv.org/abs/2611.08175) reports clean passes of 100, 94.9, 100 and 40% on four board sets. In one USB case it connected the two halves of a pair independently, so a clean check did not mean a good layout **[R]**.
- [NS-Place](https://arxiv.org/abs/2210.14259) reports up to 25% shorter routed wirelength and 79% fewer rule violations. [Cypress](https://www.csl.cornell.edu/~zhiruz/pdfs/cypress-ispd2025.pdf) reports GPU speedups up to 492 times, with no thermal or field terms **[R]**.
- [Component-centric RL](https://arxiv.org/abs/2602.23540) was tested on nine boards; some overlaps remained even with an overlap reward **[R]**.

**Power-network optimization with RL**

- [Zhang et al.](https://par.nsf.gov/servlets/purl/10465812) needed 26 to 28 capacitors against 33 for a full search, training per design **[R]**. Transformer-based follow-ups include [DevFormer](https://arxiv.org/abs/2205.13225).

**Language models and documents**

- [PCBSchemaGen](https://arxiv.org/abs/2602.00510) derives constraints from datasheets, for schematics only **[R]**.
- [HWE-Bench](https://arxiv.org/abs/2603.18102) converts 2,914 datasheets to structured data for 300 board-level schematic tasks; the best model passed 8.15% of them **[R]**.
- [Qiao & Dick](https://arxiv.org/abs/2610.12762) build hardware knowledge graphs with 98.8% faithfulness, against 76.1% for one-shot extraction **[R]**.
- [DRC-Coder](https://arxiv.org/abs/2412.05311) generates design-rule checks for chips, not boards **[R]**.

### 11.2 Gaps

| Gap | Evidence | Confidence |
|---|---|---|
| No open, audited, scoped set of PCB layout rules | Two targeted searches found none | Medium: absence from limited searches |
| Learned routers optimize connection and geometry, not electrical quality | PCBWorld, PCBRouteAgent, Cypress | High for those papers |
| Little evidence on whether encoded knowledge helps learning | No controlled ablation found | Medium |
| Document benchmarks score text, not whether a rule is right when executed | Papers above | Medium |
| No shared benchmark with electrical ground truth | None found | Medium |

### 11.3 Is this a novel contribution?

**Extraction alone: weakly.** Turning documents into constraints with language models already exists for schematics, chip rules and hardware knowledge graphs.

**A defensible contribution would combine four things:**

1. A layout-specific, scope-aware, executable rule set.
2. A measured extraction error rate, including execution tests.
3. Controlled evidence of when the knowledge helps or hurts optimization.
4. Findings about unreliable sources, such as the misprints in section 3.2.

The third carries the most scientific weight, and it could turn out negative. Coverage matters too: without IPC-2221C, IPC-2152 and the main textbooks, a claim to have captured "engineering literature" would not survive review.

## 12. Five testable hypotheses (deliverable 11) [P]

| # | Hypothesis | Test | Rejected if |
|---|---|---|---|
| H1 | Hard rules help more as masks than as penalties | Same rules as mask or penalty, equal solver budget, at least 3 tasks | The 95% interval of the difference includes zero on most tasks |
| H2 | A shaping term helps only if it ranks *near-optimal* layouts well | Vary the shaping model's near-optimum rank correlation and measure learning speed | No monotonic link between correlation and speed |
| H3 | Execution tests catch extraction errors that citation checks miss | Seed known errors; compare detection by citation, audit, recomputation and test boards | Execution adds under 5 percentage points of recall |
| H4 | Scope-conditioned rules beat the same rules applied everywhere | Mixed-interface boards, scoped against unscoped rules | No difference in false violations or final quality |
| H5 | Amortized RL beats per-board search only beyond a measurable number of boards | Count all solver calls, including training, over growing board sets | Search stays cheaper at every size, or RL wins from the first board |

The experiment below gives early support for H1 and is consistent with H2 on a single task. It does not settle either.

## 13. Minimal experiment (deliverable 12) [M]

### 13.1 Problem

Place 8 decoupling capacitors on 224 candidate sites so that the impedance at four supply pins of one IC stays under a target. The problem is small, has a clear physical objective, and allows an exact fast evaluation.

| Item | Setting |
|---|---|
| Boards | Random IC position, supply pins, blocked areas and regulator corner; 96 for training, 40 different ones for testing |
| Score | Mean exceedance of the target, in octaves, over pins and frequencies. **Lower is better; 0 means the target is met everywhere** |
| Target | 30 mΩ up to 5 MHz, then rising with frequency; fixed before any RL run |
| Learning | PPO, 16,000 episodes, 5 seeds per arm, same network and settings |
| Assumed values | Capacitor parasitics, regulator model and target. They are typical values chosen by me, not datasheet data |

| Arm | What it adds |
|---|---|
| Standard RL | Final physics score, penalty for illegal moves |
| + mask | Illegal moves removed |
| + mask + knowledge | Shaping from a distance rule |
| + mask + physics | Shaping from the coarse plane model |
| + mask, rule only | Distance rule as the *only* reward (a test of proxy exploitation) |

### 13.2 Results on 40 unseen boards

![Training curves and held-out comparison](experiment/results/experiment.png)

| Method | Mean score | 95% interval | Accurate solves per new board |
|---|---|---|---|
| Simulated annealing | **0.0983** | 0.093–0.103 | 4,096 |
| RL + mask, best of 64 | **0.0988** | 0.094–0.104 | 64 |
| RL + physics, best of 64 | 0.0990 | 0.094–0.104 | 64 |
| Annealing on the coarse model | 0.1008 | 0.096–0.105 | 0 (4,096 coarse) |
| Knowledge-informed RL, best of 64 | 0.1021 | 0.097–0.107 | 64 |
| Greedy search | 0.1025 | 0.098–0.107 | 1,276 |
| Balanced nearest-pin rule | 0.1028 | 0.097–0.108 | **0** |
| RL + mask, single shot | 0.1033 | 0.099–0.108 | 0 |
| RL + physics, single shot | 0.1043 | 0.099–0.109 | 0 |
| Standard RL, single shot | 0.1072 | 0.102–0.113 | 0 |
| Knowledge-informed RL, single shot | 0.1098 | 0.105–0.115 | 0 |
| Plain nearest-pin rule | 0.1161 | 0.109–0.124 | 0 |
| RL on the rule only | 0.1165 | 0.110–0.123 | 0 |
| Annealing, small budget | 0.1564 | 0.152–0.161 | 64 |
| Random | 0.2441 | 0.240–0.249 | 0 |

RL also used 16,000 accurate solves in training, except the rule-only arm. The intervals above mostly reflect board-to-board variation, so compare methods with the paired differences:

| Comparison (single shot unless stated) | Difference | 95% interval | Reading |
|---|---|---|---|
| Mask − standard | −0.0039 | −0.0068 to −0.0019 | Mask helps |
| Knowledge − mask | +0.0066 | +0.0042 to +0.0092 | Distance shaping hurts |
| Physics − mask | +0.0010 | −0.0009 to +0.0030 | No clear difference |
| Physics − knowledge | −0.0056 | −0.0085 to −0.0030 | Better physics shapes better |
| Rule-only − mask | +0.0133 | +0.0100 to +0.0167 | Optimizing the proxy hurts |
| Mask − balanced rule | +0.0005 | −0.0013 to +0.0022 | No clear difference |
| Mask best of 64 − rule plus 64-step annealing | −0.0037 | −0.0050 to −0.0023 | RL is better at equal per-board budget |

These intervals resample boards and seeds. They are not adjusted for multiple comparisons.

### 13.3 What this shows

1. **A good rule is a strong baseline.** Serving the four pins in turn, with no solver, matched single-shot RL. A paper that omits this baseline would overstate its method.
2. **How the rule is written matters.** Serving pins in turn scored 0.103; choosing the globally nearest sites scored 0.116. Both encode "place capacitors close".
3. **Shaping did not speed learning up here.** Masked RL reached a training score of 0.12 after about 4,000 episodes, physics shaping after 7,800 and knowledge shaping after 12,900. Shaping keeps the optimal policy in theory, and its authors report large speedups for suitable potentials, but this one did not suit the task. One possible cause is the large correction the method applies at the last step; I did not test that.
4. **RL pays off through reuse.** Best-of-64 RL matched annealing with 64 times fewer solves per board. Counting its training solves, it overtakes after about 4 boards from the same family.
5. **A cheap converged model may be enough.** Annealing on the coarse mesh came within 0.003 of the best result with no accurate solves.

### 13.4 The solver error that nearly became a result

A point connection on a plane mesh has an impedance that grows without limit as cells shrink. My first model missed this.

| Check | First model | Corrected model |
|---|---|---|
| Score of the same layouts, finer mesh against training mesh | Up 31 to 79%, depending on method | Changes by under 0.001 |
| Order of methods | Changed with the mesh | Same apart from one near-tie |
| Heavy search on the coarse model (scored on the corrected model) | **0.175**, far worse than the 0.103 rule | 0.101 |

In the third row, the harder search exploited numerical error rather than physics. The fix gives each connection its real via radius (the equivalent-radius method known from reservoir simulation, due to Peaceman). A convergence test now guards against it. The first run's results are kept in `experiment/results/superseded_uncorrected_ports/` and are not used for any conclusion.

### 13.5 Capacitor count against performance

| Capacitors | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Balanced rule | 0.900 | 0.519 | 0.346 | 0.233 | 0.183 | 0.158 | 0.131 | 0.103 |
| Greedy search | 0.868 | 0.500 | 0.331 | 0.234 | 0.176 | 0.143 | 0.117 | 0.103 |

This is the cost-against-power-integrity conflict as a curve. The capacitor order was fixed, so it is an achievable trade-off and not a proven Pareto front. No method met the target fully with 8 parts.

### 13.6 Independent checks

| Check | Result | What it does not show |
|---|---|---|
| ngspice on the same network, 3 layouts, 6 frequencies | Largest relative difference 4e-7 | Confirms the algebra, not the plane model |
| Mesh refinement to 9 times more cells per area | Mean score change 0.001 | Nothing about effects left out of the model |
| KiCad design-rule check, 18 layouts | No placement violations; a deliberately bad board was flagged | Boards are unrouted, so 18 open connections each are expected, plus 2 isolated-copper notices for the unconnected planes |
| Automated tests | 24 of 24 pass | |

**Not modelled:** fringing fields, coupling between vias, planes with cutouts, real part tolerances and voltage-dependent capacitance. There was no full-wave simulation and no hardware measurement. Network settings were not tuned separately for each arm.

## 14. Limitations

- **Coverage:** 27 open sources, heavy on TI (vendor notes), AMD and one European space standard. No Analog Devices, Intel, Micron, IPC or JEDEC text.
- **Cost knowledge:** no standalone principles.
- **Extraction:** auditors were language-model agents, and corrections were not re-audited. Some side remarks comparing sources were not checked.
- **Judgement calls:** RL roles, representations, cost tiers and book scores were assigned, not measured.
- **Literature review:** the automated three-vote verification covered 25 claims from a small set of sources. The rest was read once, and some papers only as abstracts.
- **Experiment:** one synthetic task. It cannot support claims about PCB design in general.

## 15. Recommended next steps

1. Obtain IPC-2221C, IPC-2152 and Bogatin, and run them through the same pipeline.
2. Have an engineer review the 100 principles used as hard constraints first, because an error there blocks valid designs.
3. Test H2 on this setup: replace the distance potential with one that serves every pin, and vary its quality.
4. Validate a few layouts with a full-wave solver before adding routing.
