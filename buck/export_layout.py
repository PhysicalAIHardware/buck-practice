"""Dump layouts as plain JSON for the KiCad writer. usage: export_layout.py OUT.json seed:kind ..."""
import sys, json, numpy as np, buck as B, show
eng = lambda v, u: (f"{v/1e3:.4g}k" if v < 1e6 else f"{v/1e6:.4g}M") if u == "R" else f"{v*1e6:.4g}u"
def values(b): t, l = B.pick_divider(b.vout); return dict(L1=eng(b.L, "L"), RT=eng(t, "R"), RB=eng(l, "R"), J1=f"{b.vin:g}V_IN", J2=f"{b.vout:g}V_OUT")
def dump(b, P, R, name): v = show.view(b, P, R); v.update(name=name, load_A=b.I, vin=b.vin, vout=b.vout, board_seed=b.seed, values=values(b)); return v
if __name__ == "__main__":
    o = []
    for a in sys.argv[2:]:
        sd, k = a.split(":"); b = B.Board(int(sd)); P = B.rule_place(b) if k == "rule" else B.random_place(b, np.random.default_rng(int(sd))); R = B.route(b, P); v = dump(b, P, R, f"{k}_{sd}"); v["open"] = int(R["open"]); o.append(v)
    json.dump(o, open(sys.argv[1], "w"))
