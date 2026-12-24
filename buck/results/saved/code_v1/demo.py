"""Shows the saved policy laying out given boards on the live page. usage: demo.py seed ..."""
import sys, time, torch, buck as B, policy as Y, show
g = Y.Geo("cpu"); n = Y.Policy(); n.load_state_dict(torch.load(B.HERE/"results/saved/policy_86pct_43520boards.pt", map_location="cpu"))
show.push(cmp=[["Outside exam, 30 secret boards", "Works"], ["Random placement", "0 of 30"], ["Simple rules", "13 of 30"], ["Search, 64 tries", "18 of 30"], ["Policy, one try", "26 of 30"], ["Policy, best of 64 tries", "27 of 30"]])
for s in map(int, sys.argv[1:]):
    b = B.Board(s); t = time.time(); P, _, A, _, _ = Y.rollout(n, g, [b], True); show.push(train=show.S.get("train")); m = show.play(b, Y.as_dict(b, P[0].numpy()), f"The trained policy lays out secret board {s}", .4); print(s, B.gates(b, m), m.get("nvia")); time.sleep(1.5)
