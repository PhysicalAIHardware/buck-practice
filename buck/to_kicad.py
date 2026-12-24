"""Run with KiCad's Python. usage: to_kicad.py layouts.json OUTDIR"""
import sys, json, pathlib, pcbnew as k
mm = k.FromMM; V = lambda x, y: k.VECTOR2I(mm(x+20), mm(y+20)); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
VAL = {"U1": "BUCK_GENERIC", "L1": "10u", "CIN1": "10u", "CIN2": "100n", "CO1": "22u", "CO2": "22u", "CB": "100n", "D1": "SCHOTTKY", "RT": "31k6", "RB": "10k", "CSS": "10n", "REN": "100k", "J1": "12V_IN", "J2": "3V3_OUT"}
for l in json.load(open(sys.argv[1])):
    b = k.BOARD(); b.SetCopperLayerCount(2); s = b.GetDesignSettings(); s.SetBoardThickness(mm(1.57)); s.m_TrackMinWidth = mm(.2); s.m_MinClearance = mm(.2); s.m_ViasMinSize = mm(.6); s.m_MinThroughDrill = mm(.3); s.m_CopperEdgeClearance = mm(.25)
    s.m_NetSettings.GetDefaultNetclass().SetClearance(mm(.2)); N = {}
    for n in sorted({p["net"] for q in l["parts"] for p in q["pads"]}): N[n] = k.NETINFO_ITEM(b, n); b.Add(N[n])
    e = k.PCB_SHAPE(b, k.SHAPE_T_RECT); e.SetStart(V(0, 0)); e.SetEnd(V(l["W"], l["H"])); e.SetLayer(k.Edge_Cuts); e.SetWidth(mm(.1)); b.Add(e)
    for q in l["parts"]:
        f = k.FOOTPRINT(b); f.SetReference(q["ref"]); f.SetValue({**VAL, **l.get("values", {})}[q["ref"]]); f.SetPosition(V(q["x"], q["y"])); f.SetAttributes(k.FP_SMD)
        for t, sz in ((f.Reference(), .8), (f.Value(), .5)): t.SetTextSize(k.VECTOR2I(mm(sz), mm(sz))); t.SetTextThickness(mm(.1)); t.SetLayer(k.F_Fab); t.SetPosition(V(q["x"], q["y"]))
        f.Value().SetVisible(False)
        for lay, d in ((k.F_CrtYd, 0), (k.F_Fab, .25)):
            r = k.PCB_SHAPE(f, k.SHAPE_T_RECT); r.SetStart(V(q["x"]-q["w"]/2+d, q["y"]-q["h"]/2+d)); r.SetEnd(V(q["x"]+q["w"]/2-d, q["y"]+q["h"]/2-d)); r.SetLayer(lay); r.SetWidth(mm(.05)); f.Add(r)
        for i, p in enumerate(q["pads"], 1):
            a = k.PAD(f); a.SetNumber(str(i)); a.SetAttribute(k.PAD_ATTRIB_SMD); a.SetShape(k.PAD_SHAPE_RECT); a.SetLayerSet(k.PAD.SMDMask()); a.SetSize(k.VECTOR2I(mm(p["w"]), mm(p["h"]))); a.SetPosition(V(p["x"], p["y"])); a.SetNet(N[p["net"]]); f.Add(a)
        b.Add(f)
    for x0, y0, x1, y1, w, lay, n in l["tracks"]:
        t = k.PCB_TRACK(b); t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1)); t.SetWidth(mm(w)); t.SetLayer(k.B_Cu if lay else k.F_Cu); t.SetNet(N[n]); b.Add(t)
    for x, y, n in l["vias"]:
        v = k.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(N[n]); b.Add(v)
    z = k.ZONE(b); z.SetLayer(k.B_Cu); z.SetNet(N["GND"]); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.25)); z.SetPadConnection(k.ZONE_CONNECTION_FULL); o = z.Outline(); o.NewOutline()
    for x, y in ((.55, .55), (l["W"]-.55, .55), (l["W"]-.55, l["H"]-.55), (.55, l["H"]-.55)): p = V(x, y); o.Append(p.x, p.y)
    b.Add(z); b.BuildConnectivity(); k.ZONE_FILLER(b).Fill(b.Zones()); k.SaveBoard(str(OUT/(l["name"]+".kicad_pcb")), b)
