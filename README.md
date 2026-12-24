# PCB layout policy

Type the volts and amps you need, and a trained policy lays out a buck converter board (a circuit that steps a voltage down). Outside tools then check whether it works.

```bash
.venv/bin/python make_board.py "12 V in, 3.3 V out, 2 A"
```

You get a KiCad board, a picture, and a pass/fail report in `boards/`. It accepts 9 to 15 V in, 2.5 to 5 V out, and 1 to 2.5 A.

**Simulation only.** No board has been built or reviewed by an engineer, and part values are assumed. Don't order one yet.

## Results
30 secret requests, drawn after training. Each board was graded by KiCad, FastHenry and ngspice under three operating conditions and at three simulation settings, with the worst result counting.

| Method | Boards that work |
|---|---|
| Rule-based designer | 16 of 30 |
| Search, 64 tries per board | 19 of 30 (1 could not be graded, counted as not working) |
| **Policy, one try** | **27 of 30** |
| Policy, best of 64 tries | 27 of 30 |

The search could change the routing as well as the placement. In one try, the policy solved 8 boards the search didn't, and the search solved none the policy missed (p = 0.008). All three policy failures were too much output wobble.

An earlier exam used 12 V to 3.3 V boards only. Regraded at three simulation settings instead of one, the first policy went from 26 to 25 of 30, search from 18 to 12, and the rule-based designer from 13 to 7. Search could not change the routing in that exam.

The exam does not cover heat, sensing noise or current capacity; only the training score checks those. Details: [design document](docs/buck_design.md) and [exam report](verify/exams/20261224-024535/report.json).

## Setup (macOS only)
Install [KiCad 10](https://www.kicad.org/) into Applications and ngspice (`brew install ngspice`), then:

```bash
./setup.sh
```

## Watch it in KiCad
```bash
.venv/bin/python make_board.py "12 V in, 5 V out, 2 A" --watch
```

KiCad opens and replays the board: parts one by one, then the tracks, then the ground layer. The layout is worked out first, so this is a replay of the policy's result, not its thinking. First turn on **Preferences > Plugins > Enable KiCad API** in KiCad and restart it. That setting lets any program on your Mac control an open KiCad, so turn it off when you don't need it.

**From an AI assistant:** `mcp_server.py` is an MCP server with five tools: make, watch, list and check boards, and see whether KiCad is ready. `.mcp.json` sets it up for assistants that read that file from this folder.

**Safeguards:** the live view only writes to its own copies in `boards/live/`, and refuses to act if KiCad has another board open. The outside tools check the original file, which the live view never changes.

## What's here

| Folder | Contents |
|---|---|
| `buck/` | Board model, router, training score, policy, training |
| `kicad_live/`, `mcp_server.py` | Live KiCad view and the MCP server |
| `verify/` | Independent checks and sealed exams. Never used in training |
| `dataset/`, `REPORT.md` | 304 PCB design principles with sources, and the research report |
| `experiment/` | Earlier experiment on placing decoupling capacitors |
| `docs/` | Design notes and the [microcontroller board plan](docs/microcontroller_plan.md) (not built) |
| `finished_boards/` | Example boards from the first version |
