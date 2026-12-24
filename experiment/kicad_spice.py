"""Independent checks of chosen layouts.
  python kicad_spice.py boards      (KiCad's bundled python) write .kicad_pcb files, then DRC them with kicad-cli
  python kicad_spice.py spice       solve the same RLC netlist in ngspice and compare with the Woodbury result
"""
import sys, json, subprocess, pathlib, re
HERE = pathlib.Path(__file__).parent; OUT = HERE/"results"/"kicad"; OUT.mkdir(parents=True, exist_ok=True)
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"

def boards():
    import pcbnew as k
    mm = k.FromMM; L = json.load(open(HERE/"results"/"layouts.json")); summary = {}
    for name, l in L.items():
        b = k.CreateEmptyBoard(); b.SetCopperLayerCount(4)
        nets = {}
        for i, n in enumerate(("VDD", "GND"), 1): nets[n] = k.NETINFO_ITEM(b, n, i); b.Add(nets[n])
        def rect(layer, x0, y0, x1, y1, w=0.1, parent=b):
            s = k.PCB_SHAPE(parent, k.SHAPE_T_RECT); s.SetStart(k.VECTOR2I(mm(x0), mm(y0))); s.SetEnd(k.VECTOR2I(mm(x1), mm(y1)))
            s.SetLayer(layer); s.SetWidth(mm(w)); parent.Add(s)
        W, H = l["W"], l["H"]; rect(k.Edge_Cuts, 0, 0, W, H)
        def part(ref, x, y, hx, hy, pads):
            f = k.FOOTPRINT(b); f.SetReference(ref); f.SetPosition(k.VECTOR2I(mm(x), mm(y))); f.Reference().SetVisible(False); f.Value().SetVisible(False)
            rect(k.F_CrtYd, x-hx, y-hy, x+hx, y+hy, 0.05, f)
            for num, px, py, sx, sy, net in pads:
                p = k.PAD(f); p.SetNumber(num); p.SetAttribute(k.PAD_ATTRIB_SMD); p.SetShape(k.PAD_SHAPE_RECT); p.SetLayerSet(k.PAD.SMDMask())
                p.SetSize(k.VECTOR2I(mm(sx), mm(sy))); p.SetPosition(k.VECTOR2I(mm(px), mm(py))); p.SetNet(nets[net]); f.Add(p)
            b.Add(f)
        x0, y0, x1, y1 = l["rects"][0]
        part("U1", (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2,
             [(str(i+1), min(max(px, x0+.4), x1-.4), min(max(py, y0+.4), y1-.4), .5, .5, "VDD") for i, (px, py) in enumerate(l["pins"])])
        # keepouts are drawn on a user layer: random rectangles may overlap each other, which is not a placement error
        for r in l["rects"][1:]: rect(k.Dwgs_User, *r)
        for i, c in enumerate(l["caps"]):
            if c is None: continue
            x, y = c; part(f"C{i+1}", x, y, 1.65, .95, [("1", x-.95, y, 1.0, 1.25, "VDD"), ("2", x+.95, y, 1.0, 1.25, "GND")])
        for net, lay in (("GND", k.In1_Cu), ("VDD", k.In2_Cu)):
            z = k.ZONE(b); z.SetLayer(lay); z.SetNet(nets[net]); o = z.Outline(); o.NewOutline()
            for x, y in ((.5, .5), (W-.5, .5), (W-.5, H-.5), (.5, H-.5)): o.Append(mm(x), mm(y))
            b.Add(z)
        k.ZONE_FILLER(b).Fill(b.Zones())
        p = OUT/f"{name}.kicad_pcb"; k.SaveBoard(str(p), b)
        r = OUT/f"{name}.drc.json"; subprocess.run([CLI, "pcb", "drc", "--format", "json", "--severity-all", "-o", str(r), str(p)], capture_output=True)
        d = json.load(open(r)); t = {}
        for v in d["violations"]: t[v["type"]] = t.get(v["type"], 0)+1
        summary[name] = dict(violations=t, unconnected=len(d["unconnected_items"]))
    json.dump(summary, open(OUT/"drc_summary.json", "w"), indent=1); print(json.dumps(summary, indent=1))

def spice():
    import numpy as np, pdn
    L = json.load(open(HERE/"results"/"layouts.json")); res = {}
    freqs = pdn.FREQS[[0, 6, 12, 16, 20, 23]]; ref = 3
    for name, l in list(L.items())[:3]:
        b = pdn.make_board(l["seed"]); s = l["sites"]; errs = []
        nx, ny = pdn.NX*ref, pdn.NY*ref; dx, dy = pdn.PX/ref, pdn.PY/ref; st = pdn.Stack()
        want = pdn.direct_port_z(b, ref, s, pdn.CAP_SEQ, freqs)
        for fi, f in enumerate(freqs):           # conductor loss depends on f, so one netlist per frequency
            w = 2*np.pi*f; Rs = max(np.sqrt(w*pdn.MU0/(2*pdn.SIGMA_CU)), 1/(pdn.SIGMA_CU*st.t_cu)); Ls = pdn.MU0*st.d
            C = pdn.EPS0*st.er*dx*dy/st.d; n = lambda i, j: f"n{i*ny+j}"; t = ["pdn"]
            for i in range(nx):
                for j in range(ny):
                    t += [f"C{i}_{j} {n(i,j)} 0 {C:.12g}", f"R{i}_{j} {n(i,j)} 0 {1/(w*C*st.tand):.12g}"]
                    if i < nx-1: t += [f"Rx{i}_{j} {n(i,j)} x{i}_{j} {2*Rs*dx/dy:.12g}", f"Lx{i}_{j} x{i}_{j} {n(i+1,j)} {Ls*dx/dy:.12g}"]
                    if j < ny-1: t += [f"Ry{i}_{j} {n(i,j)} y{i}_{j} {2*Rs*dy/dx:.12g}", f"Ly{i}_{j} y{i}_{j} {n(i,j+1)} {Ls*dy/dx:.12g}"]
            v = pdn.node(ref, *b.vrm); t += [f"Rv n{v} v1 {pdn.VRM[0]}", f"Lv v1 0 {pdn.VRM[1]}"]
            zs = complex(pdn.port_series_z(ref, f, st))     # via-radius correction, as series R and L at every port
            Lm = pdn.via_L(st.h_via, st.d_via)+pdn.via_L(st.h_via+st.d, st.d_via)
            for q, (site, kind) in enumerate(zip(s, pdn.CAP_SEQ)):
                c, r, el = pdn.CAP_TYPES[kind]; nd = pdn.node(ref, *pdn.site_xy(np.array(site)))
                t += [f"Rd{q} n{nd} d{q}a {r+zs.real:.12g}", f"Ld{q} d{q}a d{q}b {el+Lm+zs.imag/w:.12g}", f"Cd{q} d{q}b 0 {c}"]
            p = pdn.node(ref, *b.pins[0]); t += [f"Iin 0 pin AC 1", f"Rpin pin pinx {zs.real:.12g}", f"Lpin pinx n{p} {zs.imag/w:.12g}", f".ac lin 1 {f:.12g} {f:.12g}", ".print ac vr(pin) vi(pin)", ".end"]
            cir = OUT/f"{name}_{fi}.cir"; cir.write_text("\n".join(t)); o = subprocess.run(["ngspice", "-b", str(cir)], capture_output=True, text=True).stdout
            m = re.search(r"^0\s+\S+\s+(\S+)\s+(\S+)\s*$", o, re.M); z = abs(complex(float(m[1].strip(',')), float(m[2]))); cir.unlink()
            errs.append(dict(freq=f, spice=z, model=float(want[fi, 0]), rel_err=abs(z/want[fi, 0]-1)))
        res[name] = errs; print(name, "max rel err", max(e["rel_err"] for e in errs))
    json.dump(res, open(OUT/"spice_check.json", "w"), indent=1)

if __name__ == "__main__": globals()[sys.argv[1]]()
