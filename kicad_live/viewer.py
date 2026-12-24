#!/usr/bin/env python3
"""Replays a finished board in the KiCad window: the policy's parts one by one, then the tracks, then the ground layer.
usage: viewer.py FINISHED.kicad_pcb [SECONDS=12]

It only ever writes to its own copy, boards/live/live_view.kicad_pcb, and refuses to act if KiCad has any other board open.
The finished board is never opened for writing, so the outside check always grades an untouched file."""
import sys, re, ast, time, shutil, subprocess, pathlib
import kipy
from kipy.geometry import Vector2
ROOT = pathlib.Path(__file__).resolve().parent.parent; LIVE = ROOT/"boards/live/live_view.kicad_pcb"; APP = "/Applications/KiCad/KiCad.app/Contents"; KPY = APP+"/Frameworks/Python.framework/Versions/Current/bin/python3"
class CannotShow(Exception): pass

def policy_order():
    """The fixed order the policy places parts in, read from the board model."""
    return ast.literal_eval(re.search(r"^MOV\s*=\s*(\[[^\]]*\])", (ROOT/"buck/buck.py").read_text(), re.M)[1])
def connect():
    try: k = kipy.KiCad(timeout_ms=8000); k.ping(); return k
    except Exception: return None
def is_live(b): return pathlib.Path(b.document.project.path, b.document.board_filename).resolve() == LIVE.resolve()
def running(): return any(subprocess.run(["pgrep", "-x", n], capture_output=True).returncode == 0 for n in ("pcbnew", "kicad"))
def our_board(k):
    """The live board, or a refusal. Checked again before every reload."""
    try: b = k.get_board()
    except Exception as e: raise CannotShow("KiCad is open but has no board open. Close KiCad and try again; the live board opens by itself.") from e
    if not is_live(b): raise CannotShow(f"KiCad has another board open ({b.document.board_filename}), so nothing was touched. Close it and try again.")
    return b
def status():
    k = connect()
    if k is None: return "KiCad is open, but its live control is off. Turn it on in Preferences > Plugins > Enable KiCad API, then restart KiCad." if running() else "KiCad is closed. It opens by itself when you watch a board."
    try: our_board(k); return "Ready: KiCad is showing the live board."
    except CannotShow as e: return str(e)
def open_live():
    k = connect()
    if k is None:
        if running(): raise CannotShow(status())
        subprocess.run(["open", "-a", APP+"/Applications/pcbnew.app", str(LIVE)], check=True)
        for _ in range(60):
            time.sleep(.5); k = connect()
            try:
                if k and is_live(k.get_board()): return k
            except Exception: pass
        raise CannotShow("KiCad did not become ready. If it is open, turn on Preferences > Plugins > Enable KiCad API and restart it.")
    our_board(k); return k
def reload(k, src):
    our_board(k); shutil.copyfile(src, LIVE); our_board(k).revert()
    for _ in range(40):
        try: return our_board(k)
        except CannotShow: time.sleep(.1)
    raise CannotShow("KiCad did not reload the live board.")

def play(final, seconds=12.):
    final = pathlib.Path(final).resolve(); start = LIVE.with_name("start.kicad_pcb"); LIVE.parent.mkdir(parents=True, exist_ok=True)
    if final.parent == LIVE.parent: raise CannotShow("That is the live copy, not a finished board.")
    k = connect()
    if k is None and running(): raise CannotShow(status())
    if k is not None: our_board(k)          # refuse before writing anything
    subprocess.run([KPY, str(ROOT/"kicad_live/park.py"), str(final), str(start)], check=True, capture_output=True)
    if k is None: shutil.copyfile(final, LIVE); k = open_live()
    b = reload(k, final); goal = {f.reference_field.text.value: f.position for f in b.get_footprints()}; T, V, Z = list(b.get_tracks()), list(b.get_vias()), list(b.get_zones()); want = (len(T), len(V), len(Z))
    b = reload(k, start); F = {f.reference_field.text.value: f for f in b.get_footprints()}; order = [r for r in policy_order() if r in F]; order += [r for r in F if r not in order and F[r].position != goal[r]]
    k.run_action("common.Control.zoomFitObjects"); time.sleep(.6); per = .6*seconds/max(1, len(order)); n = 10
    for r in order:
        f, a, z = F[r], F[r].position, goal[r]; t0 = time.time()
        for i in range(1, n+1):
            u = i/n; u = u*u*(3-2*u); f.position = z if i == n else Vector2.from_xy(round(a.x+(z.x-a.x)*u), round(a.y+(z.y-a.y)*u)); b.update_items(f); time.sleep(max(0, t0+.7*per*i/n-time.time()))
        time.sleep(max(0, t0+per-time.time()))
    m = 15; step = max(1, -(-len(T)//m)); wait = .4*seconds/m
    for i in range(0, len(T), step): b.create_items(T[i:i+step]); time.sleep(wait)
    if V: b.create_items(V)
    if Z: b.create_items(Z); b.refill_zones()
    time.sleep(.5); b = reload(k, final); k.run_action("common.Control.zoomFitScreen")          # end on the exact finished file, not on the replay
    end = {f.reference_field.text.value: f.position for f in b.get_footprints()}; got = (len(b.get_tracks()), len(b.get_vias()), len(b.get_zones()))
    if end != goal or got != want or LIVE.read_bytes() != final.read_bytes(): raise CannotShow("The live view does not match the finished board.")
    return dict(parts=len(goal), placed=len(order), tracks=want[0], vias=want[1])
if __name__ == "__main__":
    try: print("Shown in KiCad:", play(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 12.))
    except CannotShow as e: sys.exit(str(e))
