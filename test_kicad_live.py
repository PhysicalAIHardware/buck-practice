"""Safeguards of the live KiCad view. Needs no running KiCad."""
import sys, pathlib, types, pytest
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT/"kicad_live"))
import viewer
class FakeKiCad:
    def __init__(s, path): p = pathlib.Path(path); s.b = types.SimpleNamespace(document=types.SimpleNamespace(board_filename=p.name, project=types.SimpleNamespace(path=str(p.parent)))); s.touched = False
    def get_board(s): return s.b
    def run_action(s, *a): s.touched = True
@pytest.mark.parametrize("path", ["/tmp/my_project/amplifier.kicad_pcb", "/tmp/elsewhere/live_view.kicad_pcb"])
def test_refuses_any_other_board(path, monkeypatch, tmp_path):
    k = FakeKiCad(path); monkeypatch.setattr(viewer, "connect", lambda: k); monkeypatch.setattr(viewer, "LIVE", tmp_path/"live_view.kicad_pcb"); f = tmp_path/"done"/"x.kicad_pcb"; f.parent.mkdir(); f.write_text("board")
    with pytest.raises(viewer.CannotShow, match="nothing was touched"): viewer.play(f)
    assert not k.touched and f.read_text() == "board" and [p.name for p in tmp_path.iterdir()] == ["done"]
def test_accepts_the_live_board(): assert viewer.is_live(FakeKiCad(viewer.LIVE).b)
def test_never_takes_over_an_open_kicad_without_live_control(monkeypatch, tmp_path):
    monkeypatch.setattr(viewer, "connect", lambda: None); monkeypatch.setattr(viewer, "running", lambda: True)
    with pytest.raises(viewer.CannotShow, match="live control is off"): viewer.play(tmp_path/"x.kicad_pcb")
def test_order_is_the_policys(): o = viewer.policy_order(); assert len(o) == 12 and o[0] == "U1"
