"""Generate the human-readable catalogues and the dependency graph from dataset/*.json."""
import json, collections, pathlib
R = pathlib.Path(__file__).parents[1]; D = R/"dataset"; O = R/"docs"; O.mkdir(exist_ok=True)
P = json.load(open(D/"principles.json")); A = json.load(open(D/"annotations.json")); C = json.load(open(D/"conflicts.json"))
esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
order = ["component_placement","trace_routing","transmission_lines","impedance_control","signal_integrity","crosstalk","grounding_return_paths","differential_pairs","timing","via_geometry","layer_stackup","power_integrity","decoupling","parasitics","emc","thermal","manufacturing_assembly","mechanical","reliability","cost"]
by = collections.defaultdict(list); [by[p["category"]].append(p) for p in P]
FO = dict(source_equation="equation in source", source_rule_formalized="rule in source, inequality ours", proposed_proxy="PROPOSED proxy")
with open(O/"formula_catalogue.md", "w") as f:
    f.write("# Mathematical formulation catalogue\n\nGenerated from `dataset/principles.json`. Assumptions, exceptions, units and limitations for each entry are in the JSON record.\n\n**Origin** says who wrote the maths: *equation in source*; *rule in source, inequality ours*; or *PROPOSED proxy*, a measurable stand-in for qualitative advice that has not been validated.\n")
    for c in order:
        if not by[c]: continue
        f.write(f"\n## {c.replace('_',' ').capitalize()} ({len(by[c])})\n\n| ID | Principle | Expression | Origin | Diff. | Incr. | Source |\n|---|---|---|---|---|---|---|\n")
        for p in by[c]:
            a = A[p["id"]]; s = p["source"]
            f.write(f"| {p['id']} | {esc(p['name'])} | `{esc(p['mathematical_expression'])}` | {FO[a['formula_origin']]} | {'yes' if p['differentiable'] else 'no'} | {'yes' if p['incrementally_evaluable'] else 'no'} | [{esc(s['title'])}]({s['url']}), {esc(s['page'])} |\n")
T = dict(T0="constant-time closed form per object", T1="local geometric query", T2="global graph or geometry pass", T3="2D field or sparse linear solve", T4="3D full-wave, CFD or transient")
with open(O/"cost_and_rl_roles.md", "w") as f:
    f.write("# Principles by evaluation cost, RL role and representation\n\nCost tiers are assigned from the form of the expression, not benchmarked.\n")
    for t in T:
        ids = [p for p in P if A[p["id"]]["cost_tier"] == t]
        f.write(f"\n## {t}: {T[t]} ({len(ids)})\n\n| ID | Principle | RL role (primary, secondary) | Representation | Type |\n|---|---|---|---|---|\n")
        for p in ids:
            a = A[p["id"]]; f.write(f"| {p['id']} | {esc(p['name'])} | {', '.join(a['rl_role'])} | {', '.join(a['representation'])} | {p['principle_type']} |\n")
N = {p["id"]: p["name"] for p in P}
with open(O/"conflicts.md", "w") as f:
    f.write(f"# Reviewed conflicts between principles ({len(C)})\n\nPairs were chosen by reading the records, not mined automatically. Notes are analyst judgement.\n\n| A | B | Variable in tension | Why |\n|---|---|---|---|\n")
    for c in C: f.write(f"| {c['a']} {esc(N[c['a']])} | {c['b']} {esc(N[c['b']])} | {c['variable']} | {esc(c['note'])} |\n")
nodes, edges = {}, []
for p in P:
    a = A[p["id"]]; nodes[p["id"]] = dict(kind="principle", label=p["name"], category=p["category"])
    for e in a["effects"]: nodes[e["variable"]] = dict(kind="design_variable", label=e["variable"]); edges.append(dict(source=e["variable"], target=p["id"], relation="constrained_by", direction=e["direction"]))
    for q in a["consequences"]: nodes[q] = dict(kind="physical_consequence", label=q); edges.append(dict(source=p["id"], target=q, relation="affects"))
    for d in p["dependencies"]: edges.append(dict(source=d, target=p["id"], relation="provides_input_to"))
for c in C: edges.append(dict(source=c["a"], target=c["b"], relation="conflicts_with", variable=c["variable"]))
json.dump(dict(nodes=[dict(id=k, **v) for k, v in nodes.items()], edges=edges), open(D/"dependency_graph.json", "w"), indent=1)
agg = collections.Counter(); up = collections.defaultdict(collections.Counter)
for a in A.values():
    for e in a["effects"]:
        up[e["variable"]][e["direction"]] += 1
        for q in a["consequences"]: agg[(e["variable"], q)] += 1
json.dump({v: dict(c) for v, c in up.items()}, open(D/"variable_pressure.json", "w"), indent=1)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
vs = [v for v, _ in collections.Counter({v: sum(x for (a, _), x in agg.items() if a == v) for v in up}).most_common(18)]
qs = [q for q, _ in collections.Counter({q: sum(x for (_, b), x in agg.items() if b == q) for q in {b for _, b in agg}}).most_common(18)]
M = np.array([[agg[(v, q)] for q in qs] for v in vs])
fig, ax = plt.subplots(figsize=(11, 8)); im = ax.imshow(M, cmap="Blues"); ax.set_xticks(range(len(qs)), [q.replace("_", " ") for q in qs], rotation=50, ha="right"); ax.set_yticks(range(len(vs)), [v.replace("_", " ") for v in vs])
for i in range(len(vs)):
    for j in range(len(qs)):
        if M[i, j]: ax.text(j, i, M[i, j], ha="center", va="center", fontsize=8, color="white" if M[i, j] > M.max()*.55 else "#222")
ax.set_title("Number of principles linking each design variable to each physical consequence"); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(length=0); fig.tight_layout(); fig.savefig(O/"dependency_matrix.png", dpi=150)
print(len(nodes), len(edges)); print({v: dict(c) for v, c in up.items()}); print(collections.Counter(e["relation"] for e in edges))
