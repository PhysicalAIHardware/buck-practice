"""Power/ground plane-pair PDN model on a uniform cell mesh, with exact low-rank decap updates.

Each cell centre is a node. Neighbouring cells are joined by a series R-L branch
(plane-pair loop inductance mu0*d per square, conductor loss 2*Rs per square) and each cell
has a shunt C (parallel plate, with loss tangent). This is the standard quasi-static
transmission-line-matrix / cavity-type plane model; it ignores fringing fields, via-to-via
mutual inductance, radiation and coupling to other layers.

Attaching m decaps at mesh nodes S is a rank-m change of the nodal admittance matrix, so
    Z_pp' = Z_pp - Z_pS (Z_SS + diag(z_cap))^-1 Z_Sp            (Woodbury identity)
is exact for the discretised model once Z = Y^-1 has been tabulated on ports and sites.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

MU0, EPS0, SIGMA_CU = 4e-7*np.pi, 8.8541878128e-12, 5.8e7

# Site lattice shared by every board (one 0805-class capacitor per site).
NX, NY, PX, PY = 14, 16, 3.5e-3, 2.5e-3       # sites, sites, pitch [m], pitch [m]
W, H = NX*PX, NY*PY                            # 49 x 40 mm board
N_SITES = NX*NY
FREQS = np.logspace(5, 8, 24)                  # 0.1-100 MHz

# ASSUMED nominal parts (not taken from a datasheet): (C [F], ESR [ohm], ESL [H])
CAP_TYPES = {"10uF": (10e-6, 5e-3, 0.6e-9), "1uF": (1e-6, 10e-3, 0.5e-9), "100nF": (100e-9, 20e-3, 0.45e-9)}
CAP_SEQ = ["10uF"]*2 + ["1uF"]*3 + ["100nF"]*3
VRM = (5e-3, 10e-9)                            # ASSUMED regulator output R [ohm], L [H]


@dataclass
class Stack:
    d: float = 1.0e-3        # power-ground plane separation [m] (4-layer board with thick core)
    er: float = 4.3
    tand: float = 0.02
    t_cu: float = 35e-6
    h_via: float = 0.25e-3   # top layer to nearest plane [m]
    d_via: float = 0.3e-3    # finished drill [m]


def via_L(h, d):
    """Partial self-inductance of a round via, L = 5.08 h (ln(4h/d)+1) nH with h, d in inches."""
    hi, di = h/25.4e-3, d/25.4e-3
    return 5.08*hi*(np.log(4*hi/di)+1)*1e-9


def cap_z(kind, freqs=FREQS, st=Stack()):
    """Series impedance of a mounted cap: part + two vias (one reaches the near plane, one the far plane)."""
    C, R, L = CAP_TYPES[kind]
    Lm = via_L(st.h_via, st.d_via) + via_L(st.h_via+st.d, st.d_via)
    w = 2*np.pi*freqs
    return R + 1j*w*(L+Lm) + 1/(1j*w*C)


def admittance(ref, f, st=Stack()):
    """Sparse nodal admittance of the bare plane pair; `ref` cells per site pitch (odd, so centres coincide)."""
    nx, ny = NX*ref, NY*ref
    dx, dy = PX/ref, PY/ref
    w = 2*np.pi*f
    Rs = max(np.sqrt(w*MU0/(2*SIGMA_CU)), 1/(SIGMA_CU*st.t_cu))
    zsq = 2*Rs + 1j*w*MU0*st.d
    yx, yy = 1/(zsq*dx/dy), 1/(zsq*dy/dx)
    D = lambda n: sp.diags([-np.ones(n-1), np.ones(n-1)], [0, 1], shape=(n-1, n))
    Gx = sp.kron(D(nx).T@D(nx), sp.eye(ny)); Gy = sp.kron(sp.eye(nx), D(ny).T@D(ny))
    ysh = 1j*w*EPS0*st.er*(1-1j*st.tand)*dx*dy/st.d
    return (yx*Gx + yy*Gy + ysh*sp.eye(nx*ny)).tocsc()


def port_series_z(ref, f, st=Stack()):
    """Series impedance that turns a mesh-node port into a via of radius d_via/2.
    A point source on a 2D mesh has a cell-size-dependent log singularity: the node behaves like a via of radius
    r_eq = exp(-gamma)/4 * sqrt(dx^2+dy^2) (Peaceman's equivalent radius). Without this the port impedance never converges."""
    w = 2*np.pi*f; r_eq = np.exp(-np.euler_gamma)/4*np.hypot(PX/ref, PY/ref)
    Rs = np.maximum(np.sqrt(w*MU0/(2*SIGMA_CU)), 1/(SIGMA_CU*st.t_cu))
    return (2*Rs+1j*w*MU0*st.d)/(2*np.pi)*np.log(r_eq/(st.d_via/2))


def node(ref, x, y):
    ix = min(int(x/(PX/ref)), NX*ref-1); iy = min(int(y/(PY/ref)), NY*ref-1)
    return ix*NY*ref + iy


def site_xy(s):
    return np.array([(s//NY+0.5)*PX, (s % NY+0.5)*PY]).T


@dataclass
class Board:
    seed: int
    ic: tuple = ()                 # centre
    pins: np.ndarray = None        # (4,2) supply pin positions
    vrm: tuple = ()
    rects: list = field(default_factory=list)   # keepout rectangles x0,y0,x1,y1 (includes IC)
    free: np.ndarray = None        # bool per site

IC_HALF = 5.0e-3

def make_board(seed):
    rng = np.random.default_rng(seed)
    cx, cy = rng.uniform(0.3*W, 0.7*W), rng.uniform(0.3*H, 0.7*H)
    a = IC_HALF
    pins = np.array([[cx-a, cy+rng.uniform(-a, a)*.7], [cx+a, cy+rng.uniform(-a, a)*.7],
                     [cx+rng.uniform(-a, a)*.7, cy-a], [cx+rng.uniform(-a, a)*.7, cy+a]])
    rects = [(cx-a, cy-a, cx+a, cy+a)]
    for _ in range(rng.integers(3, 7)):
        w, h = rng.uniform(4e-3, 12e-3), rng.uniform(3e-3, 9e-3)
        x, y = rng.uniform(0, W-w), rng.uniform(0, H-h)
        rects.append((x, y, x+w, y+h))
    corner = [(PX/2, PY/2), (W-PX/2, PY/2), (PX/2, H-PY/2), (W-PX/2, H-PY/2)][rng.integers(4)]
    rects.append((corner[0]-PX/2, corner[1]-PY/2, corner[0]+PX/2, corner[1]+PY/2))
    xy = site_xy(np.arange(N_SITES)); hx, hy = 1.65e-3, 0.95e-3       # courtyard half-size, 0805 class
    free = np.ones(N_SITES, bool)
    for x0, y0, x1, y1 in rects:
        free &= ~((xy[:, 0]+hx > x0) & (xy[:, 0]-hx < x1) & (xy[:, 1]+hy > y0) & (xy[:, 1]-hy < y1))
    b = Board(seed, (cx, cy), pins, corner, rects, free)
    return b if free.sum() >= 30 else make_board(seed+10_000_019)


def tabulate(b: Board, ref, freqs=FREQS, st=Stack()):
    """Z on [4 pins, all sites] with VRM attached, shape (F, 4+S, 4+S). One sparse LU per frequency."""
    idx = [node(ref, *p) for p in b.pins] + [node(ref, *site_xy(np.array(s))) for s in range(N_SITES)]
    v = node(ref, *b.vrm)
    n = NX*NY*ref*ref
    B = sp.csc_matrix((np.ones(len(idx)), (idx, range(len(idx)))), shape=(n, len(idx))).toarray().astype(complex)
    out = np.empty((len(freqs), len(idx), len(idx)), complex)
    for k, f in enumerate(freqs):
        Y = admittance(ref, f, st).tolil(); Y[v, v] += 1/(VRM[0]+2j*np.pi*f*VRM[1])
        X = spla.splu(Y.tocsc()).solve(B)
        out[k] = X[idx] + port_series_z(ref, f, st)*np.eye(len(idx))
    return out


ZCAPS = {k: cap_z(k) for k in CAP_TYPES}

def port_z(Z, sites, kinds, zc=None):
    """|Z| at the 4 supply pins, (F,4), via Woodbury on a tabulated Z."""
    zc = zc or ZCAPS
    if len(sites) == 0:
        return np.abs(np.einsum('fii->fi', Z[:, :4, :4]))
    s = 4+np.asarray(sites)
    A = Z[:, s[:, None], s] + np.stack([zc[k] for k in kinds], 1)[:, :, None]*np.eye(len(s))
    X = np.linalg.solve(A, Z[:, s, :4])
    return np.abs(np.einsum('fii->fi', Z[:, :4, :4]) - np.einsum('fpi,fip->fp', Z[:, :4, s], X))


def direct_port_z(b, ref, sites, kinds, freqs=FREQS, st=Stack()):
    """Reference: refactorise the whole sparse system with caps stamped in (no low-rank shortcut)."""
    p = [node(ref, *q) for q in b.pins]; v = node(ref, *b.vrm); out = []
    for f in freqs:
        Y = admittance(ref, f, st).tolil(); Y[v, v] += 1/(VRM[0]+2j*np.pi*f*VRM[1])
        for s, k in zip(sites, kinds):
            q = node(ref, *site_xy(np.array(s))); Y[q, q] += 1/(cap_z(k, np.array([f]), st)[0]+port_series_z(ref, f, st))
        B = np.zeros((Y.shape[0], 4), complex); B[p, range(4)] = 1
        X = spla.splu(Y.tocsc()).solve(B); out.append(np.abs(X[p, range(4)]+port_series_z(ref, f, st)))
    return np.array(out)


def z_target(f=FREQS):
    """ASSUMED target mask: 30 mohm flat to 5 MHz, then rising with f. Fixed before any RL run."""
    return 0.03*np.maximum(1, f/5e6)


def cost(zabs):
    """Mean over frequency and pins of the target exceedance in octaves (0 = target met everywhere)."""
    return np.maximum(0, np.log2(zabs/z_target()[:, None])).mean()
