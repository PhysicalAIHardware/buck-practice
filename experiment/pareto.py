"""Capacitor count against impedance cost: prefixes of the fixed capacitor list, two placement methods, 40 held-out boards.
The capacitor mix is not re-optimised per count, so this is an achievable trade-off curve, not a proven Pareto front."""
import json, numpy as np, pdn, rl
from run import R, CACHE
d = rl.Data.load(CACHE/"test.pt"); B = json.load(open(R/"baselines.json")); out = {}
for m in ("rule_balanced", "greedy_fine"):
    out[m] = [float(np.mean([pdn.cost(pdn.port_z(d.Zf[i].numpy(), B[i][m]["sites"][:k], pdn.CAP_SEQ[:k])) for i in range(len(B))])) for k in range(rl.K+1)]
json.dump(out, open(R/"pareto.json", "w"), indent=1)
for k in range(rl.K+1): print(k, *(f"{out[m][k]:.4f}" for m in out))
