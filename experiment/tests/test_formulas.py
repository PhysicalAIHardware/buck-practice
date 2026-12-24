"""Re-run worked examples and limiting cases printed in the sources (or tabulated by them)."""
import json, math, pathlib, pytest
from math import log as ln, sqrt, pi, exp
P = {r["id"]: r for r in json.load(open(pathlib.Path(__file__).parents[2]/"dataset"/"principles.json"))}
def z_ms(w,h,t,er): return 60/sqrt(.475*er+.67)*ln(4*h/(.67*(.8*w+t)))          # TL-001
def z_sl(w,b,t,er): return 60/sqrt(er)*ln(4*b/(.67*pi*(.8*w+t)))                # TL-002
def test_microstrip_an2536_example(): assert abs(z_ms(8,5,1.4,4.1)-50)<1
def test_log10_reading_is_wrong(): assert 87/sqrt(4.1+1.41)*math.log10(5.98*5/(.8*8+1.4))<25
def test_two_microstrip_forms_agree(): assert abs(z_ms(8,5,1.4,4.1)/(87/sqrt(5.51)*ln(5.98*5/7.8))-1)<2e-3
def test_width_synthesis_inverts_analysis():                                    # TL-003 is the inverse of TL-001
    h,t,er,Z=5,1.4,4.1,55.; w=7.463*h/exp(Z*sqrt(.475*er+.67)/60)-1.25*t; assert abs(z_ms(w,h,t,er)-Z)<.5
def test_stripline_delay_scaa082(): assert abs(33.36*sqrt(4.6)*10-715.3)<1       # ps per 100 mm
def test_reflection_limits():
    r=lambda R,Z=50:(R-Z)/(R+Z); assert r(0)==-1 and r(50)==0 and r(1e12)>0.999999
def test_differential_uncoupled_limit(): assert abs(2*50*(1-.48*exp(-.96*20))-100)<1e-3
def test_loaded_line_consistent():                                              # TL-011 and TL-012 share one LC model
    Td,Z,CD=60.,50.,1.5; assert abs(sqrt(Td*Td+Td*Z*CD)*(Z/sqrt(CD*Z/Td+1))/(Td*Z)-1)<1e-12
def test_via_inductance():                                                      # EMC-048 (mm) vs 5.08h form (inch) used in pdn.py
    import sys; sys.path.insert(0,str(pathlib.Path(__file__).parents[1])); import pdn
    assert abs((1.6/5)*(1+ln(4*1.6/.4))/(pdn.via_L(1.6e-3,.4e-3)*1e9)-1)<.02
def test_ecss_ampacity_worked_example():                                        # ECSS-027: 1 A at 5 C rise with 925 x 25 um
    k0,k1,m0,m1=.0756,.4375,.5,.0301; dT=5; I=k0*dT**k1*(1550*.925*.025)**(m0*dT**m1); assert abs(I-1)<.05
def test_thermal_via_snva419():                                                 # TH-004, values printed on PDF p. 4: L=0.165, r=0.01524, t=0.00175 cm
    r,t,L,k=.01524,.00175,.165,4.0; assert abs(L/k/(pi*(r*r-(r-t)**2))-261)<1
def test_plane_inductance_fit_is_mu0h(): assert abs(1.275/(4e-7*pi*1e-6*1e12)-1)<.02   # AMD-020 pH/sq per um
def test_every_record_complete():
    for r in P.values():
        assert r["name"] and r["mathematical_expression"] and r["source"]["url"].startswith("http") and r["source"]["title"]
        assert isinstance(r["differentiable"],bool) and set(r["conflicting_principles"])|set(r["dependencies"])<=set(P)
