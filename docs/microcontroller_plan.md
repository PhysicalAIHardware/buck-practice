# Microcontroller board: plan

24 December 2026. **Status: for your approval. Nothing here is built.** Work starts after the buck converter's stricter outside exam has finished.

## Goal
A policy that places the parts of a small microcontroller board, a router that connects them, and outside tools that say whether the board works. The policy must accept **any parts list**, not one fixed circuit, because that is what later boards need.

**Not in this version:** Wi-Fi or Bluetooth, batteries, more than one chip of this size, 4-layer boards, writing the chip's software, and ordering a board.

## The first board
A general-purpose board: plug in USB, program the chip, use its pins.

| Block | Parts |
|---|---|
| Chip | STM32F103C8 (48 pins, 0.5 mm apart) |
| Power | USB 5 V to 3.3 V regulator with its capacitors |
| Chip power | One small capacitor per power pin, plus one larger one |
| Clock | Crystal and two capacitors |
| USB | USB-C connector, two series resistors, protection chip |
| The rest | Reset button, programming connector, LED, pin headers |

That is about 25 to 30 parts and 30 to 40 connections; the exact list is fixed in stage 1. I chose this chip because its symbol and footprint ship with KiCad, and its maker's clock and power layout guides cover this chip family.

**Practice boards vary** in size, connector positions, which optional blocks are present, number of pin headers and power draw.

## What "works" means
Ordered gates as before: no credit for a later gate until every earlier one passes. The numbers are **proposals**. Each is checked against the chip's datasheet in stage 1, then locked before training.

| Gate | Proposed test | Outside tool | Basis |
|---|---|---|---|
| 1. Can be made | No KiCad errors, all parts and connections as agreed | KiCad | same as now |
| 2. Fully connected | Nothing missing | KiCad | same as now |
| 3a. Steady chip power | Voltage at every power pin stays within a set band when the chip suddenly draws more current | FastHenry + ngspice | AMD-001, MIX-021 |
| 3b. Clean clock | Stray capacitance small and balanced; clock start-up margin at least 5; no fast signal running beside the crystal | FastCap (new) | MIX-015, 016, 018 |
| 3c. USB data | The two lines match in length within 1.27 mm, no side branches, ground underneath, impedance within 81 to 99 ohm where the lines are long enough for it to matter | KiCad + FastCap + FastHenry | TL-027, 030, 051 |
| 3d. Not too hot | Regulator within its limit at full load | none yet, own model only | same gap as now |
| 4. Efficiency | Small, short tracks, few vias | not needed | same as now |

The codes refer to [our design principles](design_principles.md). USB on this chip runs at the slower 12 Mbit/s, so the impedance rule may prove too strict; stage 1 settles that.

**Still not covered:** radio interference, the chip's software, and real part tolerances.

## Approaches

| Option | Trade-off |
|---|---|
| Copy today's policy with a longer fixed parts list | Quickest, but useless for the next board |
| **A policy that reads each part's size, pins and connections (recommended)** | More work now; the same policy can then learn new boards |
| A language model places the parts | Flexible, but slow to practise with and hard to improve from a score |

The new policy still places one part at a time with illegal spots blocked. For each part it sees a picture of the board showing where that part's connections already are, plus a description of the part and what it connects to. About 30 placements per board, so episodes stay fixed in length.

## Main risks

| Risk | What I would do |
|---|---|
| **Routing.** The current router works on a 0.25 mm grid with 0.25 mm minimum tracks. This chip's pins are 0.5 mm apart, and there are far more connections. | Rebuild it with a finer grid. If it misses the stage 2 target, test an established open-source router instead. |
| **My score disagrees with the outside tools**, as it did twice on the buck converter. | Compare them before any training. Grade at several mesh sizes from day one. |
| **Practice is slower.** Finer routing and more checks per board. | Time it at stage 4 before choosing hardware. |
| **Two layers are too few** for some boards. | Report how often that is the cause. Four layers would be a separate decision. |

## Stages
Each stage has a test it must pass before the next one starts.

| # | Build | Must pass |
|---|---|---|
| 1 | Circuit, real footprints from KiCad, board generator, limits checked against datasheets and locked | KiCad accepts the parts and connections; you see and approve the final parts list |
| 2 | Finer router and a rule-based designer as the starting example | At least 90% of 100 rule-based boards fully connected, with no KiCad errors |
| 3 | Fast training score and the outside checks for power, clock and USB | Good boards score above deliberately spoiled ones; rankings agree with the outside tools (0.8 or better on 20 boards), with no badly failing board passed |
| 4 | The any-parts-list policy, first re-trained on buck converters | Matches the current policy on buck converters; then a timed test run decides Mac or H200 |
| 5 | Training: copy good examples, then practise | Beats the rule-based designer on boards it has not seen |
| 6 | Sealed outside exam on secret boards, against rules and an equal-effort search | Reported whatever the result |
| 7 | Typed requests, such as "USB board with 20 pins and an LED" | Same standard as `make_board.py` |

Stages 1 to 3 need no GPU. The H200 question comes up only at stage 4, with measured timings.

## Guarding against reward hacking
Carried over unchanged: gates before efficiency, limits locked before training, no points for "nearly" or for following a rule of thumb, secret exam boards drawn after training, and outside results never fed back into the score.

New here: the policy cannot leave out, swap or rewire parts, since the verifier compares every pin with the agreed circuit.

## What I need from you
1. **Approval of this plan**, including the general-purpose board.
2. **Permission to download FastCap**, an open-source program related to FastHenry that calculates stray capacitance. It would be built inside this project's folder. I'd confirm the exact source with you first.
3. **An electronics engineer's review of the stage 1 parts list and limits**, if you know someone. It isn't required to continue, but it is the best protection against a wrong assumption.
