#!/usr/bin/env python3
"""Independent board check. Input: a finished .kicad_pcb file and what was asked for (volts in, volts out, amps). Imports nothing from the training code.
  KiCad      judges whether the board can be made (design-rule check, all connections)
  FastHenry  computes resistance, inductance and all magnetic coupling of the copper
  ngspice    simulates the converter with that copper
Limits come from limits_v2.json. Coil and resistor values are read from the board file. Other part values are the same ASSUMED values used in training: this checks the layout, not the parts.
usage: verify.py BOARD.kicad_pcb LOAD_AMPS [INPUT_V OUTPUT_V] [--json OUT]"""
import sys, json, subprocess, tempfile, pathlib, math, re, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; APP = "/Applications/KiCad/KiCad.app/Contents"; CLI = APP+"/MacOS/kicad-cli"; KPY = APP+"/Frameworks/Python.framework/Versions/Current/bin/python3"
FH = HERE/"outside/FastHenry2/bin/fasthenry"; LIM = json.loads((HERE/"limits_v2.json").read_text())
PORTS = {"VIN": ("nbody_J1", ["nbody_CIN1", "nbody_CIN2", "nbody_U1"]), "SW": ("npad_U1_8", ["nbody_L1", "nbody_D1"]), "VOUT": ("npad_L1_2", ["nbody_J2", "nbody_CO1", "nbody_CO2", "npad_RT_1"])}
# current also crosses the part bodies; without them no loop closes and magnetic pickup is not defined. (from pad, to pad, width mm)
BODY = {"J1": ("1", "2", 2.), "CIN1": ("1", "2", 1.6), "CIN2": ("1", "2", .8), "U1": ("2", "8", .6), "D1": ("1", "2", 2.), "L1": ("1", "2", 3.), "CO1": ("1", "2", 1.6), "CO2": ("1", "2", 1.6), "J2": ("1", "2", 2.)}; ZB = .6
GPADS = [("J1", "2"), ("CIN1", "2"), ("CIN2", "2"), ("D1", "2"), ("CO1", "2"), ("CO2", "2"), ("J2", "2")]

def limits(vin, vout):
    return dict(vout_min_V=vout*(1-LIM["vout_tolerance"]), vout_max_V=vout*(1+LIM["vout_tolerance"]), ripple_max_mV=1e3*vout*LIM["ripple_fraction_of_vout"], spike_max_V=next(r["spike_max_V"] for r in LIM["chip_rating"] if vin <= r["input_up_to_V"]))
def number(t):
    m = re.fullmatch(r"(\d+)([kM])(\d+)", t)  # "31k6" means 31.6k
    if m: t = f"{m[1]}.{m[3]}{m[2]}"
    m = re.fullmatch(r"([\d.]+)([ukMnm]?)", t)
    return float(m[1])*{"": 1, "u": 1e-6, "n": 1e-9, "m": 1e-3, "k": 1e3, "M": 1e6}[m[2]]
def parts(cu):
    """Coil size and the output voltage set by the two sensing resistors (0.8 V reference, assumed), from the values written on the board."""
    v = {p["ref"]: p["value"] for p in cu["pads"]}; L = number(v["L1"]); return dict(L=L, dcr=4e3*L, vset=.8*(1+number(v["RT"])/number(v["RB"])))

def manufacturable(board, tmp):
    r = tmp/"drc.json"; subprocess.run([CLI, "pcb", "drc", "--format", "json", "--severity-error", "-o", str(r), str(board)], check=True, capture_output=True)
    d = json.loads(r.read_text()); return len(d["violations"]), len(d["unconnected_items"]), sorted({v["type"] for v in d["violations"]})

def fasthenry(board, tmp, grid=1.0):
    subprocess.run([KPY, str(HERE/"read_board.py"), str(board), str(tmp/"cu.json"), str(grid)], check=True, capture_output=True); c = json.loads((tmp/"cu.json").read_text())
    zb, t = -(c["thick"]-.035), .035; L = ["* copper from "+board.name, ".units mm", ".default sigma=5.0e4 nhinc=1"]; node, eq, ns = {}, [], [0]; pl = c["plane"]
    pn = lambda x, y: "gp%d_%d" % (round((x-pl["x0"])/(pl["x1"]-pl["x0"])*pl["nx"]), round((y-pl["y0"])/(pl["y1"]-pl["y0"])*pl["ny"])); pnode = {}
    def plane_node(x, y):           # nearest plane mesh point that KiCad filled with copper
        i0, j0 = (x-pl["x0"])/(pl["x1"]-pl["x0"])*pl["nx"], (y-pl["y0"])/(pl["y1"]-pl["y0"])*pl["ny"]
        i, j = min(((i, j) for i in range(max(0, int(i0)-3), min(pl["nx"], int(i0)+4)+1) for j in range(max(0, int(j0)-3), min(pl["ny"], int(j0)+4)+1) if (i, j) not in holes), key=lambda q: (q[0]-i0)**2+(q[1]-j0)**2); pnode[(i, j)] = f"npl{i}_{j}"; return pnode[(i, j)]
    holes = {tuple(h) for h in c["holes"]}; pads = {(p["ref"], p["num"]): p for p in c["pads"]}; body = []
    for (r, n), p in pads.items():
        if p["net"] in PORTS or p["net"] == "GND": body.append(f"npad_{r}_{n} x={p['x']:.4f} y={p['y']:.4f} z=0")
    for r, (a, b, w) in BODY.items():
        p, q = pads[(r, a)], pads[(r, b)]; body += [f"nup_{r} x={p['x']:.4f} y={p['y']:.4f} z={ZB}", f"nov_{r} x={q['x']:.4f} y={q['y']:.4f} z={ZB}", f"nbody_{r} x={q['x']:.4f} y={q['y']:.4f} z=0.02",
                 f"EA{r} npad_{r}_{a} nup_{r} w={w} h=.1", f"EB{r} nup_{r} nov_{r} w={w} h=.1 nwinc=3", f"EC{r} nov_{r} nbody_{r} w={w} h=.1"]
    def nd(l, x, y, net):
        k = (l, round(x*20), round(y*20), net)
        if k not in node:
            node[k] = f"n{len(node)}"; body.append(f"{node[k]} x={x:.4f} y={y:.4f} z={0 if l == 0 else zb}")
            if l == 0:
                for (r, n), p in pads.items():
                    if p["net"] == net and abs(x-p["x"]) <= p["w"]/2-.02 and abs(y-p["y"]) <= p["h"]/2-.02: eq.append((f"npad_{r}_{n}", node[k])); break
        return node[k]
    T = [t for t in c["tracks"] if t["net"] in PORTS or t["net"] == "GND"]; pts = {}
    for q in T: pts.setdefault((q["layer"], q["net"]), set()).update([(q["x0"], q["y0"]), (q["x1"], q["y1"])])
    for v in c["vias"]:
        for l in (0, 1): pts.setdefault((l, v["net"]), set()).add((v["x"], v["y"]))
    for q in T:                     # split at junctions
        dx, dy = q["x1"]-q["x0"], q["y1"]-q["y0"]; l2 = dx*dx+dy*dy
        if l2 < 1e-9: continue
        s = {0., 1.}
        for x, y in pts[(q["layer"], q["net"])]:
            u = ((x-q["x0"])*dx+(y-q["y0"])*dy)/l2
            if 1e-6 < u < 1-1e-6 and math.hypot(x-q["x0"]-u*dx, y-q["y0"]-u*dy) < .02: s.add(u)
        s = sorted(s)
        for a, b in zip(s, s[1:]):
            n1, n2 = nd(q["layer"], q["x0"]+a*dx, q["y0"]+a*dy, q["net"]), nd(q["layer"], q["x0"]+b*dx, q["y0"]+b*dy, q["net"]); ns[0] += 1
            body.append(f"E{ns[0]} {n1} {n2} w={q['w']:.3f} h={t} nwinc={3 if q['w'] >= 1 else 1}")
    ep = pads[("U1", "9")]
    for v in c["vias"]:
        if v["net"] not in PORTS and v["net"] != "GND": continue
        top = nd(0, v["x"], v["y"], v["net"]); d = v["drill"]*.75; ns[0] += 1
        if v["net"] == "GND": bot = f"nb{ns[0]}"; body.append(f"{bot} x={v['x']:.4f} y={v['y']:.4f} z={zb}"); eq.append((plane_node(v["x"], v["y"]), bot))
        else: bot = nd(1, v["x"], v["y"], v["net"])
        body.append(f"E{ns[0]} {top} {bot} w={d:.3f} h={d:.3f} nwinc=1")
    ref = plane_node(ep["x"], ep["y"]); g = [f"g1 x1={pl['x0']} y1={pl['y0']} z1={zb} x2={pl['x1']} y2={pl['y0']} z2={zb} x3={pl['x1']} y3={pl['y1']} z3={zb} thick={t} seg1={pl['nx']} seg2={pl['ny']} sigma=5.0e4"]
    xy = lambda i, j: (pl["x0"]+(pl["x1"]-pl["x0"])*i/pl["nx"], pl["y0"]+(pl["y1"]-pl["y0"])*j/pl["ny"])
    for (i, j), n in pnode.items(): g.append("+ %s (%.4f,%.4f,%.4f)" % (n, *xy(i, j), zb))
    for i, j in sorted(holes): g.append("+ hole point (%.4f,%.4f,%.4f)" % (*xy(i, j), zb))
    L += g+body+[f".equiv {a} {b}" for a, b in eq]; P = [(net, r, q) for net, (r, qs) in PORTS.items() for q in qs]+[("GND", f"npad_{r}_{n}", ref) for r, n in GPADS]
    L += [f".external {a} {b}" for _, a, b in P]+[".freq fmin=1e4 fmax=1e8 ndec=0.25", ".end"]; (tmp/"b.inp").write_text("\n".join(L)+"\n")
    r = subprocess.run([str(FH), "b.inp"], cwd=tmp, capture_output=True, text=True); f = tmp/"Zc.mat"
    if not f.exists(): raise RuntimeError("FastHenry failed: "+(r.stdout+r.stderr)[-600:])
    M = {}
    for q in re.split(r"Impedance matrix for frequency = ", f.read_text())[1:]:
        h, *rows = q.strip().split("\n"); num = [[complex(float(a), float(b)) for a, b in re.findall(r"(\S+)\s+([+-]\S+)j", w)] for w in rows[:len(P)]]; M[float(h.split()[0])] = np.array(num)
    if not M: raise RuntimeError("FastHenry gave no answer")
    lo, hi = min(M), max(M); R, X = M[lo].real, M[hi].imag/(2*math.pi*hi); R, X = (R+R.T)/2, (X+X.T)/2
    if np.linalg.eigvalsh(X).min() <= 0 or np.linalg.eigvalsh(R).min() <= 0: raise RuntimeError("FastHenry result is not physical (negative energy); no verdict")
    return P, R, X

def netlist(P, R, X, I, d, i0, v0, periods, out, vin, pv):
    T = 2e-6; n = len(P); o = ["buck with FastHenry copper"]
    for i, (_, a, b) in enumerate(P):
        o += [f"Vs{i} {a} s{i}a 0", f"L{i} s{i}a s{i}b {X[i,i]:.6g}", f"R{i} s{i}b s{i}c {max(R[i,i], 1e-6):.6g}"]; js = [j for j in range(n) if j != i and abs(R[i, j]) > 1e-7]; p = f"s{i}c"
        for k, j in enumerate(js): q = b if k == len(js)-1 else f"s{i}h{k}"; o.append(f"H{i}_{j} {p} {q} Vs{j} {R[i,j]:.6g}"); p = q
        if not js: o.append(f"Rz{i} {p} {b} 1e-6")
    for i in range(n):
        for j in range(i):
            k = X[i, j]/math.sqrt(X[i, i]*X[j, j])
            if abs(k) > 1e-3: o.append(f"K{i}_{j} L{i} L{j} {k:.6g}")
    ref = P[-1][2]; o += [f"Vref {ref} 0 0", f"Vin vsrc npad_J1_2 {vin}", "Lsrc vsrc vs2 100n ic=%g" % (I*d), "Rsrc vs2 nbody_J1 20m"]
    for r, C, esr, esl, v in (("CIN1", 6e-6, 4e-3, .3e-9, vin-.02*I*d), ("CIN2", 90e-9, 20e-3, .2e-9, vin-.02*I*d), ("CO1", 15e-6, 3e-3, .3e-9, v0), ("CO2", 15e-6, 3e-3, .3e-9, v0)): o += [f"Rc{r} nbody_{r} c{r}a {esr}", f"Lc{r} c{r}a c{r}b {esl}", f"Cc{r} c{r}b npad_{r}_2 {C} ic={v:.6g}"]
    o += ["Rpv nbody_U1 vda 4m", "Lpv vda vdie .5n", "Rps sdie sda 4m", "Lps sda npad_U1_8 .5n", "Coss sdie 0 60p", "Rpd nbody_D1 kda 2m", "Lpd kda kdie .5n", "Cj kdie npad_D1_2 250p", "Dd npad_D1_2 kdie dsch", ".model dsch D(is=2e-6 n=1.05 rs=30m)",
          f"Vg g 0 pulse(0 1 0 12n 12n {d*T-12e-9:.6g} {T})", "Gsw vdie sdie cur='V(vdie,sdie)*(1e-7+pwr(max(0,min(1,V(g))),3)/0.08)'", f"Lout nbody_L1 lx {pv['L']:.6g} ic={i0:.6g}", f"Rdcr lx lxs {pv['dcr']:.6g}", "Vil lxs npad_L1_2 0", f"Rload nbody_J2 npad_J2_2 {pv['vset']/I:.6g}"]
    keep = "v(npad_RT_1) v(nbody_J2) v(npad_J2_2) v(sdie) v(vdie) v(kdie) v(npad_D1_2) i(Vil) v(cco1b) v(npad_co1_2)"
    o += [".options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-5 rshunt=1e9", f".save {keep}", f".tran 1n {periods*T:.6g} 0 2n uic", ".control", "run", "set wr_singlescale", "set numdgt=8", f"wrdata {out} {keep}", "quit", ".endc", ".end"]; return "\n".join(o)+"\n"

def spice(P, R, X, I, x, tmp, tag, vin, pv, periods=12):
    f = tmp/f"{tag}.cir"; w = tmp/f"{tag}.dat"; f.write_text(netlist(P, R, X, I, *x, periods, w.name, vin, pv)); r = subprocess.run(["ngspice", "-b", f.name], cwd=tmp, capture_output=True, text=True, timeout=240)
    if not w.exists(): raise RuntimeError("ngspice failed: "+(r.stdout+r.stderr)[-800:])
    a = np.loadtxt(w); T = 2e-6; t = a[:, 0]
    if t[-1] < periods*T*.999: raise RuntimeError("ngspice stopped early")
    m = t >= (periods-1)*T; q = a[m]; av = lambda y: float(np.trapezoid(y, q[:, 0])/(q[-1, 0]-q[0, 0])); g = [np.array([q[0, 8], (q[0, 9]-q[0, 10])]), np.array([q[-1, 8], q[-1, 9]-q[-1, 10]])]
    return np.array([av(q[:, 1])-pv['vset'], g[1][0]-g[0][0], (g[1][1]-g[0][1])*20]), q, av

def simulate(P, R, X, I, tmp, vin, pv):
    """Finds the repeating cycle (duty, coil current, output charge) by a Newton step on ngspice runs, then measures it."""
    vo = pv["vset"]; x = np.array([(vo+.45+.05*I)/vin, I-vo*(1-vo/vin)/(2*pv["L"]*5e5), vo]); st = np.array([.004, .15, .02])
    for it in range(3):
        with ThreadPoolExecutor(4) as ex: r = list(ex.map(lambda a: spice(P, R, X, I, *a, vin, pv), [(x+st*(np.arange(3) == k), tmp, f"n{it}{k}") for k in range(-1, 3)]))
        if np.abs(r[0][0]).max() < .004: break
        J = np.array([(r[k+1][0]-r[0][0])/st[k] for k in range(3)]).T; x = x-np.linalg.solve(J, r[0][0]); st = st/3
    f, q, av = r[0]; vo = q[:, 2]-q[:, 3]
    return dict(vout=av(vo), ripple=float(np.ptp(vo)*1e3), spike=float(max(q[:, 4].max(), (q[:, 5]-q[:, 4]).max(), (q[:, 6]-q[:, 7]).max())), residual=float(np.abs(f).max()), wave=q[:, [0, 4]])

def right_circuit(cu):
    """The board must still be the agreed circuit: every part present, every pad on its agreed connection."""
    want = {tuple(q) for q in json.loads((HERE/"circuit.json").read_text())["pads"]}; got = {(p["ref"], p["num"], p["net"]) for p in cu["pads"]}; return want == got, f"{len(want-got)} missing or changed, {len(got-want)} extra"

MESH = LIM["mesh_sizes_mm"]
def verify(board, I, vin=12., vout=3.3, grid=None, conditions=None, stop_early=False):
    """conditions: list of (name, input volts, load amps); default is the requested input at full load."""
    lim = limits(vin, vout); board = pathlib.Path(board).resolve(); o = dict(board=board.name, file_sha256=hashlib.sha256(board.read_bytes()).hexdigest()[:16], limits_sha256=hashlib.sha256((HERE/"limits_v2.json").read_bytes()).hexdigest()[:16], asked=dict(input_V=vin, output_V=vout, load_A=I), measured={})
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); v, u, kinds = manufacturable(board, d); o["checks"] = {"KiCad: can be made": [v == 0, f"{v} rule errors {kinds or ''}".strip()], "KiCad: all connected": [u == 0, f"{u} missing"]}
        if u == 0:
            FHR = []
            for g in ([grid] if grid else MESH):
                e = d/f"m{g}"; e.mkdir()
                try: FHR.append((g, e, *fasthenry(board, e, g)))
                except RuntimeError as err: o.setdefault("mesh_sizes_without_answer", {})[str(g)] = str(err)[:120]
            if len(FHR) < (1 if grid else 2): raise RuntimeError("fewer than two mesh sizes gave a valid answer")
            cu = json.loads((e/"cu.json").read_text()); pv = parts(cu); o["checks"]["KiCad: agreed circuit"] = list(right_circuit(cu)); o["checks"]["Resistors set the asked voltage"] = [abs(pv["vset"]/vout-1) <= .005, f"{pv['vset']:.3f} V"]
            for name, v_, amps in conditions or [("", vin, I)]:
                with ThreadPoolExecutor(3) as ex: Z = list(ex.map(lambda q: simulate(q[2], q[3], q[4], amps, q[1], v_, pv), FHR))
                w = Z[0].pop("wave"); [z.pop("wave", None) for z in Z]; bad = max(Z, key=lambda z: abs(z["vout"]/vout-1)); s = dict(vout=bad["vout"], ripple=max(z["ripple"] for z in Z), spike=max(z["spike"] for z in Z), residual=max(z["residual"] for z in Z), ripple_by_mesh=[round(z["ripple"], 1) for z in Z]); o["measured"][name or "rated"] = s; ok = s["residual"] < .02; tag = f" ({name})" if name else ""
                o["checks"].update({"ngspice: output voltage"+tag: [ok and lim["vout_min_V"] <= s["vout"] <= lim["vout_max_V"], f"{s['vout']:.3f} V"], "ngspice: output steadiness"+tag: [ok and s["ripple"] <= lim["ripple_max_mV"], f"{s['ripple']:.1f} mV"], "ngspice: voltage spikes"+tag: [ok and s["spike"] <= lim["spike_max_V"], f"{s['spike']:.1f} V"]}); o.setdefault("wave", w[::max(1, len(w)//600)].tolist())
                if not ok: o["warning"] = "simulation did not settle"
                if stop_early and not all(c[0] for c in o["checks"].values()): break
    o["checks"] = {k: [bool(a), t] for k, (a, t) in o["checks"].items()}; o["works"] = all(c[0] for c in o["checks"].values()) and bool(o["measured"]); o["not_checked"] = ["part temperature", "noise picked up by the voltage-sensing line", "stability of the voltage control", "radio interference", "real part values and tolerances"]; return o
if __name__ == "__main__":
    a = [q for i, q in enumerate(sys.argv) if q != "--json" and sys.argv[i-1] != "--json"]; r = verify(a[1], *map(float, a[2:5])); print(f"\n{r['board']}, asked for {r['asked']}")
    for k, (ok, t) in r["checks"].items(): print(f"  {'PASS' if ok else 'FAIL'}  {k:30s} {t}")
    print("  RESULT:", "WORKS (in simulation)" if r["works"] else "DOES NOT PASS"); print("  Not checked:", ", ".join(r["not_checked"]))
    if "--json" in sys.argv: pathlib.Path(sys.argv[sys.argv.index("--json")+1]).write_text(json.dumps(r))
