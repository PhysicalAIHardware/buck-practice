"""Writes the live page's state file."""
import json, os, pathlib, time, buck as B
F = pathlib.Path(__file__).parent/"live"/"state.json"; S = dict(title="Buck converter, live", now="", log=[])
def push(**k):
    S.update(k); t = F.with_suffix(".tmp"); t.write_text(json.dumps(S, default=float)); os.replace(t, F)
def say(x): S["log"] = (S["log"]+[x])[-60:]; push(now=x)
def view(b, P, R=None, nseg=None):
    parts = []
    for r, (x, y, k) in P.items(): w, h = B.body(r, k); parts.append(dict(ref=r, x=x, y=y, w=w, h=h, pads=[dict(x=p[0], y=p[1], w=p[2], h=p[3], net=B.NETS[p[4]]) for p in B.pads(r, x, y, k)]))
    t, v = [], []
    if R is not None:
        t = [s[:5]+[int(s[5]), B.NETS[int(s[6])]] for s in B.merge([list(map(float, q)) for q in R["segs"]])]; v = [[float(q[0]), float(q[1]), B.NETS[int(q[2])]] for q in R["vias"]]
        if nseg is not None: t = t[:nseg]; v = v if nseg >= len(t) else v[:6]
    return dict(W=b.W, H=b.H, parts=parts, tracks=t, vias=v)
def result(b, m):
    if m["open"]: push(verdict="Not fully connected", **{"pass": False}, specs=[["Connections", f"{m['open']} missing", False]], wave=None); return
    q = B.specs(m); ok = all(s[2] for s in q); w = m["wave"]
    push(verdict=f"Works, efficiency {100*B.efficiency(b, m):.0f}/100" if ok else f"Fails {sum(not s[2] for s in q)} of {len(q)} checks", **{"pass": ok}, specs=[list(map(lambda z: bool(z) if not isinstance(z, str) else z, s)) for s in q],
         wave=dict(title="Voltage at the switching point (one cycle)", x="nanoseconds", series=[dict(c="#e09a1a", d=[[1e9*r[0], r[3]] for r in w if r[0] < 7e-7][::4])]))
def play(b, P, label, pause=.25, start=None):
    push(specs=[], verdict="…", **{"pass": None}, wave=None); say(label); Q = dict(start or b.fixed)
    for r in B.MOV: Q[r] = P[r]; push(board=view(b, Q)); time.sleep(pause)
    m = B.measure(b, P); R = m["R"]; n = len(view(b, P, R)["tracks"])
    for i in range(0, n+1, max(1, n//14)): push(board=view(b, P, R, i)); time.sleep(pause/3)
    push(board=view(b, P, R)); result(b, m); return m
