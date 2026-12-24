"""Spread of every measurement over rule-based, perturbed-rule and random layouts, before any limit is set."""
import numpy as np, buck as B, sys, time
from concurrent.futures import ProcessPoolExecutor
def one(a):
    sd, k = a; b = B.Board(sd); g = np.random.default_rng(sd*7+1); P = B.rule_place(b) if k == "rule" else B.rule_place(b, g, 25.) if k == "loose" else B.random_place(b, g)
    if P is None: return k, None
    t = time.time(); m = B.measure(b, P); return k, {q: m.get(q) for q in ("open", "vout", "ripple", "stress", "temp", "pick", "boot", "loss", "area", "length", "nvia")} | {"sec": time.time()-t, "I": b.I}
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as ex: r = list(ex.map(one, [(s, k) for s in range(5000, 5080) for k in ("rule", "loose", "random")]))
    for k in ("rule", "loose", "random"):
        q = [m for a, m in r if a == k and m]; ok = [m for m in q if m["open"] == 0]; print(k, "placed", len(q), "fully routed", len(ok), "sec median/max", round(np.median([m["sec"] for m in q]), 3), round(max(m["sec"] for m in q), 2))
        for f in ("vout", "ripple", "stress", "temp", "pick", "boot", "loss", "area", "length", "nvia"): print(f"   {f:7s}", np.round(np.percentile([m[f] for m in ok], [5, 25, 50, 75, 95]), 3))
