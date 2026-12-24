"""python run.py data | train ARM SEED | baselines | evaluate"""
import sys, json, time, pathlib, numpy as np, torch
import pdn, rl
from concurrent.futures import ProcessPoolExecutor
R = pathlib.Path(__file__).parent/"results"; CACHE = R/"cache"; CACHE.mkdir(parents=True, exist_ok=True)
TRAIN, TEST = range(1000, 1096), range(9000, 9040)           # disjoint board seeds
ARMS, SEEDS, EPISODES = ["std", "mask", "knowledge", "physics", "proxy"], range(5), 16000

def _chunk(a): rl.torch.set_num_threads(1); return rl.Data(a)

def data():
    with ProcessPoolExecutor(8) as ex:
        for name, seeds in (("train", TRAIN), ("test", TEST)):
            parts = list(ex.map(_chunk, [list(seeds)[i::8] for i in range(8)]))
            d = parts[0]
            for k in ("Zf", "Zc", "free", "dist", "feat"): setattr(d, k, torch.cat([getattr(p, k) for p in parts]))
            d.boards = sum((p.boards for p in parts), []); d.save(CACHE/f"{name}.pt")

def train(arm, seed):
    torch.set_num_threads(3); d = rl.Data.load(CACHE/"train.pt"); log = []; t = time.time()
    net, q = rl.train(arm, d, int(seed), EPISODES, log=log)
    torch.save(net.cpu().state_dict(), CACHE/f"{arm}_{seed}.pt")
    json.dump(dict(arm=arm, seed=int(seed), seconds=time.time()-t, log=log, **q), open(R/f"train_{arm}_{seed}.json", "w"))
    print(arm, seed, round(time.time()-t), log[0], log[-1], flush=True)

class Obj:
    """Counts calls to a tabulated evaluator."""
    def __init__(self, Z): self.Z, self.n = Z, 0
    def __call__(self, s): self.n += 1; return pdn.cost(pdn.port_z(self.Z, list(s), pdn.CAP_SEQ[:len(s)]))

def greedy(f, free):
    s = []
    for _ in range(rl.K): s.append(min((x for x in free if x not in s), key=lambda x: f(s+[x])))
    return s

def anneal(f, free, budget, rng, s=None):
    s = list(rng.choice(free, rl.K, replace=False)) if s is None else list(s)
    c = f(s); best = (c, list(s)); T0, T1 = 0.02, 0.0005
    for i in range(budget-1):
        T = T0*(T1/T0)**(i/max(1, budget-2)); n = list(s); j = rng.integers(rl.K)
        if rng.random() < .3: k = rng.integers(rl.K); n[j], n[k] = n[k], n[j]
        else: n[j] = rng.choice([x for x in free if x not in s])
        cn = f(n)
        if cn < c or rng.random() < np.exp((c-cn)/T): s, c = n, cn
        if c < best[0]: best = (c, list(s))
    return best[1]

def _base(i):
    d = _base.d; b, Zf, Zc = d.boards[i], d.Zf[i].numpy(), d.Zc[i].numpy(); free = list(np.flatnonzero(b.free)); D = d.dist[i].numpy()
    out = {}; rng = np.random.default_rng(b.seed)
    def rec(name, fn, reps=1):
        cs = []; t = time.time()
        for _ in range(reps):
            f, g = Obj(Zf), Obj(Zc); s = fn(f, g); cs.append((pdn.cost(pdn.port_z(Zf, s, pdn.CAP_SEQ)), [int(x) for x in s], f.n, g.n))
        out[name] = dict(cost=float(np.mean([c[0] for c in cs])), sites=cs[0][1], fine=cs[0][2], coarse=cs[0][3], sec=(time.time()-t)/reps)
    rec("random", lambda f, g: rng.choice(free, rl.K, replace=False), 20)
    rec("rule_nearest", lambda f, g: sorted(free, key=lambda x: D[x].min())[:rl.K])
    def balanced(f, g):                                      # round-robin over pins, nearest free site
        s = []
        for k in range(rl.K): s.append(min((x for x in free if x not in s), key=lambda x: D[x, k % 4]))
        return s
    rec("rule_balanced", balanced)
    rec("greedy_coarse", lambda f, g: greedy(g, free)); rec("greedy_fine", lambda f, g: greedy(f, free))
    rec("sa_coarse_4096", lambda f, g: anneal(g, free, 4096, rng))
    for B in (16, 64, 256, 1024, 4096): rec(f"sa_fine_{B}", lambda f, g: anneal(f, free, B, rng), 5 if B < 1024 else 2)
    rec("rule+sa_fine_64", lambda f, g: anneal(f, free, 64, rng, balanced(f, g)), 5)
    return out

def _init(): _base.d = rl.Data.load(CACHE/"test.pt"); torch.set_num_threads(1)

def baselines():
    with ProcessPoolExecutor(6, initializer=_init) as ex: json.dump(list(ex.map(_base, range(len(TEST)))), open(R/"baselines.json", "w"))

def evaluate():
    d = rl.Data.load(CACHE/"test.pt"); out = {}
    for arm in ARMS:
        for s in SEEDS:
            net = rl.Net(); net.load_state_dict(torch.load(CACHE/f"{arm}_{s}.pt")); net.to(rl.DEV)
            for n in (0, 16, 64):
                c, inv, sites = rl.rollout(net, d, arm, n, seed=s); out[f"{arm}/{s}/{n}"] = dict(cost=c.tolist(), invalid=inv.tolist(), sites=sites.tolist())
    json.dump(out, open(R/"rl_eval.json", "w"))

if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
