"""Do the method rankings survive a finer plane mesh than the one used as ground truth (ref 3 -> ref 5)?"""
import json, numpy as np, pdn, rl, torch
from concurrent.futures import ProcessPoolExecutor
from run import R, CACHE, ARMS
def one(i):
    torch.set_num_threads(1); d = rl.Data.load(CACHE/"test.pt"); B = json.load(open(R/"baselines.json")); E = json.load(open(R/"rl_eval.json"))
    L = {k: B[i][k]["sites"] for k in ("random", "rule_nearest", "rule_balanced", "greedy_coarse", "sa_coarse_4096", "greedy_fine", "sa_fine_4096")}
    L |= {f"ppo_{a}_s{s}": E[f"{a}/{s}/0"]["sites"][i] for a in ARMS for s in range(5)}
    Z5 = pdn.tabulate(d.boards[i], 5)
    c = lambda Z, s: pdn.cost(pdn.port_z(Z, [x for x in s if x >= 0], [q for q, x in zip(pdn.CAP_SEQ, s) if x >= 0]))
    return {k: (c(d.Zf[i].numpy(), s), c(Z5, s)) for k, s in L.items()}
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: r = list(ex.map(one, range(40)))
    g = lambda k, j: np.array([x[k][j] for x in r]); out = {}
    for k in ("random", "rule_nearest", "rule_balanced", "greedy_coarse", "sa_coarse_4096", "greedy_fine", "sa_fine_4096"): out[k] = [float(g(k, j).mean()) for j in (0, 1)]
    for a in ARMS: out["ppo_"+a] = [float(np.mean([g(f"ppo_{a}_s{s}", j).mean() for s in range(5)])) for j in (0, 1)]
    json.dump(out, open(R/"mesh_check.json", "w"), indent=1)
    for k, v in sorted(out.items(), key=lambda q: q[1][1]): print(f"{k:16s} ref3 {v[0]:.4f}  ref5 {v[1]:.4f}")
