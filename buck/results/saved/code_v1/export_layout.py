"""Dump layouts as plain JSON for the KiCad writer. usage: export_layout.py OUT.json seed:kind ..."""
import sys, json, numpy as np, buck as B, show
def dump(b, P, R, name): v = show.view(b, P, R); v.update(name=name, load_A=b.I, board_seed=b.seed); return v
if __name__ == "__main__":
    o = []
    for a in sys.argv[2:]:
        sd, k = a.split(":"); b = B.Board(int(sd)); P = B.rule_place(b) if k == "rule" else B.random_place(b, np.random.default_rng(int(sd))); R = B.route(b, P); v = dump(b, P, R, f"{k}_{sd}"); v["open"] = int(R["open"]); o.append(v)
    json.dump(o, open(sys.argv[1], "w"))
