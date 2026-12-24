"""Schema, vocabulary, provenance and duplicate checks on the final dataset."""
import json, pathlib, itertools, re, difflib, jsonschema
D = pathlib.Path(__file__).parents[1]/"dataset"; P = json.load(open(D/"principles.json")); A = json.load(open(D/"annotations.json"))
S = {"type": "string", "minLength": 1}; L = {"type": "array", "items": {"type": "string"}}; B = {"type": "boolean"}
V = lambda s: {"enum": s.split()}
props = dict(id=S, name=S, category=V("component_placement trace_routing signal_integrity power_integrity emc transmission_lines impedance_control crosstalk grounding_return_paths decoupling layer_stackup via_geometry differential_pairs timing thermal parasitics manufacturing_assembly mechanical reliability cost"), description=S,
 principle_type=V("fundamental_physical engineering_approximation empirical_heuristic manufacturing_requirement device_specific"), physical_basis=S, mathematical_expression=S, variables=L, units={"type": "object"}, assumptions=L, applicability_conditions=L, exceptions=L, required_inputs=L, design_variables=L,
 constraint_type=V("equality_constraint inequality_constraint optimization_objective geometric_relationship graph_constraint differential_equation analytical_approximation empirical_model probabilistic_constraint simulation_based"), evaluation_method=S, proxy_metrics=L, computational_cost=S, differentiable=B, incrementally_evaluable=B, dependencies=L, conflicting_principles=L,
 source=dict(type="object", required="title authors edition chapter page section url".split(), additionalProperties=False, properties={k: S for k in "title authors edition chapter page section url".split()}), evidence_quality=S, validation_method=S, limitations=L)
schema = dict(type="object", required=list(props), additionalProperties=False, properties=props); json.dump(schema, open(D/"principle.schema.json", "w"), indent=1)
err = [(p["id"], e.message[:120], list(e.path)) for p in P for e in jsonschema.Draft202012Validator(schema).iter_errors(p)]
ids = [p["id"] for p in P]; assert len(ids) == len(set(ids)) and set(ids) == set(A)
sym = [(p["id"], c) for p in P for c in p["conflicting_principles"] if p["id"] not in next(q for q in P if q["id"] == c)["conflicting_principles"]]
n = lambda s: " ".join(sorted(re.findall(r"[a-z]{4,}", s.lower())))
dup = [(a["id"], b["id"], a["name"], b["name"]) for a, b in itertools.combinations(P, 2) if difflib.SequenceMatcher(None, n(a["name"]), n(b["name"])).ratio() > .8]
print("records", len(P), "| schema errors", err[:10], len(err), "| asymmetric conflicts", len(sym), "| not anchor-verified", sum(not a["anchor_verified_on_cited_page"] for a in A.values()), "| similar names", dup)
