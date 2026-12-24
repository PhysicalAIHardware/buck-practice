"""The policy: a small image network that places 12 parts one at a time, then picks 4 routing options. Every episode is exactly 13 decisions."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, buck as B
NX, NY = 47, 37; REFS = ["J1", "J2"]+B.MOV; RI = {r: i for i, r in enumerate(REFS)}; NS = len(B.MOV)
WIDTH = [.6, 1., 1.4]; ORDER = [(1, 3, 0, 2, 4, 5, 6, 7), (0, 3, 1, 2, 4, 5, 6, 7), (2, 3, 1, 0, 4, 5, 6, 7)]
def route_args(q): w = B.WM0.copy(); w[:3] *= [WIDTH[int(k)] for k in q[:3]]; return dict(wm=w, order=ORDER[int(q[3])])
class Geo:
    """Tables and batched state pictures, on the training device."""
    def __init__(s, dev):
        s.dev = dev; t = lambda a: torch.tensor(np.array(a), dtype=torch.float32, device=dev); s.X = t(np.arange(NX))[:, None]; s.Y = t(np.arange(NY))[None]
        s.body = t([[B.body(r, k) for k in range(4)] for r in REFS]); s.pad = {r: t([[p[:2] for p in B.pads(r, 0, 0, k)] for k in range(4)]) for r in REFS}; s.net = {r: [B.NI[p[4]] for p in B.PARTS[r][2]] for r in REFS}
    def start(s, boards):
        P = np.zeros((len(boards), 14, 3), np.float32)
        for i, b in enumerate(boards):
            for r in ("J1", "J2"): P[i, RI[r]] = b.fixed[r]
        return torch.tensor(P, device=s.dev), torch.tensor([[b.W, b.H, b.I, b.vin, b.vout] for b in boards], dtype=torch.float32, device=s.dev)
    def pads(s, P, r): p = P[:, RI[r]]; return s.pad[r][p[:, 2].long()]+p[:, None, :2]
    def state(s, P, G, k):
        """Legal-position mask, designer's distance cost, and picture, before placing part k (k = 12: finished)."""
        n = len(P); placed = REFS[:2+k]; W, H = G[:, 0, None, None, None], G[:, 1, None, None, None]; X, Y = s.X[None, None], s.Y[None, None]
        occ = torch.zeros(n, NX, NY, device=s.dev); dist = torch.ones(n, 8, NX, NY, device=s.dev)
        bx = [(P[:, RI[q]], s.body[RI[q]][P[:, RI[q], 2].long()]) for q in placed]
        for p, wh in bx: occ = torch.maximum(occ, (((s.X-p[:, 0, None, None]).abs() < wh[:, 0, None, None]/2) & ((s.Y-p[:, 1, None, None]).abs() < wh[:, 1, None, None]/2)).float())
        for q in placed:
            pp = s.pads(P, q)
            for j, net in enumerate(s.net[q]): dist[:, net] = torch.minimum(dist[:, net], ((s.X-pp[:, j, 0, None, None]).abs()+(s.Y-pp[:, j, 1, None, None]).abs())/20)
        inside = ((s.X[None] <= G[:, 0, None, None]) & (s.Y[None] <= G[:, 1, None, None])).float()
        if k == NS: M = torch.ones(n, 4, NX, NY, dtype=torch.bool, device=s.dev); J = torch.zeros(n, 4, NX, NY, device=s.dev)
        else:
            ref = B.MOV[k]; wh = s.body[RI[ref]][None]; w, h = wh[:, :, 0, None, None], wh[:, :, 1, None, None]
            M = (X-w/2 >= .4-1e-4) & (X+w/2 <= W-.4+1e-4) & (Y-h/2 >= .4-1e-4) & (Y+h/2 <= H-.4+1e-4)
            for p, a in bx: M = M & ~(((X-p[:, 0, None, None, None]).abs() < (a[:, 0, None, None, None]+w)/2-1e-4) & ((Y-p[:, 1, None, None, None]).abs() < (a[:, 1, None, None, None]+h)/2-1e-4))
            J = torch.zeros(n, 4, NX, NY, device=s.dev)
            for net, q, j, wt in B.PULL[ref]:
                i = s.net[ref].index(B.NI[net]); t = s.pads(P, q)[:, j]; o = s.pad[ref][:, i]; J = J+wt*((X+o[None, :, 0, None, None]-t[:, 0, None, None, None]).abs()+(Y+o[None, :, 1, None, None]-t[:, 1, None, None, None]).abs())
            if ref == "U1": a, c = P[:, 0], P[:, 1]; cx = .5*a[:, 0]+.2*c[:, 0]+.15*G[:, 0]; cy = .5*a[:, 1]+.2*c[:, 1]+.15*G[:, 1]; J = .3*J+3*((X-cx[:, None, None, None]).abs()+(Y-cy[:, None, None, None]).abs())
            J = J-torch.where(M, J, torch.full_like(J, 1e9)).flatten(1).amin(1)[:, None, None, None]
        c = lambda v: v[:, None, None, None].expand(n, 1, NX, NY)
        img = torch.cat([occ[:, None], inside[:, None], dist, M.float(), (J/40).clamp(0, 3), c(G[:, 2]-2), c(G[:, 0]/40-1), c(G[:, 1]/32-1), (X/47).expand(n, 1, NX, NY), (Y/37).expand(n, 1, NX, NY), c(G[:, 3]/6-2), c(G[:, 4]/2-1.65)], 1)
        return M, J, img
class Block(nn.Module):
    def __init__(s, c, d): super().__init__(); s.a = nn.Conv2d(c, c, 3, padding=d, dilation=d); s.b = nn.Conv2d(c, c, 3, padding=1); s.n = nn.GroupNorm(8, c); s.m = nn.GroupNorm(8, c); s.f = nn.Linear(32, 2*c)
    def forward(s, x, e): g, h = s.f(e)[:, :, None, None].chunk(2, 1); return x+s.b(F.silu(s.m(s.a(F.silu(s.n(x)*(1+g)+h)))))
class Policy(nn.Module):
    def __init__(s, c=64):
        super().__init__(); s.emb = nn.Embedding(NS+1, 32); s.stem = nn.Conv2d(25, 32, 3, padding=1); s.down = nn.Conv2d(32, c, 4, stride=2, padding=1); s.up = nn.Conv2d(c+32, 48, 3, padding=1); s.blocks = nn.ModuleList(Block(c, d) for d in (1, 2, 4, 8, 1)); s.head = nn.Conv2d(48, 4, 1); s.rt = nn.Linear(2*c, 12); s.sc = nn.Parameter(torch.full((NS,), -.7))
        for l in (s.head, s.rt): nn.init.zeros_(l.weight); nn.init.zeros_(l.bias)
        with torch.no_grad(): s.rt.bias[[1, 4, 7, 9]] = 1.5
    def forward(s, st, k):
        M, J, img = st; e = s.emb(torch.full((len(img),), k, device=img.device)); z = F.silu(s.stem(F.pad(img, (0, 1, 0, 1)))); x = s.down(z)
        for b in s.blocks: x = b(x, e)
        x = F.silu(x)
        if k == NS: return F.log_softmax(s.rt(torch.cat([x.mean((2, 3)), x.amax((2, 3))], 1)).view(-1, 4, 3), -1)
        y = F.silu(s.up(torch.cat([F.interpolate(x, scale_factor=2.), z], 1)))[:, :, :NX, :NY]; return F.log_softmax((s.head(y)-s.sc[k].exp()*J).masked_fill(~M, -1e9).flatten(1), -1)
def load(net, path, dev):
    """Loads a saved policy. Version 1 files lack the two voltage inputs; those start at zero, so behaviour at 12 V to 3.3 V is unchanged."""
    d = torch.load(path, map_location=dev); w = d["stem.weight"]
    if w.shape[1] == 23: d["stem.weight"] = torch.cat([w, torch.zeros(w.shape[0], 2, *w.shape[2:], device=w.device)], 1)
    net.load_state_dict(d)
def put(P, k, a): P = P.clone(); P[:, 2+k, 0] = (a//NY % NX).float(); P[:, 2+k, 1] = (a % NY).float(); P[:, 2+k, 2] = (a//(NX*NY)).float(); return P
@torch.no_grad()
def rollout(net, geo, boards, greedy=False):
    """Returns final positions, actions (n, 16) and log-probabilities (n, 13). A dead end (no legal spot) is flagged and scores 0."""
    P, G = geo.start(boards); A, L = [], []; dead = torch.zeros(len(P), dtype=torch.bool, device=P.device)
    for k in range(NS):
        st = geo.state(P, G, k); lp = net(st, k); dead |= ~st[0].flatten(1).any(1); a = lp.argmax(1) if greedy else torch.multinomial(lp.exp().cpu(), 1)[:, 0].to(P.device); A.append(a[:, None]); L.append(lp.gather(1, a[:, None])); P = put(P, k, a)
    lp = net(geo.state(P, G, NS), NS); q = lp.argmax(-1) if greedy else torch.multinomial(lp.exp().cpu().view(-1, 3), 1).view(-1, 4).to(P.device)
    return P, G, torch.cat(A+[q], 1), torch.cat(L+[lp.gather(2, q[..., None]).sum((1, 2))[:, None]], 1), dead.cpu().numpy()
def as_dict(b, p): return {**b.fixed, **{r: (float(p[2+i, 0]), float(p[2+i, 1]), int(p[2+i, 2])) for i, r in enumerate(B.MOV)}}
def evaluate(a):
    """One finished board: route, simulate, score. Runs in a worker process."""
    b, p, q, dead = a
    if dead: return 0., [False]*3, None, None
    try: m = B.measure(b, as_dict(b, p), **route_args(q))
    except RuntimeError: return .3, [True, True, False], None, None      # simulation broke down: counts as not working
    return B.score(b, m), B.gates(b, m), None if m["open"] else [bool(s[2]) for s in B.specs(m)], None if m["open"] else B.efficiency_vector(b, m)
