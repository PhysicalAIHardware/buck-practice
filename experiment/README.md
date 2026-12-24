# Decoupling-capacitor placement experiment

Run from this folder with `../.venv/bin/python`.

| Step | Command | Output in `results/` |
|---|---|---|
| Physics and RL tests | `-m pytest -q tests` | |
| Mesh convergence | `convergence.py` | `convergence.json` |
| Tabulate boards | `run.py data` | `cache/*.pt` |
| Baselines | `run.py baselines` | `baselines.json` |
| Train one arm | `run.py train ARM SEED` (`std`, `mask`, `knowledge`, `physics`, `proxy`; seeds 0 to 4) | `train_*.json` |
| Evaluate policies | `run.py evaluate` | `rl_eval.json` |
| Tables, statistics, figure, layouts | `analyse.py` | `summary.json`, `experiment.png`, `layouts.json` |
| Capacitor count curve | `pareto.py` | `pareto.json` |
| Method ranking on a finer mesh | `mesh_check.py` | `mesh_check.json` |
| Cost of a non-converged solver | `flawed_model.py` | `flawed_model.json` |
| Numerical-method timings | `numerics_bench.py` | `numerics.json` |
| ngspice check | `kicad_spice.py spice` | `kicad/` |
| KiCad boards and DRC | `kicad_spice.py boards`, run with KiCad's bundled Python | `kicad/*.kicad_pcb`, `drc_summary.json` |

`results/superseded_uncorrected_ports/` holds the first run. Its port model depended on mesh size, so its numbers are invalid;
it is kept only for the record and for `flawed_model.py`.

The tabulated boards (`cache/train.pt`, `cache/test.pt`, about 5 GB) are not kept. Run `run.py data` first (about a minute) before any
step that evaluates layouts. Trained policies are kept in `cache/`.
