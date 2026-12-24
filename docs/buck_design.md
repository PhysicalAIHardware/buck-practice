# Buck converter place-and-route: design

24 December 2026. Approved direction: start with buck converters; make the process visible.

**Goal.** Given a buck converter board whose parts start in random positions, a policy places them, an algorithm routes them, and a validator says whether the board is legal, works, and is efficient.

**Not in version 1.** Other circuits, policy-drawn traces, control-loop stability, radiated-emission limits, hardware tests.

## Approaches considered
| Approach | Decision |
|---|---|
| Policy places and sets routing widths and order; algorithm draws traces | **Chosen**: short episodes, keeps the decisions that matter |
| Policy draws every trace | Later: episodes far longer |
| Policy improves a rule-made board | Kept as a fallback |

## Circuit
12 V to 3.3 V, 1.5 to 2.5 A, 500 kHz, 14 parts (12 movable, 2 fixed connectors), two-layer board with ground on the bottom. The controller is a **generic** part with assumed values, not a real product. Board size, connector positions and load change between boards.

## Reward
Ordered gates, locked in `buck/reward_lock.json` before training. A later gate counts only if every earlier one is cleared.

| Gate | Points when fully cleared |
|---|---|
| 1. Parts placed legally | 0.1 |
| 2. Every connection made | 0.2 |
| 3. Works electrically (voltage, wobble, spikes, heat, sensing noise, current) | 0.2 |
| 4. Efficiency, only for boards that clear 1 to 3 | up to 0.5 |

There are no points for "nearly", and no points for following a rule of thumb. The score is given once, on the finished board. Where each of the 304 design principles is used: [buck_principles.md](buck_principles.md).

## Validator
1. Legal: every net connected, clearances kept. KiCad is the reference checker.
2. Works: resistance, inductance and capacitance extracted from the layout go into a switching simulation; a heat model gives temperature.
3. Independent verifier (user requirement: the training score must not be its own final judge). A separate program that reads only the finished `.kicad_pcb` file. KiCad judges manufacturability, an outside field solver extracts the layout's electrical behaviour, and ngspice simulates it. Pass limits are locked before training, its results never feed the reward, and the user can run it without an AI assistant. The outside field solver is FastHenry, built inside this project. The code that converts the KiCad copper into FastHenry's input, and the circuit around it, was written by an AI assistant, so an engineer's review or a built board is still the only full proof.

**Gate before training:** the validator must rank known good layouts above known bad ones, and agree with the independent solvers.

## Episode limit
12 placements (one per movable part) plus 4 routing choices, then the router runs. No open-ended rearranging. A finished board takes about 0.1 to 0.3 s to route and score; the router makes at most 4 attempts. The policy starts by imitating a rule-based designer, then improves by reinforcement learning.

## Success test
On unseen boards, compare with a rule-based layout, simulated annealing at equal evaluations, and random placement.

## Where this is going (user's end goal)
Someone types "12 V in, 3.3 V out, 2 A" and gets a placed, routed and independently checked board: the KiCad file, a pass/fail report from the outside tools, and the efficiency figures. Then a website around that. Neither is part of version 1.

## Against reward hacking (user requirement)
1. Gates in fixed order: placed legally, fully connected, works electrically. Efficiency counts only after all three.
2. Milestones only for gates fully cleared. No credit for "nearly".
3. Efficiency figures are always recorded separately; their weights are locked in `buck/reward_lock.json` before training.
4. Final grading runs in a separate process that imports nothing from the training code, on boards and operating conditions the policy never sees.
5. Voltages and heat are continuous, so agreement is judged with margins, not bit for bit.

## What the outside tools corrected (24 December 2026, before training)
The training simulator first treated the ground layer as perfect and predicted about 5 mV of output wobble where FastHenry and ngspice found up to 150 mV. The simulator now models the real ground layer, including its edges and cuts. On 12 boards the two rank wobble in the same order, with a median ratio of 0.91. The share of rule-based boards that work dropped from 62% to about 27%. The final limits did not change; the training limits for wobble (28 mV) and spikes (21.3 V) are stricter than the final ones (33 mV and 22 V).

## First exam result (24 December 2026)
30 secret boards drawn after training, graded by KiCad, FastHenry and ngspice at three operating conditions. Report: `verify/exams/20261224-015045/report.json`.

| Method | Works |
|---|---|
| Random placement | 0/30 (4 could not be graded, counted as not working) |
| Rule-based designer | 13/30 |
| Simulated annealing, 64 tries | 18/30 |
| Policy, one try | 26/30 |
| Policy, best of 64 | 27/30 |

One-try policy against search: 9 boards only the policy solved, 1 only the search solved (two-sided p = 0.02). The search moved parts but could not change routing options, which the policy could. 24 of the 30 one-try boards also pass the training score's own heat, noise and current checks, which the exam does not cover. On these boards the outside wobble figure is typically 0.77 of the training score's (rank correlation 0.85).

## Version 2: any request in range (24 December 2026)
Requests cover 9 to 15 V in, 2.5 to 5 V out and 1 to 2.5 A. The policy continued from the saved version 1 policy for 20,480 boards.

**Stricter grading.** The outside wobble figure depends on how finely the copper is divided in FastHenry: one board read 38, 12 and 39 mV at three settings. Every board is now graded at three settings (1.0, 0.8 and 0.6 mm) and the worst counts. This was locked before version 2 training. The first exam above used one setting, so its results may be too generous.

**Exam:** 30 secret requests. Report: `verify/exams/20261224-024535/report.json`.

| Method | Works |
|---|---|
| Rule-based designer | 16/30 |
| Simulated annealing, 64 tries, routing options included | 19/30 (1 without a verdict, counted as not working) |
| Policy, one try | 27/30 |
| Policy, best of 64 | 27/30 |

One-try policy against search: 8 boards only the policy solved, 0 only the search solved (two-sided p = 0.008). All three policy failures were output wobble.

## First exam regraded (24 December 2026)
The same first-exam boards, graded at three FastHenry settings with the worst counting. Random placement and the policy's best of 64 were not regraded. Data: `verify/exams/20261224-015045/regrade_three_meshes.json`.

| Method | One setting | Three settings |
|---|---|---|
| Rule-based designer | 13/30 | 7/30 (1 without a verdict, counted as not working) |
| Simulated annealing, 64 tries | 18/30 | 12/30 |
| Policy, one try | 26/30 | 25/30 |

One-try policy against search: 14 boards only the policy solved, 1 only the search solved (two-sided p = 0.001). The board the policy lost reached 41.5 mV at the finest setting, against a 33 mV limit.

The version 2 check that the resistors set the asked voltage within 0.5% is recorded but not counted here: version 1's resistors give 3.328 V, 0.85% high. The verifier also gave up on a board when FastHenry returned an empty answer at one setting, instead of using the other two. That is fixed, and the three boards affected across both exams were graded again. No total changed.
