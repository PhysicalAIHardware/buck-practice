"""Batched decap-placement MDP and a compact PPO with a fully convolutional policy.

State : per-site feature maps + index of the next capacitor in the fixed sequence.
Action: site for the next capacitor. Episode: 8 placements.
Invalid action (blocked or occupied site): the capacitor is not placed.

Arms
  std       : no mask; terminal reward = -cost_fine; penalty per invalid action
  mask      : std + action mask                                   (ablation)
  knowledge : mask + potential shaping from closed-form rule      (distance -> loop inductance)
  physics   : mask + potential shaping from coarse plane model    (Woodbury update)
  proxy     : mask + closed-form rule only, no electrical reward  (reward-hacking probe)
Shaping is potential based, F = Phi(s') - Phi(s) with Phi(terminal) = 0 and gamma = 1, so it leaves
the optimal policy unchanged (Ng, Harada & Russell 1999). `proxy` deliberately is not.
"""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
import pdn
from pdn import N_SITES, NX, NY, CAP_SEQ

K = len(CAP_SEQ)
XY = pdn.site_xy(np.arange(N_SITES))
INVALID_PENALTY = 0.25
DEV = "mps" if torch.backends.mps.is_available() else "cpu"   # network only; circuit solves stay on CPU in float64
ZC = torch.tensor(np.stack([pdn.ZCAPS[k] for k in CAP_SEQ]), dtype=torch.complex128)      # (K,F)
ZT = torch.tensor(pdn.z_target())


def pin_dist(b):
    return np.linalg.norm(XY[:, None]-b.pins[None], axis=2)          # (S,4) m


class Data:
    """Tabulated boards. Zf = fine (oracle), Zc = coarse (cheap physics)."""
    def __init__(self, seeds, workers=None):
        self.boards = [pdn.make_board(int(s)) for s in seeds]
        self.Zf = torch.tensor(np.stack([pdn.tabulate(b, 3) for b in self.boards]))
        self.Zc = torch.tensor(np.stack([pdn.tabulate(b, 1) for b in self.boards]))
        self.free = torch.tensor(np.stack([b.free for b in self.boards]))
        self.dist = torch.tensor(np.stack([pin_dist(b) for b in self.boards]))
        f = []
        for b, d in zip(self.boards, self.dist.numpy()):
            v = np.linalg.norm(XY-np.array(b.vrm), axis=1)
            ic = (np.abs(XY-np.array(b.ic)) < pdn.IC_HALF).all(1)
            f.append(np.stack([b.free, ic, d.min(1)*50, *(np.exp(-d/5e-3).T), v*25,
                               np.minimum(XY[:, 0], pdn.W-XY[:, 0])*50, np.minimum(XY[:, 1], pdn.H-XY[:, 1])*50]))
        self.feat = torch.tensor(np.stack(f), dtype=torch.float32)   # (B,10,S)

    def save(self, p): torch.save(self.__dict__, p)
    @classmethod
    def load(cls, p):
        o = cls.__new__(cls); o.__dict__ = torch.load(p, weights_only=False); return o


def batch_cost(Z, bi, sites, kidx):
    """cost for a batch: Z (B,F,N,N); bi (E,), sites (E,m) with -1 = unplaced; kidx (E,m) cap index."""
    E, m = sites.shape; nF = Z.shape[1]
    Zpp = Z[bi][:, :, range(4), range(4)] if m == 0 else None
    if m == 0:
        z = Zpp.abs()
    else:
        ok = sites >= 0; s = torch.where(ok, sites+4, torch.zeros_like(sites))
        ii = bi[:, None, None]; ff = torch.arange(nF)[None, :, None]
        A = Z[bi[:, None, None, None], ff[..., None], s[:, None, :, None], s[:, None, None, :]].clone()
        okk = (ok[:, None, :, None] & ok[:, None, None, :])
        A = torch.where(okk, A, torch.zeros((), dtype=A.dtype))
        diag = torch.where(ok[:, :, None], ZC[kidx], torch.ones((), dtype=ZC.dtype)).permute(0, 2, 1)
        A = A + torch.diag_embed(diag)
        P = torch.arange(4)
        B = Z[bi[:, None, None, None], ff[..., None], s[:, None, :, None], P[None, None, None, :]]
        B = torch.where(ok[:, None, :, None], B, torch.zeros((), dtype=B.dtype))
        X = torch.linalg.solve(A, B)
        z0 = Z[ii, ff, P[None, None], P[None, None]]
        z = (z0 - (B*X).sum(2)).abs()                                 # reciprocity: Z_ps = Z_sp^T
    return torch.clamp(torch.log2(z/ZT[None, :, None]), min=0).mean((1, 2))


def rule_potential(dist, bi, sites):
    """Closed-form rule: plane spreading inductance grows ~ ln(r/r0) with cap-pin distance.
    Phi = -mean over placed caps of ln(1 + r_min/r0). PROPOSED proxy, r0 = 1 mm; blind to which pin is served."""
    ok = sites >= 0
    r = dist[bi].min(2).values.gather(1, sites.clamp(min=0))
    return -(torch.log1p(r/1e-3)*ok + np.log1p(30)*(~ok)).sum(1)/K


class Env:
    def __init__(self, data, arm, n, gen):
        self.d, self.arm, self.n, self.g = data, arm, n, gen
        self.masked = arm != "std"; self.oracle = 0; self.coarse = 0

    def reset(self):
        self.bi = torch.randint(len(self.d.boards), (self.n,), generator=self.g)
        self.start(); return self.obs()

    def start(self):
        self.t = 0; n = len(self.bi)
        self.sites = torch.full((n, K), -1); self.occ = torch.zeros(n, N_SITES, dtype=torch.bool)
        self.inv = torch.zeros(n); self.phi = self.potential()

    def potential(self):
        if self.arm == "physics":
            self.coarse += len(self.bi)
            return -batch_cost(self.d.Zc, self.bi, self.sites, torch.arange(K).expand(len(self.bi), K)).float()
        if self.arm in ("knowledge", "proxy"):
            return rule_potential(self.d.dist, self.bi, self.sites).float()
        return torch.zeros(len(self.bi))

    def valid(self): return self.d.free[self.bi] & ~self.occ

    def obs(self):
        n = len(self.bi); on = F.one_hot(torch.full((n,), min(self.t, K-1)), K).float()
        served = torch.zeros(n, 4)                                     # crude per-pin service level
        for j in range(self.t):
            ok = self.sites[:, j] >= 0
            served += torch.exp(-self.d.dist[self.bi, self.sites[:, j].clamp(min=0)]/5e-3).float()*ok[:, None]
        glob = torch.cat([on, served], 1)
        x = torch.cat([self.d.feat[self.bi], self.occ[:, None].float()], 1)
        return x, glob, (self.valid() if self.masked else torch.ones(n, N_SITES, dtype=torch.bool))

    def step(self, a):
        n = len(a); ok = self.valid()[range(n), a]
        self.sites[:, self.t] = torch.where(ok, a, torch.full_like(a, -1))
        self.occ[range(n), a] |= ok; self.inv += (~ok).float()
        self.t += 1; done = self.t == K
        r = -INVALID_PENALTY*(~ok).float()
        if done and self.arm != "proxy":
            self.oracle += n
            r = r - self.final_cost().float()
        if self.arm in ("knowledge", "physics"):
            new = torch.zeros(n) if done else self.potential()
            r = r + new - self.phi; self.phi = new
        elif self.arm == "proxy":
            new = self.potential(); r = r + new - self.phi; self.phi = new
        return r, done

    def final_cost(self):
        return batch_cost(self.d.Zf, self.bi, self.sites, torch.arange(K).expand(len(self.bi), K))


class Net(nn.Module):
    def __init__(self, c=32):
        super().__init__()
        self.inp = nn.Conv2d(11+K+4, c, 3, padding=1)
        self.c = nn.ModuleList([nn.Conv2d(c, c, 3, padding=p, dilation=p) for p in (1, 2, 4, 1)])
        self.pi = nn.Conv2d(c, 1, 1); self.v = nn.Sequential(nn.Linear(2*c, 64), nn.ReLU(), nn.Linear(64, 1))
        nn.init.zeros_(self.pi.weight); nn.init.zeros_(self.pi.bias)

    def forward(self, o):
        dev = self.pi.weight.device
        x, g, m = (q.to(dev) for q in o); n = len(x)
        x = torch.cat([x.view(n, -1, NX, NY), g[:, :, None, None].expand(-1, -1, NX, NY)], 1)
        h = F.relu(self.inp(x))
        for l in self.c: h = h+F.relu(l(h))
        lo = self.pi(h).flatten(1).masked_fill(~m, -1e9)
        return lo, self.v(torch.cat([h.mean((2, 3)), h.amax((2, 3))], 1))[:, 0]


def train(arm, data, seed, episodes=30000, n=128, lr=1e-3, ent0=0.02, log=None):
    torch.manual_seed(seed); g = torch.Generator().manual_seed(seed)
    net = Net().to(DEV); opt = torch.optim.Adam(net.parameters(), lr=lr); env = Env(data, arm, n, g)
    U = episodes//n
    for u in range(U):
        frac = u/U
        for q in opt.param_groups: q['lr'] = lr*(1-0.9*frac)
        o = env.reset(); buf = []
        for t in range(K):
            with torch.no_grad(): lo, v = (q.cpu() for q in net(o))
            dist = torch.distributions.Categorical(logits=lo); a = dist.sample()
            lp = dist.log_prob(a); r, done = env.step(a); buf.append((o, a, lp, v, r)); o = env.obs()
        adv, last, ret = [None]*K, torch.zeros(n), None
        for t in reversed(range(K)):                                    # GAE, gamma=1, lambda=0.95
            nv = buf[t+1][3] if t < K-1 else torch.zeros(n)
            last = buf[t][4]+nv-buf[t][3]+0.95*last; adv[t] = last
        cat = lambda f: torch.cat([f(b) for b in buf])
        X, G, M = (cat(lambda b, i=i: b[0][i]).to(DEV) for i in range(3)); A = cat(lambda b: b[1]).to(DEV); LP = cat(lambda b: b[2]).to(DEV)
        V = cat(lambda b: b[3]); AD = torch.cat(adv); R = AD+V; AD = ((AD-AD.mean())/(AD.std()+1e-8)).to(DEV); R = R.to(DEV)
        for ep in range(4):
            for ix in torch.randperm(len(A)).to(DEV).split(256):
                lo, v = net((X[ix], G[ix], M[ix])); d = torch.distributions.Categorical(logits=lo)
                ra = torch.exp(d.log_prob(A[ix])-LP[ix])
                pl = -torch.min(ra*AD[ix], ra.clamp(.8, 1.2)*AD[ix]).mean()
                loss = pl+0.5*F.mse_loss(v, R[ix])-ent0*(1-frac)*d.entropy().mean()
                opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), .5); opt.step()
        if log is not None and (u % 10 == 0 or u == U-1):
            log.append((int((u+1)*n), float(env.final_cost().mean()), float(env.inv.mean())))
    return net, dict(oracle=env.oracle, coarse=env.coarse)


@torch.no_grad()
def rollout(net, data, arm, samples=0, seed=0):
    """samples=0: greedy decode, zero oracle calls. Otherwise best of `samples` stochastic decodes (oracle picks)."""
    torch.manual_seed(seed); B = len(data.boards); r = max(1, samples)
    env = Env(data, "mask" if arm != "std" else "std", B*r, None)
    env.bi = torch.arange(B).repeat_interleave(r); env.start()
    for _ in range(K):
        lo = net(env.obs())[0].cpu(); a = lo.argmax(1) if samples == 0 else torch.distributions.Categorical(logits=lo).sample()
        env.step(a)
    # an invalid layout counts as worst (inf) when picking the best sample
    c = env.final_cost().view(B, r); inv = env.inv.view(B, r)
    pick = torch.where(inv > 0, c+1e3, c).argmin(1)
    return c[range(B), pick].numpy(), inv[range(B), pick].numpy(), env.sites.view(B, r, K)[range(B), pick].numpy()
