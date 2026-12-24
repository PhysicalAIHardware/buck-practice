import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import numpy as np
import scipy.sparse.linalg as spla
import pdn

def test_low_frequency_is_parallel_plate():
    f=1e5; Y=pdn.admittance(3,f); b=np.zeros(Y.shape[0],complex); b[5]=1
    z=spla.splu(Y).solve(b)[5]; C=pdn.EPS0*4.3*pdn.W*pdn.H/1e-3
    assert abs(abs(z)*2*np.pi*f*C-1)<1e-3

def test_first_cavity_resonance():
    # open-edge cavity: f10 = c/(2 a sqrt(er))
    f10=299792458/(2*pdn.W*np.sqrt(4.3)); fs=np.linspace(.9,1.1,81)*f10; m=[]
    for f in fs:
        Y=pdn.admittance(5,f); b=np.zeros(Y.shape[0],complex); n=pdn.node(5,1e-4,pdn.H/2); b[n]=1; m.append(abs(spla.splu(Y).solve(b)[n]))
    assert abs(fs[int(np.argmax(m))]/f10-1)<0.01

def test_woodbury_matches_full_refactorisation():
    b=pdn.make_board(1); Z=pdn.tabulate(b,3); s=np.flatnonzero(b.free)[::7][:8]
    a=pdn.port_z(Z,s,pdn.CAP_SEQ); d=pdn.direct_port_z(b,3,s,pdn.CAP_SEQ)
    assert np.max(np.abs(a/d-1))<1e-8

def test_reciprocity_and_passivity():
    Z=pdn.tabulate(pdn.make_board(2),1); assert np.allclose(Z,Z.transpose(0,2,1),rtol=1e-8)
    assert (np.einsum('fii->fi',Z).real>0).all()

def test_mask_excludes_ic():
    for s in range(5):
        b=pdn.make_board(s); xy=pdn.site_xy(np.flatnonzero(b.free)); c=np.array(b.ic)
        assert (np.abs(xy-c).max(1)>pdn.IC_HALF).all()

def test_port_correction_gives_mesh_convergence():
    # without the via-radius correction the cost moved by about 60% between ref 3 and ref 5
    b=pdn.make_board(9001); s=np.flatnonzero(b.free)[::9][:8]
    c=[pdn.cost(pdn.direct_port_z(b,r,s,pdn.CAP_SEQ)) for r in (3,5)]
    assert abs(c[0]/c[1]-1)<0.04
