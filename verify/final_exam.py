#!/usr/bin/env python3
"""Sealed final exam. Draws secret board numbers after the policy is finished, has every method build those boards, then grades the
.kicad_pcb files with the outside tools (verify.py) at conditions training never used. Nothing here feeds back into training.
Set BUCK_WIDE=1 for random requests over the whole range (version 2).
usage: final_exam.py [BOARDS=30] [TRIES=64]"""
import sys, os, json, time, pathlib, hashlib, subprocess, secrets, collections
from concurrent.futures import ProcessPoolExecutor
import verify as V
ROOT = V.HERE.parent; COND = lambda v, I: [("asked input, full load", v, I), ("input +10%, half load", 1.1*v, I/2), ("input -10%, full load", .9*v, I)]
def grade(a):
    f, I, vi, vo = a
    try: return V.verify(f, I, vi, vo, conditions=COND(vi, I), stop_early=True)
    except Exception as e: return dict(board=pathlib.Path(f).name, works=None, error=str(e)[-300:])
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30; tries = sys.argv[2] if len(sys.argv) > 2 else "64"; pol = ROOT/"buck/results"/("wide/best.pt" if os.environ.get("BUCK_WIDE") == "1" else "best.pt"); h = hashlib.sha256(pol.read_bytes()).hexdigest()[:16]
    seeds = [str(500_000_000+secrets.randbelow(400_000_000)) for _ in range(n)]; D = V.HERE/"exams"/time.strftime("%Y%m%d-%H%M%S"); D.mkdir(parents=True); print(f"policy {h}, {n} secret boards, results in {D}", flush=True)
    subprocess.run([sys.executable, "build_boards.py", str(D/"layouts.json"), tries, *seeds], cwd=ROOT/"buck", check=True); print("boards built", flush=True)
    subprocess.run([V.KPY, str(ROOT/"buck/to_kicad.py"), str(D/"layouts.json"), str(D/"boards")], check=True, capture_output=True); L = json.loads((D/"layouts.json").read_text())
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(grade, [(str(D/"boards"/(l["name"]+".kicad_pcb")), l["load_A"], l["vin"], l["vout"]) for l in L]))
    for r in R: r.pop("wave", None)
    T = collections.defaultdict(list)
    for r in R: T[r["board"].split("_")[0]].append(r)
    (D/"report.json").write_text(json.dumps(dict(policy=h, seeds=seeds, results=R), indent=1)); print(f"{'method':10s} works  no verdict")
    for k, q in T.items():
        print(f"{k:10s} {sum(r['works'] is True for r in q)}/{len(q)}  {sum(r['works'] is None for r in q)}"); c = collections.Counter(k2.split(' (')[0] for r in q if r.get("checks") for k2 in {x.split(' (')[0] for x, v in r["checks"].items() if not v[0]}); print("     failed:", dict(c))
