"""Run with KiCad's Python. Writes the starting picture for the live view: the finished board with its tracks removed and its parts parked beside it.
usage: park.py FINISHED.kicad_pcb OUT.kicad_pcb"""
import sys, pcbnew as k
b = k.LoadBoard(sys.argv[1]); mm = k.FromMM; e = b.GetBoardEdgesBoundingBox(); x, y, col = e.GetRight()+mm(4), e.GetTop(), 0
for t in list(b.GetTracks())+list(b.Zones()): b.Delete(t)
for f in sorted((f for f in b.GetFootprints() if f.GetReference() not in ("J1", "J2")), key=lambda f: f.GetReference()):
    h = f.GetBoundingBox(False)
    if y+h.GetHeight() > e.GetBottom(): x, y, col = x+col+mm(1), e.GetTop(), 0
    f.SetPosition(f.GetPosition()+k.VECTOR2I(int(x-h.GetLeft()), int(y-h.GetTop()))); y += h.GetHeight()+mm(1); col = max(col, h.GetWidth())
k.SaveBoard(sys.argv[2], b)
