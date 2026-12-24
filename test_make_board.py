import pytest
from make_board import read_request as R, in_range, Unclear
@pytest.mark.parametrize("t,w", [("12 V in, 3.3 V out, 2 A", (12, 3.3, 2)), ("12V to 5V at 1.5A", (12, 5, 1.5)), ("I need 3.3 volts out from 12 volts in, 2 amps", (12, 3.3, 2)), ("output 5V, input 14V, 2000 mA", (14, 5, 2)), ("5 V in, 12 V out, 1 A", (5, 12, 1)), ("3.3V output 2A 12V input", (12, 3.3, 2)), ("12,5 V in, 3,3 V out, 2 A", (12.5, 3.3, 2)), ("vin: input = 12V, output = 3.3V, 2A", (12, 3.3, 2))])
def test_reads(t, w): assert R(t)[:3] == pytest.approx(w)
def test_size_and_extra(): r = R("12V in 3.3V out 2A 42 x 30 mm with bluetooth"); assert r[3] == (42, 30) and r[4] == ["bluetooth"]
@pytest.mark.parametrize("t", ["12 V, 2 A", "12 V in, 3.3 V out", "9-15 V in, 5 V out, 1 A", "12V in, 5V and 3.3V out, 2A", "", "-12 V in, 5 V out, 1 A", "12V in 5V in 1A"])
def test_refuses_unclear(t):
    with pytest.raises(Unclear): R(t)
def test_range(): assert not in_range(12, 3.3, 2, None); assert not in_range(15, 5, 2.5, (46, 36)); assert "lower a voltage" in in_range(5, 12, 1, None)[0]; assert in_range(24, 5, 1, None); assert in_range(12, 1.8, 1, None); assert in_range(12, 5, 9, None); assert in_range(12, 5, 1, (20, 20))
