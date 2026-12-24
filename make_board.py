#!/usr/bin/env python3
"""Type what you need, get a checked buck converter board.
usage: .venv/bin/python make_board.py "12 V in, 3.3 V out, 2 A" [--tries 64] [--show] [--watch]
--watch replays the board in KiCad while the outside tools check it.
Makes boards/<name>/ with the KiCad file, a picture, and a report. The policy lays out the board; the outside tools in verify/ judge it once."""
import os; os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import sys, re, json, subprocess, pathlib, time
ROOT = pathlib.Path(__file__).resolve().parent; PY = sys.executable; KICAD = "/Applications/KiCad/KiCad.app/Contents"
RANGE = dict(vin=(9, 15, "V in"), vout=(2.5, 5, "V out"), amps=(1, 2.5, "A"))
class Unclear(Exception): pass
def read_request(text):
    """Returns volts in, volts out, amps, board size (or None) and the words it did not use. Raises Unclear instead of guessing."""
    t = re.sub(r"(\d),(\d)", r"\1.\2", text.lower()); used = []
    def take(pat):
        o = [(m, m.start()) for m in re.finditer(pat, t)]; used.extend(m.span() for m, _ in o); return o
    if re.search(r"-\s*\d+(\.\d+)?\s*(v|a|ma|amps?|volts?)\b", re.sub(r"\d\s*-\s*\d", "0", t)): raise Unclear("Negative values are not supported.")
    if re.search(r"\d\s*(-|–)\s*\d+(\.\d+)?\s*v", t): raise Unclear("Please give one input voltage, not a range.")
    size = take(r"(\d+(?:\.\d+)?)\s*(?:mm)?\s*(?:x|×|by)\s*(\d+(?:\.\d+)?)\s*mm\b"); V = take(r"(\d+(?:\.\d+)?)\s*(mv|v|volts?)\b"); A = take(r"(\d+(?:\.\d+)?)\s*(ma|a|amps?|amperes?)\b")
    val = lambda m: float(m[1])*(1e-3 if m[2] in ("ma", "mv") else 1)
    if len(V) != 2: raise Unclear(f"I need exactly one input and one output voltage, but found {len(V)} voltage{'s' if len(V) != 1 else ''}.")
    if len(A) != 1: raise Unclear(f"I need exactly one current in amps, but found {len(A)}.")
    def label(m):      # the nearest in/out word directly after or before the number
        a, b = re.match(r"\s*(?:of\s+)?(in|input|out|output)\b", t[m.end():]), re.search(r"\b(in|input|out|output)\s*(?:voltage)?\s*(?:is|of|=|:)?\s*$", t[:m.start()]); w = (a or b); return w[1][:2].replace("ou", "out") if w else None
    l = [label(m) for m, _ in V]; v = [val(m) for m, _ in V]
    if l[0] == l[1] and l[0]: raise Unclear("Both voltages seem to be labelled the same way.")
    i = 0 if l[0] == "in" or l[1] == "out" else 1 if l[1] == "in" or l[0] == "out" else 0      # no labels: "12 V to 3.3 V" means in, then out
    rest = "".join(" " if any(a <= k < b for a, b in used) else c for k, c in enumerate(t)); skip = set("in out input output to from at with and a an the of for me i need want please give make board converter buck voltage current load max is up size mm step down power supply".split())
    return v[i], v[1-i], val(A[0][0]), (float(size[0][0][1]), float(size[0][0][2])) if size else None, [w for w in re.findall(r"[a-z][a-z0-9\-]+", rest) if w not in skip]
def in_range(vin, vout, amps, size):
    p = [f"{x:g} {n} is outside what the policy was trained for ({lo:g} to {hi:g})" for x, (lo, hi, n) in zip((vin, vout, amps), RANGE.values()) if not lo <= x <= hi]
    if vout >= vin: p.insert(0, "a buck converter can only lower a voltage")
    if size and not (36 <= size[0] <= 46 and 28 <= size[1] <= 36 and size[0] == int(size[0]) and size[1] == int(size[1])): p.append("board size must be whole millimetres, 36 to 46 wide and 28 to 36 high")
    return p
def build(b, tries, name, out):
    """Policy tries many layouts; the training score picks one. Returns that score and the pick's own measurements."""
    sys.path.insert(0, str(ROOT/"buck")); import numpy as np, torch, buck as B, policy as Y; from build_boards import finish; from concurrent.futures import ProcessPoolExecutor
    dev = "mps" if torch.backends.mps.is_available() else "cpu"; net = Y.Policy().to(dev); Y.load(net, ROOT/"buck/results/saved/policy_v2.pt", dev); torch.manual_seed(b.seed); P, _, A, _, d = Y.rollout(net, Y.Geo(dev), [b]*tries); p, q = P.cpu().numpy(), A[:, 12:].cpu().numpy()
    with ProcessPoolExecutor(min(12, os.cpu_count() or 4)) as ex: s = [r[0] for r in ex.map(Y.evaluate, [(b, p[i], q[i], d[i]) for i in range(tries)], chunksize=2)]
    i = int(np.argmax(s)); L = Y.as_dict(b, p[i]); kw = Y.route_args(q[i]); out.write_text(json.dumps([finish(b, L, kw, name)], default=float)); return s[i], b, L, kw, B.measure(b, L, **kw)
def make(vin, vout, amps, size=None, tries=64, seed=None, out=None, show=False, watch=False):
    sys.path.insert(0, str(ROOT/"buck")); import buck as B
    b = B.Board(1 if seed is None else seed, (vin, vout, amps))
    if seed is None: b.W, b.H = map(int, size or (40, 32)); b.fixed = {"J1": (3.0, b.H/2, 1), "J2": (b.W-3.0, b.H/2, 1)}      # input connector left, output right
    name = f"buck_{vin:g}V_to_{vout:g}V_{amps:g}A"; D = out or ROOT/"boards"/(name+time.strftime("_%Y%m%d-%H%M%S")); D.mkdir(parents=True); t = time.time(); s, b, L, kw, m = build(b, tries, name, D/"layout.json")
    subprocess.run([KICAD+"/Frameworks/Python.framework/Versions/Current/bin/python3", str(ROOT/"buck/to_kicad.py"), str(D/"layout.json"), str(D)], check=True, capture_output=True); f = D/(name+".kicad_pcb"); t1 = time.time()
    w = subprocess.Popen([PY, str(ROOT/"kicad_live/viewer.py"), str(f)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) if watch else None      # replays a copy; the file being checked is never touched
    r = subprocess.run([PY, str(ROOT/"verify/verify.py"), str(f), str(amps), str(vin), str(vout), "--json", str(D/"verdict.json")], capture_output=True, text=True); v = json.loads((D/"verdict.json").read_text()) if (D/"verdict.json").exists() else dict(works=False, checks={}, error=(r.stdout+r.stderr)[-300:], not_checked=[])
    subprocess.run([KICAD+"/MacOS/kicad-cli", "pcb", "render", "--side", "top", "-o", str(D/"board.png"), str(f)], capture_output=True); (D/"layout.json").unlink()
    own = [] if m["open"] else [(n, x, ok) for n, x, ok in B.specs(m) if n in ("Hottest part", "Noise on voltage sensing", "Copper carries the current")]; ok = v["works"] and bool(own) and all(o[2] for o in own); mark = lambda k: "Pass" if k else "**FAIL**"; val = __import__("export_layout").values(b)
    e = {} if m["open"] else B.efficiency_vector(b, m); W = [f"# {vin:g} V in, {vout:g} V out, {amps:g} A\n", f"**{'Works in simulation' if ok else 'DOES NOT PASS: do not use this board'}**\n", "![Board](board.png)\n" if (D/"board.png").exists() else "", f"Board file: [{f.name}]({f.name}), {b.W} x {b.H} mm, two layers.\n",
        "## Outside tools (KiCad, FastHenry, ngspice)\n", "| Check | Result | |\n|---|---|---|"]+[f"| {k} | {x} | {mark(o)} |" for k, (o, x) in v["checks"].items()]+([f"\nThe outside check did not finish: {v['error']}"] if "error" in v else [])
    W += ["\n## Checked only by the project's own model\n", "| Check | Result | |\n|---|---|---|"]+[f"| {n} | {x} | {mark(o)} |" for n, x, o in own]
    if e: W += ["\n## Efficiency\n", f"Estimated power lost: {m['loss']:.2f} W, so about {100*vout*amps/(vout*amps+m['loss']):.0f}% of the input power reaches the load.\n", "| Figure | Out of 100 |\n|---|---|"]+[f"| {k.replace('_', ' ').capitalize()} | {100*x:.0f} |" for k, x in e.items()]
    W += ["\n## Parts to size for this request\n", f"Coil {val['L1']}H, sensing resistors {val['RT']} and {val['RB']}.\n", "## Before you build it\n", "This is a simulation result. The controller is a generic part with assumed values, so a real chip and real parts must be chosen and the layout reviewed by an engineer first.", "Not checked by the outside tools: "+", ".join(v["not_checked"])+"."]
    (D/"report.md").write_text("\n".join(W)+"\n"); (D/"result.json").write_text(json.dumps(dict(asked=dict(input_V=vin, output_V=vout, load_A=amps), works=bool(ok), outside_works=bool(v["works"]), own_checks_pass=bool(own) and all(o[2] for o in own), training_score=s, layout_s=round(t1-t, 1), check_s=round(time.time()-t1, 1), efficiency=e), indent=1))
    if w: print((w.communicate()[0].strip().splitlines() or [""])[-1], flush=True)
    if show: import show as S; S.play(b, L, f"{vin:g} V in, {vout:g} V out, {amps:g} A", .35, )
    return D, ok, v
if __name__ == "__main__":
    a = sys.argv[1:]; sh = "--show" in a; wa = "--watch" in a; tries = int(a[a.index("--tries")+1]) if "--tries" in a else 64; txt = " ".join(x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i-1] != "--tries"))
    try: vin, vout, amps, size, extra = read_request(txt)
    except Unclear as e: sys.exit(f"{e}\nExample: \"12 V in, 3.3 V out, 2 A\"")
    print(f"I read this as: {vin:g} V in, {vout:g} V out, {amps:g} A"+(f", {size[0]:g} x {size[1]:g} mm" if size else "")); 
    if extra: print("Ignored, because this tool cannot act on it:", ", ".join(extra))
    p = in_range(vin, vout, amps, size)
    if p: sys.exit("I can't make this board: "+"; ".join(p)+".")
    D, ok, v = make(vin, vout, amps, size, tries, show=sh, watch=wa)
    for k, (o, x) in v["checks"].items(): print(f"  {'PASS' if o else 'FAIL'}  {k:42s} {x}")
    print("RESULT:", "works in simulation" if ok else "does not pass; do not use this board"); print("Files:", D)
