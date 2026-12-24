"""Mesh convergence of the layout cost, with the via-radius port correction."""
import sys, json, numpy as np, pdn
from concurrent.futures import ProcessPoolExecutor
from run import R, TEST
def one(a):
    i, sets, ref = a; b = pdn.make_board(TEST[i]); k = pdn.FREQS; return [pdn.cost(pdn.direct_port_z(b, ref, s, pdn.CAP_SEQ)) for s in sets]
if __name__ == "__main__":
    refs = [1, 3, 5, 7, 9]; I = list(range(12)); rng = np.random.default_rng(0); S = []
    for i in I:                                            # good, medium and random layouts on each board
        b = pdn.make_board(TEST[i]); free = np.flatnonzero(b.free); D = np.linalg.norm(pdn.site_xy(free)[:, None]-b.pins, axis=2).min(1); o = free[np.argsort(D)]
        S.append([[int(x) for x in v] for v in (o[:8], rng.choice(o[:24], 8, replace=False), rng.choice(free, 8, replace=False))])
    with ProcessPoolExecutor(7) as ex: C = {r: np.array(list(ex.map(one, [(i, S[i], r) for i in I]))) for r in refs}
    rk = lambda a: np.argsort(np.argsort(a)); out = {}
    for r in refs: out[r] = dict(mean_cost=C[r].mean(0).tolist(), mean_abs_diff_vs_9=float(np.abs(C[r]-C[9]).mean()), max_abs_diff_vs_9=float(np.abs(C[r]-C[9]).max()), spearman_vs_9=float(np.corrcoef(rk(C[r].ravel()), rk(C[9].ravel()))[0, 1])); print(r, out[r])
    json.dump(out, open(R/"convergence.json", "w"), indent=1)
