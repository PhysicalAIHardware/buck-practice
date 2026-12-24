"""Buck converter board: parts, random boards, routing, layout extraction, and the training score.
Part values are ASSUMED typical values for a generic controller; no real product is modelled."""
import ctypes, hashlib, json, math, pathlib, numpy as np
import scipy.linalg as sl, scipy.sparse as sp, scipy.sparse.csgraph as cg
HERE = pathlib.Path(__file__).parent
C = ctypes.CDLL(str(HERE/"core.dylib")); D, I = ctypes.c_double, ctypes.c_int
dp = lambda a: a.ctypes.data_as(ctypes.POINTER(D)); ip = lambda a: a.ctypes.data_as(ctypes.POINTER(I))
NETS = ["VIN", "SW", "VOUT", "GND", "BOOT", "FB", "EN", "SS"]; NI = {n: i for i, n in enumerate(NETS)}; GND = 3
two = lambda dx, w, h, a, b: [(-dx, 0, w, h, a), (dx, 0, w, h, b)]
# name: courtyard w, h, pads (dx, dy, w, h, net), ground vias per pad
PARTS = {
 "U1": (7.4, 5.6, [(-2.7, -1.905, 1.5, .6, "BOOT"), (-2.7, -.635, 1.5, .6, "VIN"), (-2.7, .635, 1.5, .6, "EN"), (-2.7, 1.905, 1.5, .6, "SS"),
                   (2.7, 1.905, 1.5, .6, "FB"), (2.7, .635, 1.5, .6, "GND"), (2.7, -.635, 1.5, .6, "GND"), (2.7, -1.905, 1.5, .6, "SW"), (0, 0, 2.6, 3.2, "GND")]),
 "CIN2": (3.0, 1.6, two(.8, .8, .9, "VIN", "GND")), "CIN1": (4.8, 2.4, two(1.5, 1.2, 1.7, "VIN", "GND")),
 "D1": (6.0, 3.2, two(2.0, 1.6, 1.8, "SW", "GND")), "L1": (7.0, 7.0, two(2.4, 1.6, 4.6, "SW", "VOUT")),
 "CB": (3.0, 1.6, two(.8, .8, .9, "BOOT", "SW")), "CO1": (4.8, 2.4, two(1.5, 1.2, 1.7, "VOUT", "GND")), "CO2": (4.8, 2.4, two(1.5, 1.2, 1.7, "VOUT", "GND")),
 "RT": (3.0, 1.6, two(.8, .8, .9, "VOUT", "FB")), "RB": (3.0, 1.6, two(.8, .8, .9, "FB", "GND")), "CSS": (3.0, 1.6, two(.8, .8, .9, "SS", "GND")),
 "REN": (3.0, 1.6, two(.8, .8, .9, "VIN", "EN")),
 "J1": (7.6, 4.0, two(1.9, 2.2, 2.2, "VIN", "GND")), "J2": (7.6, 4.0, two(1.9, 2.2, 2.2, "VOUT", "GND"))}
MOV = ["U1", "CIN2", "D1", "CIN1", "L1", "CB", "CO1", "CO2", "RT", "RB", "CSS", "REN"]      # fixed placement order
ALL = MOV+["J1", "J2"]
H_BRD, T_CU, RHO = 1.5, 35e-6, 2.0e-8      # board thickness mm; copper at about 60 C
VIN, VOUT, FSW = 12., 3.3, 500e3
CAP = {"CIN1": (6e-6, 4e-3, .3e-9, VIN), "CIN2": (90e-9, 20e-3, .2e-9, VIN), "CO1": (15e-6, 3e-3, .3e-9, VOUT), "CO2": (15e-6, 3e-3, .3e-9, VOUT)}
BODY = {"J1": (0, 1, 2.), "CIN1": (0, 1, 1.6), "CIN2": (0, 1, .8), "U1": (1, 7, .6), "D1": (0, 1, 2.), "L1": (0, 1, 3.), "CO1": (0, 1, 1.6), "CO2": (0, 1, 1.6), "J2": (0, 1, 2.)}   # current path through each part
L_IND, DCR, RON, VF, RD, CJ, TR = 10e-6, 40e-3, .08, .38, .03, 250e-12, 12e-9
WM0 = np.array([2., 2., 2., 1.5, .5, .3, .3, .3]); VC = np.array([6., 8., 6., 0, 3., 3., 2., 2.])

def body(ref, r): w, h = PARTS[ref][:2]; return (w, h) if r % 2 == 0 else (h, w)
def pads(ref, x, y, r):
    o = []
    for dx, dy, w, h, n in PARTS[ref][2]:
        for _ in range(r): dx, dy, w, h = -dy, dx, h, w
        o.append((x+dx, y+dy, w, h, NI[n]))
    return o

L_SIZES = [4.7e-6, 6.8e-6, 10e-6, 15e-6, 22e-6]; RANGE = dict(vin=(9., 15.), vout=(2.5, 5.), I=(1., 2.5))      # what version 2 is trained for
def pick_coil(vin, vout, I):
    """Smallest standard coil that keeps the current swing at or below 30% of the load. Resistance ASSUMED 4 mOhm per uH in the same body."""
    t = vout*(1-vout/vin)/(FSW*.3*I); L = next((v for v in L_SIZES if v >= t*.999), L_SIZES[-1]); return L, L*4e3
def pick_divider(vout):
    """Standard resistor pair for a 0.8 V reference."""
    E = [round(10**(k/96), 2) for k in range(96)]; return min(((a*10**d, b*1e4) for a in E for d in (4, 5) for b in (1., 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2., 2.2, 2.4, 2.7, 3.)), key=lambda q: abs(.8*(1+q[0]/q[1])-vout))      # two different standard series, so the pairs cover the gaps
PITCH = 1.25
class Board:
    def __init__(s, seed, spec=None):
        """spec: None = version 1 (12 V to 3.3 V, random load); "wide" = random request; or (input V, output V, load A)."""
        g = np.random.default_rng(seed); s.seed = seed; s.W, s.H = int(g.integers(36, 47)), int(g.integers(28, 37)); s.I = float(g.uniform(1.5, 2.5)); s.fixed = {}; s.vin, s.vout, s.L, s.DCR = VIN, VOUT, L_IND, DCR; s.vset = VOUT; s.pitches = (PITCH,)
        if spec is not None:
            h = np.random.default_rng([seed, 77]); s.vin, s.vout, s.I = [round(float(h.uniform(*RANGE[k])), 1) for k in ("vin", "vout", "I")] if spec == "wide" else spec; s.L, s.DCR = pick_coil(s.vin, s.vout, s.I); t, l = pick_divider(s.vout); s.vset = .8*(1+t/l); s.pitches = (1.4, 1.)      # wobble and spikes are graded at two mesh sizes, worst counts
        e = list(g.permutation(4)[:2])
        for ref, side in zip(("J1", "J2"), e):
            r = int(2*g.integers(2)) + (0 if side < 2 else 1); w, h = body(ref, r); m = .6
            x = [g.uniform(w/2+m, s.W-w/2-m), g.uniform(w/2+m, s.W-w/2-m), w/2+m, s.W-w/2-m][side]; y = [h/2+m, s.H-h/2-m, g.uniform(h/2+m, s.H-h/2-m), g.uniform(h/2+m, s.H-h/2-m)][side]
            s.fixed[ref] = (round(x*2)/2, round(y*2)/2, r)
        (a, b) = (s.fixed["J1"], s.fixed["J2"]); wa, wb = body("J1", a[2]), body("J2", b[2])
        if abs(a[0]-b[0]) < (wa[0]+wb[0])/2+1 and abs(a[1]-b[1]) < (wa[1]+wb[1])/2+1: s.__init__(seed+7_000_003, None if spec is None else (s.vin, s.vout, s.I)); s.seed = seed

def mask(b, P, ref):
    """legal (rot, ix, iy) on a 1 mm lattice: inside the board, not touching a placed part"""
    M = np.zeros((4, 47, 37), bool); X = np.arange(47)[:, None]; Y = np.arange(37)[None]
    for r in range(4):
        w, h = body(ref, r); m = (X-w/2 >= .4-1e-6) & (X+w/2 <= b.W-.4+1e-6) & (Y-h/2 >= .4-1e-6) & (Y+h/2 <= b.H-.4+1e-6)
        for q, (x, y, rr) in P.items():
            a, c = body(q, rr); m = m & ~((np.abs(X-x) < (a+w)/2-1e-6) & (np.abs(Y-y) < (c+h)/2-1e-6))
        M[r] = m
    return M

def random_place(b, g):
    while True:
        P = dict(b.fixed)
        for ref in sorted(MOV, key=lambda r: -PARTS[r][0]*PARTS[r][1]):
            f = np.argwhere(mask(b, P, ref))
            if len(f) == 0: break
            r, x, y = f[g.integers(len(f))]; P[ref] = (float(x), float(y), int(r))
        else: return P

# rule-based designer: each part goes where its important connections are shortest (weights are my reading of the placement principles)
PULL = {"U1": [("VIN", "J1", 0, 1.)], "CIN2": [("VIN", "U1", 1, 6.), ("GND", "U1", 8, 2.)], "D1": [("SW", "U1", 7, 5.), ("GND", "CIN2", 1, 4.)], "CIN1": [("VIN", "U1", 1, 4.), ("GND", "D1", 1, 3.), ("VIN", "J1", 0, .5)],
        "L1": [("SW", "U1", 7, 3.), ("SW", "D1", 0, 3.), ("VOUT", "J2", 0, .5)], "CB": [("BOOT", "U1", 0, 3.), ("SW", "U1", 7, 2.)], "CO1": [("VOUT", "L1", 1, 3.), ("GND", "D1", 1, 2.), ("VOUT", "J2", 0, 1.)],
        "CO2": [("VOUT", "L1", 1, 1.5), ("VOUT", "J2", 0, 2.), ("GND", "J2", 1, 1.)], "RT": [("FB", "U1", 4, 3.), ("VOUT", "CO2", 0, .5)], "RB": [("FB", "U1", 4, 3.), ("FB", "RT", 1, 2.)], "CSS": [("SS", "U1", 3, 3.)], "REN": [("EN", "U1", 2, 2.), ("VIN", "CIN1", 0, .7)]}
def rule_cost(b, P, ref):
    X = np.arange(47)[:, None]; Y = np.arange(37)[None]; J = np.zeros((4, 47, 37))
    for r in range(4):
        pp = pads(ref, 0, 0, r)
        for net, q, k, w in PULL[ref]:
            i = next(j for j, p in enumerate(PARTS[ref][2]) if p[4] == net); t = pads(q, *P[q])[k]; J[r] += w*(np.abs(X+pp[i][0]-t[0])+np.abs(Y+pp[i][1]-t[1]))
        if ref == "U1":     # leave working room around the controller: aim between the connectors, not at the edge
            c = np.array([.5*P["J1"][0]+.2*P["J2"][0]+.3*b.W/2, .5*P["J1"][1]+.2*P["J2"][1]+.3*b.H/2]); J[r] = 3*(np.abs(X-c[0])+np.abs(Y-c[1]))+J[r]*.3
    return J
def rule_place(b, g=None, noise=0., spoil=None):
    """spoil: {part: function(P) -> (x, y) to sit next to, or None for 'as far from U1 as possible'}"""
    P = dict(b.fixed)
    for ref in MOV:
        J = rule_cost(b, P, ref)+(noise*g.random((4, 47, 37)) if noise else 0)
        if spoil and ref in spoil:
            t = spoil[ref](P); d = np.hypot(np.arange(47)[:, None]-(t or P["U1"])[0], np.arange(37)[None]-(t or P["U1"])[1]); J = J*.01+(d if t else -d)*10
        J[~mask(b, P, ref)] = 1e9; r, x, y = np.unravel_index(J.argmin(), J.shape)
        if J[r, x, y] >= 1e9: return None
        P[ref] = (float(x), float(y), int(r))
    return P

def merge(S):
    o = []
    for s in S:
        if o:
            q = o[-1]; a = (q[2]-q[0], q[3]-q[1]); b = (s[2]-s[0], s[3]-s[1])
            if q[4:] == s[4:] and (q[2], q[3]) == (s[0], s[1]) and abs(a[0]*b[1]-a[1]*b[0]) < 1e-9 and a[0]*b[0]+a[1]*b[1] > 0: q[2], q[3] = s[2], s[3]; continue
        o.append(list(s))
    return o

def route(b, P, wm=WM0, order=(1, 3, 0, 2, 4, 5, 6, 7), tries=4):
    refs = [r for r in ALL if r in P]; pl, own, nv = [], [], []
    for r in refs:
        for k, p in enumerate(pads(r, *P[r])): pl.append(p); own.append((r, k)); nv.append(0 if p[4] != GND or (r == "U1" and k == 8) else {"J2": 4, "D1": 3, "CIN1": 2, "CO1": 2, "CO2": 2, "J1": 2}.get(r, 1))
    x, y, r = P["U1"]; fx = []
    for dx in (-.75, .75):
        for dy in (-1.1, 0, 1.1):
            a, c = dx, dy
            for _ in range(r): a, c = -c, a
            fx.append((x+a, y+c))
    pa = np.array(pl, float); nx, ny = int(b.W/.25)+1, int(b.H/.25)+1; S = np.zeros((2000, 7)); V = np.zeros((200, 3)); m = np.zeros((nx, ny), np.uint8); ns, nvv, pb = I(), I(), I()
    f = C.route(D(b.W), D(b.H), len(pl), dp(pa), ip(np.array(nv, np.int32)), 8, GND, ip(np.array(order, np.int32)), dp(np.asarray(wm, float)), dp(VC), len(fx), dp(np.array(fx)), tries, ctypes.byref(ns), dp(S), ctypes.byref(nvv), dp(V), ctypes.byref(pb), m.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)))
    return dict(open=f, planebad=pb.value, segs=S[:ns.value].copy(), vias=V[:nvv.value].copy(), plane=m, pads=pl, own=own, P=P, nfix=len(fx))

lpm = lambda w: .2e-9*math.log(8*H_BRD/w+w/(4*H_BRD))
L_VIA, R_VIA = .2e-9*H_BRD*(math.log(4*H_BRD/.3)+1), 1.0e-3
POW = {0, 1, 2, 3}       # nets that carry power current
def branches(R):
    """Power copper as series branches between pads and junctions, each with its list of directed pieces (p0, p1, width).
    Ground vias end on node 'gnd' (the plane)."""
    q = lambda l, x, y: (int(l), round(x*4), round(y*4)); node = {}; E = []; Z = lambda l: 0. if l == 0 else -H_BRD+.05
    for k, (x, y, w, h, n) in enumerate(R["pads"]):
        for i in range(math.ceil((x-w/2+.05)*4), math.floor((x+w/2-.05)*4+1e-9)+1):
            for j in range(math.ceil((y-h/2+.05)*4), math.floor((y+h/2-.05)*4+1e-9)+1): node[(0, i, j)] = ("p", k)
    nm = lambda c: node.get(c, c)
    for x0, y0, x1, y1, w, l, n in R["segs"].tolist():
        if int(n) not in POW: continue
        a, b = nm(q(l, x0, y0)), nm(q(l, x1, y1))
        if a != b: E.append((a, b, RHO*math.hypot(x1-x0, y1-y0)*1e-3/(w*1e-3*T_CU), [(x0, y0, Z(l), x1, y1, Z(l), w)]))
    for k, (x, y, n) in enumerate(R["vias"].tolist()):
        if k < R["nfix"] or int(n) not in POW: continue
        E.append((nm(q(0, x, y)), "gnd" if n == GND else nm(q(1, x, y)), R_VIA, [(x, y, 0., x, y, -H_BRD, -.3)]))
    adj = {}
    for k, e in enumerate(E): adj.setdefault(e[0], {})[k] = e[1]; adj.setdefault(e[1], {})[k] = e[0]
    E = dict(enumerate(E)); nk = len(E); st = [n for n in adj if len(n) == 3 and n != "gnd"]; rev = lambda ps: [(b[3], b[4], b[5], b[0], b[1], b[2], b[6]) for b in reversed(ps)]
    while st:
        n = st.pop(); ks = list(adj.get(n, {}))
        if len(ks) == 1: k = ks[0]; o = adj[n][k]; del adj[o][k], E[k], adj[n]; st += [o] if len(o) == 3 and o != "gnd" else []
        elif len(ks) == 2:
            i, j = ks; a, b = adj[n][i], adj[n][j]; e = (a, b, E[i][2]+E[j][2], (E[i][3] if E[i][1] == n else rev(E[i][3]))+(E[j][3] if E[j][0] == n else rev(E[j][3]))); del adj[a][i], E[i]
            if j in adj[b]: del adj[b][j]
            del E[j], adj[n]
            if a != b: E[nk] = e; adj[a][nk] = b; adj[b][nk] = a; nk += 1
            else: st += [a] if len(a) == 3 and a != "gnd" else []
    return [e for e in E.values() if e[2] > 0]

_KT = {}
def _kernels(px, py, nx, ny):
    """Mutual inductance tables (units of 0.1 uH/m times mm) between plane strips, by offset; strips are px or py long and one pitch wide."""
    k = (round(px, 4), round(py, 4), nx, ny)
    if k not in _KT:
        u = (np.arange(4)+.5)/4-.5; o = []
        for l, w, fx in ((px, py, True), (py, px, False)):
            I_, J_ = np.arange(nx+2)[:, None]*px, np.arange(ny+2)[None]*py; T = np.zeros((nx+2, ny+2))
            for a in u:
                for c in u:
                    for e in u:
                        for f in u: al, ac = (a-c)*l, (e-f)*w; dx, dy = (al, ac) if fx else (ac, al); T += 1/np.sqrt((I_+dx)**2+(J_+dy)**2+1e-4)
            T *= l*l/256; g = .2235*(w+.035); T[0, 0] = 2*(l*math.asinh(l/g)-math.hypot(l, g)+g); o.append(T)
        if len(_KT) > 8: _KT.clear()
        _KT[k] = o
    return _KT[k]

def lmatrix(P, R, b, ends, pitch=PITCH):
    """Inductance matrix (H) of branches given as piece lists, over the real ground layer: finite, with the slots cut by bottom traces.
    High-frequency limit: the layer is a grid of strips whose currents settle so that no flux passes through its openings.
    ends: per branch (starts on ground layer, ends on ground layer)."""
    A, D_, W, B = [], [], [], []
    for k, ps in enumerate(P):
        m = []
        for s in ps:             # join collinear neighbours, then cut into lumps of at most 0.6 mm
            if m and m[-1][6] == s[6] and m[-1][3:6] == s[:3]:
                t = m[-1]; u, v = (t[3]-t[0], t[4]-t[1]), (s[3]-s[0], s[4]-s[1])
                if abs(u[0]*v[1]-u[1]*v[0]) < 1e-9 and u[0]*v[0]+u[1]*v[1] > 0: m[-1] = t[:3]+s[3:]; continue
            m.append(tuple(s))
        for s in m:
            a, c = np.array(s[:3]), np.array(s[3:6]); n = max(1, math.ceil(np.linalg.norm(c-a)/.6)); t = (np.arange(n)+.5)/n; A.append(a+t[:, None]*(c-a)); D_.append(np.tile((c-a)/n, (n, 1))); W.append(np.full(n, .2235*(s[6]+.035) if s[6] > 0 else .7788*-s[6]/2)); B += [k]*n
    A, d, g, B = np.concatenate(A), np.concatenate(D_), np.concatenate(W), np.array(B); l = np.linalg.norm(d, axis=1); G2 = (g[:, None]**2+g[None]**2)/2
    dd = ((A[:, None]-A[None])**2).sum(2); M = (d@d.T)/np.sqrt(dd+G2); np.fill_diagonal(M, 2*(l*np.arcsinh(l/g)-np.sqrt(l*l+g*g)+g))
    n = len(P); S = np.zeros((len(B), n)); S[np.arange(len(B)), B] = 1; L = S.T@M@S
    x0, y0, x1, y1 = .5, .5, b.W-.5, b.H-.5; nx, ny = round((x1-x0)/pitch), round((y1-y0)/pitch); px, py = (x1-x0)/nx, (y1-y0)/ny; Kx, Ky = _kernels(px, py, nx, ny)
    # strips: X (i..i+1, j) and Y (i, j..j+1); a strip exists where most of its centre line is copper
    pl = R["plane"]; xs, ys = x0+px*np.arange(nx+1), y0+py*np.arange(ny+1); fr = (np.arange(5)+.5)/5; at = lambda x, y: pl[np.rint(x*4).astype(int), np.rint(y*4).astype(int)]
    ex = np.mean([at(np.clip(xs[:-1, None]+f*px, .75, b.W-.75), np.clip(ys[None], .75, b.H-.75)) for f in fr], 0) > .5; ey = np.mean([at(np.clip(xs[:, None], .75, b.W-.75), np.clip(ys[None, :-1]+f*py, .75, b.H-.75)) for f in fr], 0) > .5
    zp = -H_BRD+.05; nX, nY = nx*(ny+1), (nx+1)*ny; nid = np.arange((nx+1)*(ny+1)).reshape(nx+1, ny+1)
    # flux of each branch's own copper through the strips
    def far(cx, cy, comp):
        r2 = (cx.reshape(-1, 1)-A[None, :, 0])**2+(cy.reshape(-1, 1)-A[None, :, 1])**2+(zp-A[None, :, 2])**2+.05; return (comp[None]/np.sqrt(r2))@S
    CX, CY = np.broadcast_arrays(xs[:-1, None]+px/2, ys[None]); GX = px*far(CX, CY, d[:, 0]); CX, CY = np.broadcast_arrays(xs[:, None], ys[None, :-1]+py/2); GY = py*far(CX, CY, d[:, 1])
    # current that a branch drops into the layer runs along existing strips to a reference point under the controller
    ea, eb = np.concatenate([nid[:-1][ex], nid[:, :-1][ey]]), np.concatenate([nid[1:][ex], nid[:, 1:][ey]]); bid = np.concatenate([np.flatnonzero(ex.ravel()), nX+np.flatnonzero(ey.ravel())]); N = nid.size
    gr = sp.csr_matrix((np.ones(len(ea)), (ea, eb)), shape=(N, N)); _, lab = cg.connected_components(gr, directed=False); main = np.bincount(lab).argmax(); XN, YN = np.repeat(xs, ny+1), np.tile(ys, nx+1); ok = lab == main
    near = lambda q: int(np.where(ok, (XN-q[0])**2+(YN-q[1])**2, 1e9).argmin()); ref = near(R["P"]["U1"][:2]); _, pre = cg.breadth_first_order(gr, ref, directed=False); num = {(int(u), int(v)): int(k) for u, v, k in zip(ea, eb, bid)}
    F = {}
    for k, (s0, s1) in enumerate(ends):
        for on, q, sg in ((s0, P[k][0][:2], -1.), (s1, P[k][-1][3:5], 1.)):
            u = near(q) if on else ref
            while u != ref:
                v = int(pre[u]); e, z = (num[(u, v)], sg) if (u, v) in num else (num[(v, u)], -sg); F[(e, k)] = F.get((e, k), 0.)+z; u = v
    G = np.concatenate([GX, GY])
    if F:
        U = np.array(sorted({e for e, _ in F})); pos = {e: i for i, e in enumerate(U)}; f = np.zeros((len(U), n))
        for (e, k), z in F.items(): f[pos[e], k] = z
        c = f.T@G[U]; L = L+c+c.T; ux, uy = U[U < nX], U[U >= nX]-nX; IX, JX = np.divmod(np.arange(nX), ny+1); IY, JY = np.divmod(np.arange(nY), ny); G0 = G.copy()
        if len(ux): i, j = np.divmod(ux, ny+1); G[:nX] += Kx[np.abs(IX[:, None]-i), np.abs(JX[:, None]-j)]@f[:len(ux)]
        if len(uy): i, j = np.divmod(uy, ny); G[nX:] += Ky[np.abs(IY[:, None]-i), np.abs(JY[:, None]-j)]@f[len(ux):]
        L = L+f.T@(G-G0)[U]
    # circulating currents: one unknown per cell; cells joined by a missing strip share it, cells open to the board edge carry none
    gx, gy = G[:nX].reshape(nx, ny+1, n), G[nX:].reshape(nx+1, ny, n); C_ = (gx[:, :-1]-gx[:, 1:]+gy[1:]-gy[:-1]).reshape(nx*ny, n); cid = np.full((nx+2, ny+2), nx*ny); cid[1:-1, 1:-1] = np.arange(nx*ny).reshape(nx, ny)
    a_, c_ = np.concatenate([cid[1:-1, :-1][~ex], cid[:-1, 1:-1][~ey]]), np.concatenate([cid[1:-1, 1:][~ex], cid[1:, 1:-1][~ey]]); ng, gl = cg.connected_components(sp.csr_matrix((np.ones(len(a_)), (a_, c_)), shape=(nx*ny+1,)*2), directed=False)
    ii, jj = np.divmod(np.arange(nx*ny), ny); di, dj = np.abs(ii[:, None]-ii), np.abs(jj[:, None]-jj); LT = np.zeros((nx, ny)); a, c = np.arange(nx)[:, None], np.arange(ny)[None]
    LT = 2*Kx[a, c]-Kx[a, c+1]-Kx[a, np.abs(c-1)]+2*Ky[a, c]-Ky[a+1, c]-Ky[np.abs(a-1), c]; LL = LT[di, dj]
    if len(a_):
        Q = sp.csr_matrix((np.ones(nx*ny), (gl[:-1], np.arange(nx*ny))), shape=(ng, nx*ny)); LL = Q@(Q@LL).T; C_ = Q@C_; kp = np.arange(ng) != gl[-1]; LL, C_ = LL[np.ix_(kp, kp)], C_[kp]
    L = (L-C_.T@sl.cho_solve(sl.cho_factor(LL, lower=True, check_finite=False), C_, check_finite=False))*1e-10; w, v = np.linalg.eigh((L+L.T)/2); return (v*np.maximum(w, 3e-11))@v.T

def detour(R, a, b):
    """Extra ground-return length (mm) where bottom traces cut the plane between two points."""
    m = R["plane"]; n = int(max(abs(a[0]-b[0]), abs(a[1]-b[1]))*4)+2; t = np.linspace(0, 1, n); xs, ys = np.rint((a[0]+t*(b[0]-a[0]))*4).astype(int), np.rint((a[1]+t*(b[1]-a[1]))*4).astype(int)
    if m[xs, ys].mean() > .93: return 0.
    g = m[::2, ::2] > 0; nx, ny = g.shape; id = np.arange(nx*ny).reshape(nx, ny); r, c, w = [], [], []
    for dx, dy, l in ((1, 0, .5), (0, 1, .5), (1, 1, .7071), (1, -1, .7071)):
        A = (slice(0, nx-dx), slice(max(0, -dy), ny-max(0, dy))); B = (slice(dx, nx), slice(max(0, dy), ny+min(0, dy))); k = g[A] & g[B]; r.append(id[A][k]); c.append(id[B][k]); w.append(np.full(k.sum(), l))
    s = lambda p: id[min(nx-1, round(p[0]*2)), min(ny-1, round(p[1]*2))]
    d = cg.dijkstra(sp.csr_matrix((np.concatenate(w), (np.concatenate(r), np.concatenate(c))), shape=(nx*ny,)*2), directed=False, indices=s(a))[s(b)]
    return float(max(0, min(d, 60)-math.hypot(a[0]-b[0], a[1]-b[1])))

def circuit(b, R, pitch=PITCH):
    """Element list shared by the fast simulator and the ngspice netlist writer."""
    pid = {o: k for k, o in enumerate(R["own"])}; nodes = {"gnd": 0}; N = lambda k: nodes.setdefault(k, len(nodes)); P = lambda r, k: N(("p", pid[(r, k)])); rl, cap = [], []
    pass
    BR = branches(R); PCS = [e[3] for e in BR]
    for a, c, r, _ in BR: rl.append([N(a), N(c), r, 0., 0., 0.])
    def part(r, a, c, res, ind, emf=0., i0=0.):       # lumped value plus the magnetic path through the part body
        i, j, w = BODY[r]; p, q = R["pads"][pid[(r, i)]], R["pads"][pid[(r, j)]]; z = .6; rl.append([a, c, res, ind, emf, i0]); PCS.append([(p[0], p[1], 0., p[0], p[1], z, w), (p[0], p[1], z, q[0], q[1], z, w), (q[0], q[1], z, q[0], q[1], 0., w)])
    part("J1", P("J1", 0), P("J1", 1), .02, 100e-9, -b.vin)
    for r, (c, esr, esl, v0) in CAP.items(): k = N(("c", r)); part(r, P(r, 0), k, esr, esl); cap.append([k, P(r, 1), c, b.vin if r[:2] == "CI" else b.vout])
    vd, sd, kd = N("vdie"), N("sdie"), N("kdie"); part("U1", P("U1", 1), vd, 4e-3, .5e-9); part("D1", P("D1", 0), kd, 2e-3, .5e-9); part("L1", P("L1", 0), P("L1", 1), b.DCR, b.L, 0., b.I); ld = N("load"); part("J2", P("J2", 0), ld, 1e-6, 1e-10)
    LB = lmatrix(PCS, R, b, [(e[0] == "gnd", e[1] == "gnd") for e in BR]+[(False, False)]*(len(PCS)-len(BR)), pitch)
    for k in range(len(PCS)): LB[k, k] += rl[k][3]; rl[k][3] = LB[k, k]
    lout = next(k for k in range(len(PCS)) if rl[k][2] == b.DCR)
    rl.append([ld, P("J2", 1), b.vout/b.I, 1e-10, 0., 0.])     # output is measured across the load itself
    rl += [[sd, P("U1", 7), 4e-3, .5e-9, 0., 0.], [P("U1", 8), 0, .1e-3, .2e-9, 0., 0.]]
    cap += [[kd, P("D1", 1), CJ, 0.], [sd, 0, 60e-12, 0.]]; hot = {}
    pc = lambda r, k: R["pads"][pid[(r, k)]][:2]
    # nodes left floating by unrelated nets do no harm: every node has a tiny leak to ground
    return dict(BR=BR, LB=LB, rl=rl, cap=cap, sw=[vd, sd], dd=[P("D1", 1), kd], nodes=nodes, sense=P("RT", 0), out=(ld, P("J2", 1)), detour=hot, dgnd=P("D1", 1), vin=P("U1", 1))

def simulate(b, c, periods=30):
    rl, cap = np.array(c["rl"], float), np.array(c["cap"], float); keep = sorted({int(i) for i in rl[:, :2].ravel()} | {int(i) for i in cap[:, :2].ravel()} | {0}); ix = {k: i for i, k in enumerate(keep)}; m = lambda k: ix[int(k)]
    # drop nets that carry no power (BOOT, FB, EN, SS): keep only nodes connected to the power circuit
    la = np.array([[m(a), m(q)] for a, q in rl[:, :2]], np.int32); par = list(range(len(keep)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    ca = np.array([[m(a), m(q)] for a, q in cap[:, :2]], np.int32); sw = np.array([m(q) for q in c["sw"]], np.int32); dd = np.array([m(q) for q in c["dd"]], np.int32)
    for a, q in list(la)+list(ca)+[sw, dd]: par[fd(a)] = fd(q)
    live = [i for i in range(len(keep)) if fd(i) == fd(0)]; jx = {i: k for k, i in enumerate(live)}; sel = np.array([a in jx for a, _ in la]); mm = lambda A: np.array([jx[int(i)] for i in A.ravel()], np.int32).reshape(A.shape)
    la, lp, ca, sw, dd = mm(la[sel]), rl[sel][:, 2:].copy(), mm(ca), mm(sw), mm(dd); lp = np.ascontiguousarray(lp); cp = np.ascontiguousarray(cap[:, 2:]); LF = np.diag(rl[:, 3]); nb = len(c['LB']); LF[:nb, :nb] = c['LB']; LF = np.ascontiguousarray(LF[np.ix_(sel, sel)]); g = lambda k: jx[m(k)]
    pr = np.array([g(c["out"][0]), g(c["out"][1]), sw[1], dd[0], sw[0], dd[1]], np.int32); out = np.zeros((9000, 7)); no = I(); loss = np.zeros(len(la)+2); du = D()
    ii = np.flatnonzero(sel); kl = next(k for k, i in enumerate(ii) if rl[i][2] == b.DCR)
    r = C.sim(len(live), len(la), ip(la), dp(lp), dp(LF), len(ca), ip(ca), dp(cp), ip(sw), D(RON), D(TR), ip(dd), D(VF), D(RD), D(1/FSW), D(b.vin), D((b.vout+VF)/(b.vin-.1)), D(b.vset), g(c["sense"]), kl, D(b.I), D(b.L), D(30e-6), periods, 6, ip(pr), len(out), ctypes.byref(no), dp(out), dp(loss), ctypes.byref(du))
    if r: raise RuntimeError(f"sim {r} nodes={len(live)}")
    w = out[:no.value]; ii = np.flatnonzero(sel); LS = {}
    dcr = next(k for k, i in enumerate(ii) if rl[i][2] == b.DCR); load = next(k for k, i in enumerate(ii) if abs(rl[i][2]-b.vout/b.I) < 1e-12)
    amp = [math.sqrt(max(loss[k], 0)/rl[i][2]) for k, i in enumerate(ii) if i < len(c['BR'])]; brs = [c['BR'][i] for i in ii if i < len(c['BR'])]
    return dict(w=w, amps=list(zip(brs, amp)), duty=du.value, p_sw=loss[-2], p_d=loss[-1], p_l=loss[dcr], p_out=loss[load], p_cu=float(sum(loss[k] for k in range(len(la)) if k not in (dcr, load) and rl[ii[k]][4] == 0)))

def temps(b, R, s, amb=40., h=12.):
    nx, ny = b.W, b.H; k0 = .3*H_BRD/2*1e-3; kc = 390*T_CU; cu = np.zeros((nx*4+1, ny*4+1), bool)
    gx, gy = np.arange(nx*4+1)/4, np.arange(ny*4+1)/4
    for x0, y0, x1, y1, w, l, n in merge([list(q) for q in R["segs"]]):
        if l: continue
        n_ = int(math.hypot(x1-x0, y1-y0)/.25)+1; rr = w/2
        for t in np.linspace(0, 1, n_+1): x, y = x0+t*(x1-x0), y0+t*(y1-y0); i0, i1, j0, j1 = max(0, round((x-rr)*4)), round((x+rr)*4)+1, max(0, round((y-rr)*4)), round((y+rr)*4)+1; cu[i0:i1, j0:j1] = True
    box = lambda p: (slice(max(0, round((p[0]-p[2]/2)*4)), round((p[0]+p[2]/2)*4)+1), slice(max(0, round((p[1]-p[3]/2)*4)), round((p[1]+p[3]/2)*4)+1))
    for p in R["pads"]: cu[box(p)] = True
    f = lambda m: m[:-1, :-1].reshape(nx, 4, ny, 4).mean((1, 3)); kt = np.ascontiguousarray(k0+kc*f(cu.astype(float))); kb = np.ascontiguousarray(k0+kc*f(R["plane"].astype(float)[:nx*4+1, :ny*4+1])); gz = np.full((nx, ny), .3*1e-6/(H_BRD*1e-3))
    for x, y, n in R["vias"]: gz[min(nx-1, int(x)), min(ny-1, int(y))] += 390*math.pi*.3e-3*25e-6/(H_BRD*1e-3)
    q = np.zeros((nx, ny)); srcs = {"U1": ([8], s["p_sw"]+.05, 8.), "D1": ([0, 1], s["p_d"], 12.), "L1": ([0, 1], s["p_l"]+.05, 10.)}; own = {o: k for k, o in enumerate(R["own"])}; W = {}
    for r, (ks, p, th) in srcs.items():
        m = np.zeros_like(cu, float)
        for k in ks: m[box(R["pads"][own[(r, k)]])] = 1
        m = f(m); W[r] = m/m.sum(); q += p*W[r]
    q += s["p_cu"]/(nx*ny); T = np.zeros(2*nx*ny)
    if C.heat(nx, ny, dp(kt), dp(kb), dp(gz), dp(np.ascontiguousarray(q)), D(h), dp(T)): raise RuntimeError("heat")
    T = amb+T.reshape(nx, ny, 2); return {r: float((T[..., 0]*W[r]).sum()+p*th) for r, (ks, p, th) in srcs.items()}, T

def pickup(R, vin=VIN):
    """APPROXIMATE: switching-node noise coupled into the voltage-sensing net, from spacing over the plane (mV)."""
    def pts(net):
        o = [(p[0], p[1], max(p[2], p[3])) for p in R["pads"] if p[4] == net]
        for x0, y0, x1, y1, w, l, n in R["segs"]:
            if n == net: o.append(((x0+x1)/2, (y0+y1)/2, math.hypot(x1-x0, y1-y0)))
        return np.array(o)
    a, s = pts(NI["FB"]), pts(NI["SW"]); d = np.hypot(a[:, None, 0]-s[None, :, 0], a[:, None, 1]-s[None, :, 1]).min(1); cc = float((.04*a[:, 2]/(1+(d/H_BRD)**2)).sum())
    return 1e3*vin*cc/(cc+12+.1*a[:, 2].sum())

VIA_A = .84          # A per 0.3 mm via (principle TH-044, rule of thumb)
track_A = lambda w, dT=30.: .0756*dT**.4375*(1550*w*T_CU*1e3)**(.5*dT**.0301)*.9      # ECSS-027 closed-form fit with the ECSS-028 outer-layer factor
def current_load(s):
    """Worst share of the allowed current in any via and any power track (1 = at the limit). Tracks shorter than 2 mm may carry twice as much (after ECSS-031)."""
    v = t = 0.
    for (_, _, _, ps), i in s["amps"]:
        L = {}
        for p in ps:
            if p[6] < 0: v = max(v, i/VIA_A)
            else: L[p[6]] = L.get(p[6], 0.)+math.hypot(p[3]-p[0], p[4]-p[1])
        for w, l in L.items(): t = max(t, i/(track_A(w)*(2 if l < 2 else 1)))
    return v, t

def netlen(R, n): s = R["segs"]; s = s[s[:, 6] == NI[n]]; return float(np.hypot(s[:, 2]-s[:, 0], s[:, 3]-s[:, 1]).sum())

def measure(b, P, **kw):
    """Everything the score needs. None for electrical values when the board is not fully connected."""
    R = route(b, P, **kw); npad = sum(1 for p in R["pads"]); m = dict(open=R["open"], share=max(0., 1-R["open"]/12), R=R)
    if R["open"]: return m
    c = circuit(b, R, b.pitches[-1]); s = simulate(b, c); T, TT = temps(b, R, s); w = s["w"]; dt = np.gradient(w[:, 0]); vo = w[:, 1]-w[:, 2]
    m.update(vout=float((vo*dt).sum()/dt.sum()), ripple=float(np.ptp(vo)*1e3), stress=float(max(w[:, 3].max(), (w[:, 5]-w[:, 3]).max(), (w[:, 6]-w[:, 4]).max())), temp=max(T.values()), temps=T, lim=limits(b), pick=pickup(R, b.vin),
             boot=netlen(R, "BOOT"), via_load=current_load(s)[0], track_load=current_load(s)[1], loss=float(s["p_sw"]+s["p_d"]+s["p_l"]+s["p_cu"]+.05), cu=s["p_cu"], nvia=len(R["vias"]), length=float(np.hypot(R["segs"][:, 2]-R["segs"][:, 0], R["segs"][:, 3]-R["segs"][:, 1]).sum()), wave=w, field=TT, circ=c, duty=s["duty"])
    for z in b.pitches[:-1]:
        w = simulate(b, circuit(b, R, z))["w"]; m["ripple"] = max(m["ripple"], float(np.ptp(w[:, 1]-w[:, 2])*1e3)); m["stress"] = float(max(m["stress"], w[:, 3].max(), (w[:, 5]-w[:, 3]).max(), (w[:, 6]-w[:, 4]).max()))
    xs = [P[r][0]+q*body(r, P[r][2])[0]/2 for r in MOV for q in (-1, 1)]; ys = [P[r][1]+q*body(r, P[r][2])[1]/2 for r in MOV for q in (-1, 1)]; m["area"] = (max(xs)-min(xs))*(max(ys)-min(ys)); return m

# Training limits, fixed on 24 December 2026 before any training. Wobble and spikes are stricter than the final limits in verify/limits.json,
# to leave room for the remaining gap between this simulator and the outside tools. Chosen as typical margins, not taken from a product.
def limits(b):
    """Same limits as version 1 at 12 V in and 3.3 V out; wobble scales with the output voltage, and inputs above 12 V use a 30 V class chip instead of 22 V."""
    return dict(vout=(b.vout*.985, b.vout*1.015), ripple=28.*b.vout/3.3, stress=21.3 if b.vin <= 12 else 29., temp=125., pick=60., current=1.)
def specs(m):
    L = m["lim"]; cur = max(m["via_load"], m["track_load"])
    return [("Output voltage", f"{m['vout']:.2f} V (needs {L['vout'][0]:.2f} to {L['vout'][1]:.2f})", L["vout"][0] <= m["vout"] <= L["vout"][1]), ("Output steadiness", f"{m['ripple']:.0f} mV wobble (max {L['ripple']:.0f})", m["ripple"] <= L["ripple"]),
            ("Voltage spikes on the chip", f"{m['stress']:.1f} V (max {L['stress']})", m["stress"] <= L["stress"]), ("Hottest part", f"{m['temp']:.0f} °C (max 125)", m["temp"] <= L["temp"]), ("Noise on voltage sensing", f"{m['pick']:.0f} mV, estimate (max 60)", m["pick"] <= L["pick"]),
            ("Copper carries the current", f"{100*cur:.0f}% of the guideline (max 100%)", cur <= L["current"])]
LOCK = json.loads((HERE/"reward_lock.json").read_text()); LOCK_ID = hashlib.sha256((HERE/"reward_lock.json").read_bytes()).hexdigest()[:12]
def efficiency_vector(b, m):
    """Separate 0..1 figures, always recorded unreduced."""
    c = lambda v: float(min(1., max(0., v))); return dict(cool=c((125-m["temp"])/60), low_copper_loss=c(1-m["cu"]/b.I**2/.03), small=c(1-m["area"]/(b.W*b.H)), short=c(1-m["length"]/250), few_vias=c(1-(m["nvia"]-20)/20))
def efficiency(b, m): e = efficiency_vector(b, m); return sum(LOCK["efficiency_weights"][k]*v for k, v in e.items())
def gates(b, m):
    """In order; a gate counts only if every earlier gate is cleared. m None = placement incomplete."""
    g = [m is not None]; g.append(g[0] and m["open"] == 0); g.append(g[1] and all(s[2] for s in specs(m))); return g
def score(b, m):
    """Milestones only for gates fully cleared, no credit for 'nearly'. Efficiency counts only for a board that works."""
    g = gates(b, m); return sum(w for w, k in zip(LOCK["milestones"], g) if k)+(LOCK["efficiency_share"]*efficiency(b, m) if g[-1] else 0.)
