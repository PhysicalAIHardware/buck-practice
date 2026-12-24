"""What does optimising a non-converged solver cost? Score layouts chosen with the superseded, uncorrected coarse model
on the corrected model."""
import json, numpy as np, pdn, rl
from run import R, CACHE
d = rl.Data.load(CACHE/"test.pt"); O = json.load(open(R/"superseded_uncorrected_ports"/"baselines.json")); out = {}
for k in ("rule_balanced", "greedy_coarse", "sa_coarse_4096"):
    out[k] = float(np.mean([pdn.cost(pdn.port_z(d.Zf[i].numpy(), O[i][k]["sites"], pdn.CAP_SEQ)) for i in range(40)])); print(k, out[k])
json.dump(out, open(R/"flawed_model.json", "w"), indent=1)
