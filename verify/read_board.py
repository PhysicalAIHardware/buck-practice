"""KiCad's Python: board file -> plain copper description. Everything comes from the .kicad_pcb file. usage: read_board.py BOARD OUT GRID"""
import sys, json, pcbnew as k
b = k.LoadBoard(sys.argv[1]); mm = lambda v: v/1e6; g = float(sys.argv[3]); o = dict(pads=[], tracks=[], vias=[])
for f in b.GetFootprints():
    for p in f.Pads(): c, s = p.GetPosition(), p.GetBoundingBox(); o["pads"].append(dict(ref=f.GetReference(), num=p.GetNumber(), value=f.GetValue(), net=p.GetNetname(), x=mm(c.x), y=mm(c.y), w=mm(s.GetWidth()), h=mm(s.GetHeight())))
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": o["vias"].append(dict(x=mm(t.GetPosition().x), y=mm(t.GetPosition().y), drill=mm(t.GetDrill()), net=t.GetNetname()))
    else: a, c = t.GetStart(), t.GetEnd(); o["tracks"].append(dict(x0=mm(a.x), y0=mm(a.y), x1=mm(c.x), y1=mm(c.y), w=mm(t.GetWidth()), layer=0 if t.GetLayer() == k.F_Cu else 1, net=t.GetNetname()))
e = b.GetBoardEdgesBoundingBox(); x0, y0 = mm(e.GetX()), mm(e.GetY()); W, H = round(mm(e.GetWidth())), round(mm(e.GetHeight())); o.update(x0=x0, y0=y0, W=W, H=H, thick=mm(b.GetDesignSettings().GetBoardThickness()))
z = [q for q in b.Zones() if q.GetNetname() == "GND"][0]; poly = z.GetFilledPolysList(k.B_Cu); nx, ny = round((W-1.2)/g), round((H-1.2)/g); o["plane"] = dict(x0=x0+.6, y0=y0+.6, x1=x0+W-.6, y1=y0+H-.6, nx=nx, ny=ny)
o["holes"] = [[i, j] for i in range(nx+1) for j in range(ny+1) if not poly.Contains(k.VECTOR2I(k.FromMM(x0+.6+(W-1.2)*i/nx), k.FromMM(y0+.6+(H-1.2)*j/ny)))]
json.dump(o, open(sys.argv[2], "w"))
