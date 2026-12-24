"""Builds boards for given board numbers with each method, as layouts for the KiCad writer. Every method picks using the training score only.
usage: build_boards.py OUT.json TRIES seed seed ..."""
import os; os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import sys, json, math, numpy as np, buck as B
from concurrent.futures import ProcessPoolExecutor
SPEC = "wide" if os.environ.get("BUCK_WIDE") == "1" else None
def tryit(b, P, kw):
    try: return B.score(b, B.measure(b, P, **kw))
    except RuntimeError: return .3
def finish(b, P, kw, name): from export_layout import dump; R = B.route(b, P, **kw); v = dump(b, P, R, name); v["open"] = int(R["open"]); return v
def search(b, tries):
    """Simulated annealing from the rule-based board: move one part at a time, keep improvements and sometimes worse boards."""
    import policy as Y; g = np.random.default_rng(b.seed); P = B.rule_place(b); o = (1, 1, 1, 0); s = tryit(b, P, Y.route_args(o)); best = (s, P, o)
    for t in range(tries-1):
        Q, u = dict(P), o
        if SPEC and g.random() < .25: k = int(g.integers(4)); u = tuple(int(g.integers(3)) if j == k else v for j, v in enumerate(o)); n = tryit(b, Q, Y.route_args(u))      # version 2: the search may change routing options too
        else:
            r = B.MOV[g.integers(12)]; x, y, k = Q.pop(r); M = B.mask(b, Q, r); d = max(1, round(6*(1-t/tries)))
            f = [q for q in np.argwhere(M) if abs(q[1]-x) <= d and abs(q[2]-y) <= d]; k, x, y = f[g.integers(len(f))]; Q[r] = (float(x), float(y), int(k)); n = tryit(b, Q, Y.route_args(u))
        if n >= s or g.random() < math.exp((n-s)/(.1*(1-t/tries)+1e-3)): P, s, o = Q, n, u
        if s > best[0]: best = (s, P, o)
    return best[1], Y.route_args(best[2])
def baseline(a):
    sd, tries = a; b = B.Board(sd, SPEC); return [finish(b, B.random_place(b, np.random.default_rng(sd)), {}, f"random_{sd}"), finish(b, B.rule_place(b), {}, f"rule_{sd}"), finish(b, *search(b, tries), f"search_{sd}")][SPEC is not None:]
if __name__ == "__main__":
    import torch, policy as Y
    out, tries, seeds = sys.argv[1], int(sys.argv[2]), [int(v) for v in sys.argv[3:]]; dev = "mps" if torch.backends.mps.is_available() else "cpu"; geo = Y.Geo(dev); net = Y.Policy().to(dev); Y.load(net, B.HERE/"results"/("wide/best.pt" if SPEC else "best.pt"), dev); L = []; torch.manual_seed(0)
    with ProcessPoolExecutor(12) as ex:
        for r in ex.map(baseline, [(s, tries) for s in seeds]): L += r
        bs = [B.Board(s, SPEC) for s in seeds]; P, _, A, _, d = Y.rollout(net, geo, bs, True); L += [finish(b, Y.as_dict(b, P[i].cpu().numpy()), Y.route_args(A[i, 12:].cpu().numpy()), f"policy1_{b.seed}") for i, b in enumerate(bs) if not d[i]]
        for b in bs:
            P, _, A, _, d = Y.rollout(net, geo, [b]*tries); p, q = P.cpu().numpy(), A[:, 12:].cpu().numpy(); s = [x[0] for x in ex.map(Y.evaluate, [(b, p[i], q[i], d[i]) for i in range(tries)], chunksize=4)]; i = int(np.argmax(s)); L.append(finish(b, Y.as_dict(b, p[i]), Y.route_args(q[i]), f"policy{tries}_{b.seed}"))
    json.dump(L, open(out, "w"), default=float)
