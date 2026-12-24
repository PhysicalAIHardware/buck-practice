"""Trains the policy. Stage 1 copies the best of several rule-based boards; stage 2 practises (PPO, each board tried 8 times, compared with its own average).
Uses only the locked score in reward_lock.json. Never calls the outside verifier.
usage: train.py data N | copy | practise ITERATIONS"""
import os; os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import sys, json, time, pathlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
import buck as B
WIDE = os.environ.get("BUCK_WIDE") == "1"; RES = B.HERE/"results"/("wide" if WIDE else "."); RES.mkdir(exist_ok=True); SPEC = "wide" if WIDE else None; K = 8; NW = 12; VAL = range(5000, 5100); LOG = RES/"train_log.json"      # practice boards use seeds from 100000 up
def example(seed):
    """Best of 8 varied rule-based boards for one random board, or None if none works."""
    import policy as Y
    b, g, best = B.Board(seed), np.random.default_rng(seed), None
    for t in range(8):
        P = B.rule_place(b, g, [0, 4, 8, 12, 16, 20, 25, 30][t]); q = [1, 1, 1, 0] if t < 2 else [*g.integers(3, size=3), g.integers(3)]
        if P is None: continue
        try: m = B.measure(b, P, **Y.route_args(q)); s = B.score(b, m)
        except RuntimeError: continue
        if s >= .5 and (best is None or s > best[0]): best = (s, [[P[r][0], P[r][1], P[r][2]] for r in B.MOV], [int(v) for v in q])
    return seed, best
def main():
    mode = sys.argv[1]
    if mode == "data":
        n = int(sys.argv[2]); t = time.time(); F = RES/"examples.json"; old = json.loads(F.read_text()) if F.exists() else {"tried": 0, "ex": []}; s0 = 100000+old["tried"]
        with ProcessPoolExecutor(NW) as ex: r = list(ex.map(example, range(s0, s0+n), chunksize=4))
        old["tried"] += n; old["ex"] += [[s, *b] for s, b in r if b]; F.write_text(json.dumps(old)); print(f"{len(old['ex'])} good examples from {old['tried']} boards, average score {np.mean([e[1] for e in old['ex']]):.3f}, {time.time()-t:.0f} s"); return
    import torch, policy as Y, show
    dev = "mps" if torch.backends.mps.is_available() else "cpu"; geo = Y.Geo(dev); torch.manual_seed(0); rng = np.random.default_rng(1); net = Y.Policy().to(dev)
    def run(ex, boards, greedy=False):
        P, G, A, L, d = Y.rollout(net, geo, boards, greedy); p, q = P.cpu().numpy(), A[:, Y.NS:].cpu().numpy(); r = list(ex.map(Y.evaluate, [(b, p[i], q[i], d[i]) for i, b in enumerate(boards)], chunksize=4)); return P, G, A, L, r
    def val(ex): r = run(ex, [B.Board(s, SPEC) for s in VAL], True)[4]; return float(np.mean([x[0] for x in r])), float(np.mean([x[1][2] for x in r])), float(np.mean([x[1][1] for x in r]))
    def logp(P, G, A, k):
        lp = net(geo.state(P, G, k), k); return (lp.gather(1, A[:, k:k+1])[:, 0], -(lp.exp()*lp.clamp(min=-50)).sum(1)) if k < Y.NS else (lp.gather(2, A[:, k:, None]).sum((1, 2)), -(lp.exp()*lp).sum((1, 2)))
    if mode == "copy":
        E = json.loads((RES/"examples.json").read_text())["ex"]; P, G = geo.start([B.Board(e[0]) for e in E]); a = np.array([[x*0+r*Y.NX*Y.NY+x*Y.NY+y for x, y, r in e[2]]+e[3] for e in E]); P[:, 2:] = torch.tensor(np.array([e[2] for e in E]), dtype=torch.float32, device=dev); A = torch.tensor(a, dtype=torch.long, device=dev)
        ep = int(sys.argv[2]) if len(sys.argv) > 2 else 8; opt = torch.optim.AdamW(net.parameters(), 1e-3); n = len(E); T = ep*(n//128); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 1e-3, T*(Y.NS+1)); t0 = time.time()
        with ProcessPoolExecutor(NW) as ex:
            print("before copying: score, works, connected", val(ex), flush=True)
            for e in range(ep):
                o = rng.permutation(n); tot = []
                for i in range(n//128):
                    j = torch.tensor(o[i*128:i*128+128], device=dev)
                    for k in rng.permutation(Y.NS+1): l = -logp(P[j], G[j], A[j], int(k))[0].mean(); opt.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.); opt.step(); sch.step(); tot.append(l.detach())
                print(f"pass {e+1}: loss {torch.stack(tot).mean().item():.3f}, {time.time()-t0:.0f} s", flush=True); show.say(f"Copying good examples: pass {e+1} of {ep}")
            v = val(ex); print("after copying: score, works, connected", v, flush=True)
        torch.save(net.state_dict(), RES/"copied.pt"); LOG.write_text(json.dumps([[0, *v]])); show.say(f"After copying: {v[1]:.0%} of 100 check boards work"); return
    # practise
    it = int(sys.argv[2]); ck = RES/"practised.pt"; H = json.loads(LOG.read_text()) if LOG.exists() else []; Y.load(net, ck if ck.exists() else B.HERE/"results/saved/policy_86pct_43520boards.pt" if WIDE else RES/"copied.pt", dev); opt = torch.optim.Adam(net.parameters(), 2e-4); done = H[-1][0] if H else 0; NB = 64; best = max((h[1] for h in H), default=0.)
    if (RES/"opt.pt").exists() and ck.exists(): opt.load_state_dict(torch.load(RES/"opt.pt", map_location=dev))
    for g_ in opt.param_groups: g_["lr"] = float(sys.argv[3]) if len(sys.argv) > 3 else 2e-4
    seed = 1_000_000+done; t0 = time.time(); demo = B.Board(5003)
    with ProcessPoolExecutor(NW) as ex:
        if not H: v = val(ex); H.append([0, *v]); best = v[0]; torch.save(net.state_dict(), RES/"best.pt"); print("start: score, works, connected", v, flush=True)
        for i in range(1, it+1):
            boards = [B.Board(seed+j, SPEC) for j in range(NB) for _ in range(K)]; seed += NB*K; P, G, A, L, r = run(ex, boards); s = np.array([x[0] for x in r]).reshape(NB, K); done += NB*K
            adv = s-s.mean(1, keepdims=True); adv = torch.tensor((adv/(adv.std()+1e-6)).ravel(), dtype=torch.float32, device=dev); kl = 0.
            for e in range(2):
                for k in rng.permutation(Y.NS+1):
                    k = int(k); o = torch.randperm(len(P), device=dev)
                    for j in o.chunk(2):
                        lp, ent = logp(P[j], G[j], A[j], k); u = lp-L[j, k]; q = u.exp(); loss = -torch.minimum(q*adv[j], q.clamp(.8, 1.2)*adv[j]).mean()-.002*ent.mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), .5); opt.step()
                    if e: kl += float((q-1-u).mean().detach())
            print(f"{done} boards: practice score {s.mean():.3f}, works {np.mean([x[1][2] for x in r]):.3f}, change {kl:.3f}, {time.time()-t0:.0f} s", flush=True)
            if i % 5 == 0 or i == it:
                v = val(ex); H.append([done, *v]); LOG.write_text(json.dumps(H)); torch.save(net.state_dict(), ck); torch.save(opt.state_dict(), RES/"opt.pt")
                if v[0] >= best: best = v[0]; torch.save(net.state_dict(), RES/"best.pt")
                print("   check boards: score, works, connected", [round(x, 3) for x in v], flush=True)
                show.push(train=[dict(n="share that work", c="#1d7f4f", d=[[h[0], h[2]] for h in H]), dict(n="average score", c="#2d7dc4", d=[[h[0], h[1]] for h in H])]); show.say(f"After {done:,} practice boards: {v[1]:.0%} of the check boards work")
                P1, _, A1, _, _ = Y.rollout(net, geo, [demo], True); Q = Y.as_dict(demo, P1[0].cpu().numpy()); m = B.measure(demo, Q, **Y.route_args(A1[0, Y.NS:].cpu().numpy())); show.push(board=show.view(demo, Q, m["R"])); show.result(demo, m)
if __name__ == "__main__": main()
