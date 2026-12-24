"""Measured cost/accuracy of the cheap-evaluation techniques on this PDN problem. Writes results/numerics.json"""
import json, time, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spla, torch, pdn, rl
torch.set_num_threads(1); st = pdn.Stack(); b = pdn.make_board(9000); ref = 3; out = {}
rng = np.random.default_rng(0); S = [int(x) for x in rng.choice(np.flatnonzero(b.free), 8, replace=False)]
def tm(f, n=5): t = [time.perf_counter() for _ in [0]]; r = [f() for _ in range(n)][-1]; return (time.perf_counter()-t[0])/n, r
t_full, zf = tm(lambda: pdn.direct_port_z(b, ref, S, pdn.CAP_SEQ), 3)
t_tab, Z = tm(lambda: pdn.tabulate(b, ref), 1); t_wb, zw = tm(lambda: pdn.port_z(Z, S, pdn.CAP_SEQ), 500)
out["low_rank_update"] = dict(full_refactor_s=t_full, tabulate_once_s=t_tab, per_layout_s=t_wb, speedup_per_layout=t_full/t_wb, breakeven_layouts=t_tab/(t_full-t_wb), max_rel_err=float(np.max(np.abs(zw/zf-1))))
# Projection MOR over frequency, constant (DC) conductor loss so that Y(s) = Gz(s)-structured first-order MNA: E x' = -A x + B u
nx, ny = pdn.NX*ref, pdn.NY*ref; dx, dy = pdn.PX/ref, pdn.PY/ref; D = lambda n: sp.diags([-np.ones(n-1), np.ones(n-1)], [0, 1], shape=(n-1, n))
I = sp.vstack([sp.kron(D(nx), sp.eye(ny)), sp.kron(sp.eye(nx), D(ny))]).tocsr(); nb1 = (nx-1)*ny; N = nx*ny
sq = np.r_[np.full(nb1, dx/dy), np.full(I.shape[0]-nb1, dy/dx)]; R = 2/(pdn.SIGMA_CU*st.t_cu)*sq; L = pdn.MU0*st.d*sq
v = pdn.node(ref, *b.vrm); inc = sp.csr_matrix(([1.], ([0], [v])), shape=(1, N)); I = sp.vstack([I, inc]); R = np.r_[R, pdn.VRM[0]]; L = np.r_[L, pdn.VRM[1]]
C = pdn.EPS0*st.er*dx*dy/st.d*np.ones(N)
A = sp.bmat([[None, I.T], [-I, sp.diags(R)]]).tocsc(); E = sp.diags(np.r_[C, L]).tocsc()
ports = [pdn.node(ref, *p) for p in b.pins]+[pdn.node(ref, *pdn.site_xy(np.array(s))) for s in S]; B = np.zeros((A.shape[0], len(ports))); B[ports, range(len(ports))] = 1
H = lambda f: B.T@spla.splu((A+2j*np.pi*f*E).tocsc()).solve(B.astype(complex))
t0 = time.perf_counter(); full = np.array([H(f) for f in pdn.FREQS]); t_hf = time.perf_counter()-t0
rows = []
for q in (1, 2, 3, 4):
    t0 = time.perf_counter(); s0 = 2*np.pi*1e8; lu = spla.splu((A+s0*E).tocsc()); V = np.zeros((A.shape[0], 0)); X = lu.solve(B)       # block Krylov at a real shift (PRIMA-type congruence)
    for _ in range(q): X = X-V@(V.T@X); X = X-V@(V.T@X); Q, _ = np.linalg.qr(X); V = np.c_[V, Q]; X = lu.solve(E@Q)
    # split voltage and current parts (SPRIM-type, structure preserving); the unsplit basis was unusable at odd orders
    split = lambda M: (lambda u, sv: u[:, sv > 1e-12*sv[0]])(*np.linalg.svd(M, full_matrices=False)[:2]); V1, V2 = split(V[:N]), split(V[N:])
    V = np.block([[V1, np.zeros((N, V2.shape[1]))], [np.zeros((V.shape[0]-N, V1.shape[1])), V2]])
    Ar, Er, Br = V.T@(A@V), V.T@(E@V), V.T@B; build = time.perf_counter()-t0
    t0 = time.perf_counter(); red = np.array([Br.T@np.linalg.solve(Ar+2j*np.pi*f*Er, Br) for f in pdn.FREQS]); ev = time.perf_counter()-t0
    rows.append(dict(moments=q, order=V.shape[1], build_s=build, sweep_s=ev, max_rel_err=float(np.max(np.abs(red-full).max((1, 2))/np.abs(full).max((1, 2))))))
out["krylov_mor"] = dict(full_order=A.shape[0], full_sweep_s=t_hf, reduced=rows)
# Adjoint/autograd sensitivity of cost to each capacitor's mounted inductance vs central finite differences
Zt = torch.tensor(Z); s = torch.tensor(S)+4; w = torch.tensor(2*np.pi*pdn.FREQS)
def J(Ls):
    z = rl.ZC.T[:, :]+1j*w[:, None]*Ls[None]; M = Zt[:, s[:, None], s]+torch.diag_embed(z); X = torch.linalg.solve(M, Zt[:, s, :4])
    zz = (torch.einsum('fii->fi', Zt[:, :4, :4])-torch.einsum('fpi,fip->fp', Zt[:, :4, s], X)).abs(); return torch.clamp(torch.log2(zz/rl.ZT[:, None]), min=0).mean()
x = torch.zeros(8, dtype=torch.float64, requires_grad=True); t0 = time.perf_counter(); J(x).backward(); tg = time.perf_counter()-t0
h = 1e-13; fd = np.array([(J(torch.eye(8, dtype=torch.float64)[i]*h)-J(-torch.eye(8, dtype=torch.float64)[i]*h)).item()/(2*h) for i in range(8)])
out["adjoint_gradient"] = dict(seconds=tg, max_rel_err_vs_fd=float(np.max(np.abs(x.grad.numpy()/fd-1))), d_cost_per_nH=(x.grad.numpy()*1e-9).tolist())
# Fidelity gap: rank correlation with the fine model, on random and on good layouts
rk = lambda a: np.argsort(np.argsort(a)); Zc = pdn.tabulate(b, 1); free = np.flatnonzero(b.free); dist = rl.pin_dist(b).min(1)
R_ = [rng.choice(free, 8, replace=False) for _ in range(500)]; near = free[np.argsort(dist[free])[:30]]; G_ = [rng.choice(near, 8, replace=False) for _ in range(500)]
c = lambda Z, L: np.array([pdn.cost(pdn.port_z(Z, l, pdn.CAP_SEQ)) for l in L]); d = lambda L: np.array([np.log1p(dist[l]/1e-3).sum() for l in L])
for n, L_ in (("random_layouts", R_), ("near_pin_layouts", G_)):
    cf = c(Z, L_); out["fidelity_"+n] = dict(spearman_coarse=float(np.corrcoef(rk(cf), rk(c(Zc, L_)))[0, 1]), spearman_distance_rule=float(np.corrcoef(rk(cf), rk(d(L_)))[0, 1]))
json.dump(out, open("results/numerics.json", "w"), indent=1); print(json.dumps(out, indent=1))
