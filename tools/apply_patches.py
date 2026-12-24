"""Apply audit patches to dataset/{principles,annotations}.json (idempotent: run right after build_dataset.py). Usage: apply_patches.py AUDIT_DIR"""
import json, sys, glob, pathlib, collections
D = pathlib.Path(__file__).parents[1]/"dataset"; S = pathlib.Path(sys.argv[1])
P = json.load(open(D/"principles.json")); A = json.load(open(D/"annotations.json")); by = {p["id"]: p for p in P}; before = len(P); log = []; removed = set()
for f in sorted(S.glob("patch_*.json")):
    for q in json.load(open(f)):
        i = q["id"]
        if q.get("remove"): removed.add(i); log.append(dict(id=i, action="removed", reason=q["reason"])); continue
        for k, v in q.get("set", {}).items():
            assert k in by[i] and k not in ("id", "dependencies", "conflicting_principles"), (i, k); assert type(v) is type(by[i][k]) or by[i][k] is None, (i, k, type(v))
            if k == "source": v = {**by[i][k], **v}
            by[i][k] = v
        A[i].update(q.get("set_ext") or {}); log.append(dict(id=i, action="patched", fields=sorted([*q.get("set", {}), *(q.get("set_ext") or {})]), reason=q["reason"]))
sev = {}
for f in sorted([*S.glob("audit[01]_result.json"), *S.glob("audit_full*.json")]):
    for r in json.load(open(f)): sev[r["id"]] = r["severity"]
P = [p for p in P if p["id"] not in removed]; ids = {p["id"] for p in P}
for p in P:
    p["dependencies"] = [d for d in p["dependencies"] if d in ids]; p["conflicting_principles"] = [d for d in p["conflicting_principles"] if d in ids]
    a = A[p["id"]]; a["audit_severity_before_patch"] = sev.get(p["id"], "not audited")
    px = p["mathematical_expression"].startswith("PROPOSED PROXY"); assert px == (a["formula_origin"] == "proposed_proxy") or print("origin/prefix mismatch", p["id"], a["formula_origin"], p["mathematical_expression"][:60]) is None
for i in removed: A.pop(i)
C = [c for c in json.load(open(D/"conflicts.json")) if c["a"] in ids and c["b"] in ids]
for n, o in (("principles", P), ("annotations", A), ("conflicts", C), ("audit_log", dict(severity_counts=dict(collections.Counter(sev.values())), audited=len(sev), records_before=before, records_after=len(P), changes=log))): json.dump(o, open(D/f"{n}.json", "w"), indent=1, ensure_ascii=False)
st = json.load(open(D/"stats.json")); st["final"] = len(P); cnt = lambda g: dict(collections.Counter(g))
st.update(principle_type=cnt(p["principle_type"] for p in P), constraint_type=cnt(p["constraint_type"] for p in P), category=cnt(p["category"] for p in P), formula_origin=cnt(A[i]["formula_origin"] for i in ids), cost_tier=cnt(A[i]["cost_tier"] for i in ids), rl_role_primary=cnt(A[i]["rl_role"][0] for i in ids), representation_primary=cnt(A[i]["representation"][0] for i in ids), source=cnt(p["source"]["title"] for p in P), differentiable=cnt(str(p["differentiable"]) for p in P), incremental=cnt(str(p["incrementally_evaluable"]) for p in P), evidence_quality=cnt(p["evidence_quality"] for p in P)); json.dump(st, open(D/"stats.json", "w"), indent=1)
print(json.dumps(dict(severity=cnt(sev.values()), audited=len(sev), final=len(P), removed=sorted(removed), origin=st["formula_origin"], type=st["principle_type"], tier=st["cost_tier"], role=st["rl_role_primary"], category=st["category"]), indent=1))
