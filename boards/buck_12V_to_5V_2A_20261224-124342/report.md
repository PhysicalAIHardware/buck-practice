# 12 V in, 5 V out, 2 A

**Works in simulation**

![Board](board.png)

Board file: [buck_12V_to_5V_2A.kicad_pcb](buck_12V_to_5V_2A.kicad_pcb), 40 x 32 mm, two layers.

## Outside tools (KiCad, FastHenry, ngspice)

| Check | Result | |
|---|---|---|
| KiCad: can be made | 0 rule errors | Pass |
| KiCad: all connected | 0 missing | Pass |
| KiCad: agreed circuit | 0 missing or changed, 0 extra | Pass |
| Resistors set the asked voltage | 5.000 V | Pass |
| ngspice: output voltage | 4.994 V | Pass |
| ngspice: output steadiness | 11.3 mV | Pass |
| ngspice: voltage spikes | 19.9 V | Pass |

## Checked only by the project's own model

| Check | Result | |
|---|---|---|
| Hottest part | 96 °C (max 125) | Pass |
| Noise on voltage sensing | 21 mV, estimate (max 60) | Pass |
| Copper carries the current | 75% of the guideline (max 100%) | Pass |

## Efficiency

Estimated power lost: 0.94 W, so about 91% of the input power reaches the load.

| Figure | Out of 100 |
|---|---|
| Cool | 48 |
| Low copper loss | 59 |
| Small | 76 |
| Short | 78 |
| Few vias | 70 |

## Parts to size for this request

Coil 10uH, sensing resistors 105k and 20k.

## Before you build it

This is a simulation result. The controller is a generic part with assumed values, so a real chip and real parts must be chosen and the layout reviewed by an engineer first.
Not checked by the outside tools: part temperature, noise picked up by the voltage-sensing line, stability of the voltage control, radio interference, real part values and tolerances.
