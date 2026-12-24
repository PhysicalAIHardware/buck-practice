"""Run with KiCad's python: one compliant and one violating board; checks KiCad fires each generated rule only where intended."""
import pcbnew as k, subprocess, json, pathlib, sys, re
H = pathlib.Path(__file__).parents[1]; O = H/"experiment"/"results"/"dru_test"; O.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(H/"tools")); import to_kicad_dru as T
mm = k.FromMM; V = lambda x, y: k.VECTOR2I(mm(x), mm(y))
def make(name, bad):
    b = k.CreateEmptyBoard(); b.SetCopperLayerCount(4); nets = {}
    for i, n in enumerate(("TX_P", "TX_N", "RX_P", "SIG"), 1): nets[n] = k.NETINFO_ITEM(b, "/"+n, i); b.Add(nets[n])
    s = k.PCB_SHAPE(b, k.SHAPE_T_RECT); s.SetStart(V(0, 0)); s.SetEnd(V(120, 40)); s.SetLayer(k.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    def tr(net, pts):
        for a, c in zip(pts, pts[1:]): t = k.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(.1524)); t.SetLayer(k.F_Cu); t.SetNet(nets[net]); b.Add(t)
    def via(net, x, y): v = k.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(mm(.3)); v.SetWidth(mm(.6)); v.SetNet(nets[net]); b.Add(v)
    if bad:
        tr("TX_P", [(5, 10), (105, 10), (105, 20)]); tr("RX_P", [(5, 10.5), (100, 10.5)]); tr("SIG", [(5, 9.6), (100, 9.6)]); tr("TX_N", [(5, .4), (60, .4)])
        [via("TX_P", x, 10) for x in (20, 40, 60)]
    else:
        tr("TX_P", [(5, 10), (40, 10), (45, 15)]); tr("RX_P", [(5, 12), (38, 12)]); tr("SIG", [(5, 8), (40, 8)]); via("TX_P", 20, 10)
    p = O/f"{name}.kicad_pcb"; k.SaveBoard(str(p), b)
    pro = json.load(open(O/f"{name}.kicad_pro")) if (O/f"{name}.kicad_pro").exists() else {}
    base = dict(bus_width=12, clearance=.1, diff_pair_gap=.2, diff_pair_via_gap=.25, diff_pair_width=.15, line_style=0, microvia_diameter=.3, microvia_drill=.1, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", track_width=.15, via_diameter=.6, via_drill=.3, wire_width=6)
    pro["net_settings"] = dict(classes=[dict(base, name="Default", priority=2147483647), dict(base, name="HS_USB3", priority=0)], meta=dict(version=4), net_colors=None, netclass_assignments=None, netclass_patterns=[dict(netclass="HS_USB3", pattern="/TX_*"), dict(netclass="HS_USB3", pattern="/RX_*")])
    pro.setdefault("meta", dict(filename=f"{name}.kicad_pro", version=3)); json.dump(pro, open(O/f"{name}.kicad_pro", "w")); (O/f"{name}.kicad_dru").write_text(T.render(canary=True))
    r = O/f"{name}.json"; q = subprocess.run(["/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", str(r), str(p)], capture_output=True, text=True)
    d = json.load(open(r)); hit = {}
    for v in d["violations"]:
        m = re.search(r"rule '((?:TL|ECSS|MIX)-\d+|CANARY)", v["description"]); key = m[1] if m else "builtin:"+v["type"]; hit[key] = hit.get(key, 0)+1
    print(name, q.stderr.strip()[:300], hit); return hit
good, bad = make("compliant", False), make("violating", True)
assert "CANARY" in good and "CANARY" in bad, "rule file was not loaded"
want = {r[0] for r in T.RULES}; print("fired on violating board:", sorted(want & set(bad)), "| not fired:", sorted(want-set(bad)), "| false alarms on compliant board:", sorted(want & set(good)))
json.dump(dict(violating=bad, compliant=good), open(O/"summary.json", "w"), indent=1)
