"""Gate before training: does the score rank good layouts above deliberately spoiled ones, and does the right measurement react?"""
import sys, json, time, numpy as np, buck as B, show
from concurrent.futures import ProcessPoolExecutor
far = lambda P: None
SW = lambda P: B.pads("L1", *P["L1"])[0][:2]
SPOIL = {"input capacitors far from the chip": ({"CIN1": far, "CIN2": far}, "stress"), "diode far from the chip": ({"D1": far}, "stress"), "voltage sensing beside the noisy switch": ({"RT": SW, "RB": SW}, "pick"), "output capacitors far away": ({"CO1": far, "CO2": far}, "ripple"), "heavy parts and capacitors all far": ({"L1": far, "D1": far, "CIN1": far}, "cu")}
def one(sd):
    b = B.Board(sd); P = B.rule_place(b); m = B.measure(b, P); o = {"good": (B.score(b, m), {k: m.get(k) for k in ("stress", "pick", "ripple", "cu", "temp")})}
    for n, (s, k) in SPOIL.items():
        q = B.rule_place(b, spoil=s)
        if q: z = B.measure(b, q); o[n] = (B.score(b, z), {k: z.get(k) for k in ("stress", "pick", "ripple", "cu", "temp")})
    z = B.measure(b, B.random_place(b, np.random.default_rng(sd))); o["parts placed at random"] = (B.score(b, z), {k: z.get(k) for k in ("stress", "pick", "ripple", "cu", "temp")}); return o
if __name__ == "__main__":
    if "--show" in sys.argv:
        b = B.Board(5003); g = np.random.default_rng(1)
        show.play(b, B.random_place(b, g), "Parts dropped at random"); time.sleep(2)
        for n in list(SPOIL)[:3]: show.play(b, B.rule_place(b, spoil=SPOIL[n][0]), f"Spoiled on purpose: {n}", .12); time.sleep(1.8)
        show.play(b, B.rule_place(b), "Placed by simple rules"); time.sleep(1)
    with ProcessPoolExecutor(10) as ex: r = list(ex.map(one, range(6000, 6100)))
    T = [["Board type", "Average score", "Works", "Ranked below the good board"]]; g = np.array([x["good"][0] for x in r]); T.append(["Good (simple rules)", f"{g.mean():.2f}", f"{(g>=.5).mean():.0%}", ""]); out = {}
    for n in list(SPOIL)+["parts placed at random"]:
        q = [(x["good"], x[n]) for x in r if n in x]; s = np.array([a[1][0] for a in q]); w = np.mean([a[1][0] < a[0][0] for a in q]); T.append([n[0].upper()+n[1:], f"{s.mean():.2f}", f"{(s>=.5).mean():.0%}", f"{w:.0%}"])
        if n in SPOIL: k = SPOIL[n][1]; v = [(a[0][1][k], a[1][1][k]) for a in q if a[0][1][k] and a[1][1][k]]; out[n] = (k, float(np.median([y for _, y in v])/np.median([x for x, _ in v])), float(np.mean([y > x for x, y in v])), len(v)); print(n, out[n])
    for l in T: print(l)
    show.push(cmp=T); show.say("Tested the score on 100 boards, good against spoiled"); json.dump(dict(table=T, reaction=out), open(B.HERE/"results"/"gate.json", "w"), indent=1)
