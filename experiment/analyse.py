"""Tables, paired bootstrap statistics, figure, and layouts for the KiCad/SPICE checks."""
import json, numpy as np, pdn, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import rl
from run import R, CACHE, ARMS, SEEDS
BOARDS = rl.Data.load(CACHE/"test.pt").boards      # boards are stored interleaved; never index by seed list
B = json.load(open(R/"baselines.json")); E = json.load(open(R/"rl_eval.json")); rng = np.random.default_rng(0); nb = len(B)
base = {k: np.array([b[k]["cost"] for b in B]) for k in B[0]}
# RL: (seed, board); an invalid layout is reported separately, its cost is that of the partial placement
rl = {(a, n): (np.array([E[f"{a}/{s}/{n}"]["cost"] for s in SEEDS]), np.array([E[f"{a}/{s}/{n}"]["invalid"] for s in SEEDS])) for a in ARMS for n in (0, 16, 64)}
def ci(M, ref=None, n=4000):                          # hierarchical bootstrap over seeds and boards
    M = np.atleast_2d(M); D = M if ref is None else M-np.atleast_2d(ref) if np.ndim(ref) == 1 else None; o = []
    for _ in range(n):
        b = rng.integers(nb, size=nb); s = rng.integers(len(M), size=len(M))
        if D is not None: o.append(D[s][:, b].mean())
        else: o.append(M[s][:, b].mean()-ref[rng.integers(len(ref), size=len(ref))][:, b].mean())
    return [float(np.percentile(o, q)) for q in (2.5, 97.5)]
T = {}
for k, v in base.items(): T[k] = dict(mean=float(v.mean()), ci=ci(v), fine_queries=B[0][k]["fine"], coarse_queries=B[0][k]["coarse"], invalid_boards=0.)
for (a, n), (c, i) in rl.items(): T[f"PPO {a}, " + ("greedy decode" if n == 0 else f"best of {n}")] = dict(mean=float(c.mean()), ci=ci(c), fine_queries=n, coarse_queries=0, invalid_boards=float((i > 0).mean()), seed_means=c.mean(1).tolist())
G = lambda a, n=0: rl[(a, n)][0]
CMP = {}
for name, a, b in [("mask - std", G("mask"), G("std")), ("knowledge - mask", G("knowledge"), G("mask")), ("physics - mask", G("physics"), G("mask")), ("physics - knowledge", G("physics"), G("knowledge")),
                   ("proxy - mask", G("proxy"), G("mask")), ("mask - rule_balanced", G("mask"), base["rule_balanced"]), ("physics - rule_balanced", G("physics"), base["rule_balanced"]), ("knowledge - rule_balanced", G("knowledge"), base["rule_balanced"]),
                   ("proxy - rule_balanced", G("proxy"), base["rule_balanced"]), ("mask best of 64 - sa_fine_64", G("mask", 64), base["sa_fine_64"]), ("mask best of 64 - rule+sa_fine_64", G("mask", 64), base["rule+sa_fine_64"]), ("physics best of 64 - rule+sa_fine_64", G("physics", 64), base["rule+sa_fine_64"]), ("rule_balanced - greedy_coarse", base["rule_balanced"], base["greedy_coarse"])]:
    CMP[name] = dict(diff=float(a.mean()-b.mean()), ci95=ci(a, b))
L = {k: [json.load(open(R/f"train_{k}_{s}.json")) for s in SEEDS] for k in ARMS}
eff = {k: dict(train_fine_queries=L[k][0]["oracle"], train_coarse_queries=L[k][0]["coarse"], seconds=float(np.mean([l["seconds"] for l in L[k]])), curve=[[l["log"][j][0], float(np.mean([m["log"][j][1] for m in L[k]]))] for j, _ in enumerate(l["log"])] if (l := L[k][0]) else None) for k in ARMS}
json.dump(dict(table=T, comparisons=CMP, training=eff), open(R/"summary.json", "w"), indent=1)
for k, v in sorted(T.items(), key=lambda x: x[1]["mean"]): print(f"{k:34s} {v['mean']:.4f} [{v['ci'][0]:.4f},{v['ci'][1]:.4f}] fine={v['fine_queries']} invalid={v['invalid_boards']:.3f}")
for k, v in CMP.items(): print(f"{k:40s} {v['diff']:+.4f} [{v['ci95'][0]:+.4f},{v['ci95'][1]:+.4f}]")
# figure
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6)); col = dict(std="#8a8a8a", mask="#2a6fbb", knowledge="#d98032", physics="#2f8f5b", proxy="#b0476a")
for k in ARMS:
    c = np.array([[r[1] for r in l["log"]] for l in L[k]]); x = [r[0] for r in L[k][0]["log"]]; ax[0].plot(x, c.mean(0), color=col[k], label=k); ax[0].fill_between(x, c.min(0), c.max(0), color=col[k], alpha=.15, lw=0)
ax[0].axhline(0.08, color="none"); ax[0].set(xlabel="training episodes", ylabel="mean impedance exceedance (octaves)", title="Training (band: min to max over 5 seeds)"); ax[0].legend(frameon=False)
sa = [k for k in base if k.startswith("sa_fine")]; ax[1].plot([int(k.split("_")[-1]) for k in sa], [base[k].mean() for k in sa], "-o", color="#444", ms=4, label="simulated annealing")
ax[1].axhline(base["rule_balanced"].mean(), color="#111", ls="--", lw=1.2, label="balanced nearest-pin rule (0 solves)"); ax[1].axhline(base["greedy_fine"].mean(), color="#111", ls=":", lw=1.2, label="greedy search (about 1300 solves)")
for k in ("mask", "knowledge", "physics"): ax[1].plot([1, 16, 64], [G(k, n).mean() for n in (0, 16, 64)], "-s", color=col[k], ms=4, label=f"PPO {k}")
ax[1].set_xscale("log"); ax[1].set(xlabel="accurate-model evaluations per new board, after training (0 drawn at 1)", title="Held-out boards (n = 40)"); ax[1].legend(frameon=False, fontsize=8)
for a in ax: a.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(R/"experiment.png", dpi=150)
# layouts
xy = pdn.site_xy(np.arange(pdn.N_SITES))*1e3; out = {}
def add(name, bi, sites):
    b = BOARDS[bi]
    assert name.startswith("negative") or "std" in name or all(b.free[q] for q in sites if q >= 0); out[name] = dict(seed=int(b.seed), sites=[int(s) for s in sites], W=pdn.W*1e3, H=pdn.H*1e3, rects=[[float(v)*1e3 for v in r] for r in b.rects], pins=(b.pins*1e3).tolist(), caps=[None if s < 0 else xy[s].tolist() for s in sites])
for bi in range(3): add(f"b{bi}_rule_balanced", bi, B[bi]["rule_balanced"]["sites"])
for a in ARMS:
    for bi in range(3): add(f"b{bi}_ppo_{a}", bi, E[f"{a}/0/0"]["sites"][bi])
b = BOARDS[0]; ic = [i for i in range(pdn.N_SITES) if (np.abs(pdn.site_xy(np.array(i))-np.array(b.ic)) < 4.5e-3).all()][:1]
s = list(B[0]["rule_balanced"]["sites"]); s[0] = ic[0]; add("negative_control_cap_inside_ic", 0, s)
json.dump(out, open(R/"layouts.json", "w"))
