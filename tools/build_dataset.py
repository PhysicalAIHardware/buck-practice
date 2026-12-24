"""Merge raw extraction files into the final dataset. Usage: build_dataset.py RAW_DIR PAGES_DIR
Raw files hold short verification anchors from copyrighted text; anchors are checked here and never written out."""
import json, re, sys, glob, pathlib, collections, hashlib
RAW, PAGES = map(pathlib.Path, sys.argv[1:3]); OUT = pathlib.Path(__file__).parents[1]/"dataset"
# kept id -> duplicates of the same mechanism (decided by reading all records)
MERGE = {
 "TL-004": ["EMC-054"], "TL-005": ["EMC-055"], "TL-015": ["AMD-033"], "TL-017": ["AMD-034"], "TL-023": ["AMD-030"],
 "TL-024": ["MIX-037"], "TL-027": ["EMC-053", "MIX-041"], "TL-030": ["MIX-034"], "TL-033": ["MIX-046"], "TL-035": ["AMD-027", "ECSS-039"],
 "TL-036": ["MIX-043"], "TL-038": ["MIX-035"], "TL-039": ["EMC-057", "AMD-028", "MIX-036"], "TL-041": ["AMD-049", "MIX-039"],
 "TL-043": ["AMD-048", "MIX-040"], "TL-044": ["TH-039", "EMC-006"], "TL-047": ["MIX-044"], "TL-049": ["AMD-043"], "TL-050": ["MIX-042"],
 "TL-057": ["MIX-025"], "TL-060": ["EMC-004", "ECSS-040"], "TL-061": ["AMD-022"], "TL-063": ["MIX-038"],
 "EMC-003": ["TH-049"], "EMC-005": ["TH-038"], "EMC-007": ["ECSS-043"], "EMC-008": ["MIX-032"], "EMC-012": ["ECSS-038", "TH-041", "MIX-033"],
 "EMC-016": ["TH-042"], "EMC-022": ["AMD-035"], "EMC-034": ["TH-050"], "EMC-035": ["TH-040"], "EMC-059": ["TH-048", "MIX-029", "MIX-047"],
 "EMC-062": ["MIX-030"], "AMD-009": ["EMC-058"], "AMD-031": ["ECSS-035"], "TH-001": ["EMC-064"], "TH-005": ["EMC-036"],
 "TH-044": ["EMC-039"], "TH-055": ["MIX-045"], "ECSS-011": ["AMD-026"]}
# reviewed tensions: (a, b, variable in tension, note)
CONFLICTS = [
 ("TL-018","TL-021","trace_spacing","Wider spacing costs routing area and can force detours that lengthen parallel runs"),
 ("TL-018","ECSS-041","trace_length","Spacing for crosstalk versus shortest path"), ("TL-024","MIX-002","trace_spacing","Pair spacing versus wirelength and density"),
 ("TL-019","MIX-005","trace_spacing","Spacing demand versus density equalisation"), ("TL-018","TL-019","trace_spacing","Width-based and height-based spacing rules disagree unless w is about 1 to 1.5 h"),
 ("TL-062","AMD-042","layer_choice","Outer-layer routing (no vias, no stub) versus outermost stripline (shielded, longer via)"),
 ("TL-039","TL-045","via_count","Stitching vias shorten return paths; via budgets and routability push the other way"),
 ("TL-039","TL-044","via_count","More return vias versus antipad slots in the plane"), ("AMD-017","TL-044","via_count","More capacitor vias versus plane perforation"),
 ("TL-043","TL-044","antipad_size","Large antipads cut via capacitance but merge into plane slots"), ("TL-043","TH-061","antipad_size","Large antipad for signal vias versus tight clearance for ESD ground vias (different nets)"),
 ("TH-023","TH-004","via_diameter","Small drill limits solder wicking; large barrel lowers thermal resistance"), ("TH-023","TH-061","via_diameter","Small thermal drill versus large ESD ground drill"),
 ("TH-023","ECSS-009","via_diameter","Small drill raises aspect ratio"), ("AMD-024","ECSS-009","via_length","Via length and drill limits interact"),
 ("EMC-029","TH-007","copper_area","Small switch node for EMI versus copper for heat"), ("EMC-029","TH-051","copper_area","Minimum switch-node area versus wide switch-node copper"),
 ("TH-003","TL-060","board_area","Copper area for cooling versus compact loops"), ("TH-012","EMC-011","component_distance","Spreading heat sources versus clustering power parts"),
 ("TH-012","MIX-002","component_distance","Spreading heat sources versus short wirelength"), ("EMC-041","EMC-028","component_distance","Keep inductors away from sensitive parts versus tight converter loops"),
 ("EMC-035","EMC-005","plane_continuity","Single-point join of split grounds versus continuous or gridded ground"), ("EMC-007","TL-035","plane_continuity","Region partitioning creates boundaries that routes must not cross"),
 ("ECSS-016","TL-035","plane_continuity","Gridded planes for bonding versus solid reference planes"), ("ECSS-050","TH-025","plane_continuity","Thermal relief for solderability versus solid heat path"),
 ("MIX-054","TH-025","plane_continuity","Relief spokes versus solid thermal connection"), ("TH-026","TH-035","solder_volume","1:1 center-pad aperture versus 50 to 70% coverage"),
 ("ECSS-008","TL-043","pad_size","Keep non-functional pads for reliability versus remove them for impedance"), ("ECSS-005","TL-028","pad_size","Large pads for drill yield versus routing room"),
 ("ECSS-005","MIX-028","pad_size","Annular ring versus tracks between BGA pads"), ("AMD-037","MIX-028","trace_width","Wide traces for loss versus escape density"),
 ("EMC-038","MIX-005","trace_width","Ampacity width versus density"), ("TL-020","AMD-037","dielectric_height","Thin dielectric cuts crosstalk but forces narrow, lossier 50 ohm traces"),
 ("TL-061","ECSS-020","dielectric_height","Thin plane spacing versus insulation thickness"), ("AMD-020","ECSS-013","dielectric_height","50 to 75 um plane pairs versus two-ply minimum dielectric"),
 ("AMD-008","MIX-012","decap_count","Parallel capacitors cut inductance; each adds cost and area"), ("AMD-010","AMD-009","decap_values","Mixed values widen coverage but create anti-resonance"),
 ("AMD-014","AMD-019","component_distance","Rework keep-out versus minimum decoupling loop"), ("EMC-059","MIX-055","component_distance","Capacitor proximity versus courtyard clearance"),
 ("TL-050","TL-018","trace_length","Serpentine tuning adds length and self-coupling"), ("TL-027","TL-033","trace_length","Length matching adds uncoupled sections"),
 ("EMC-022","TL-056","rise_time","Slower edges cut emission but consume timing margin"), ("EMC-027","TL-049","bend_angle","Source measurements give rounded corners low EMI priority; other notes require obtuse bends"),
 ("MIX-012","AMD-018","decap_count","Fewer capacitors versus unshared vias per capacitor")]
PROVIDES = {  # quantity -> (regex over expression and variables, provider ids)
 "Z0": (r"\bZ0\b", ["TL-001","TL-002"]), "Zdiff": (r"Z_?diff", ["TL-004","TL-005"]), "Td": (r"\bTd\b|\bdelta'", ["TL-006","TL-007"]),
 "lambda": (r"\blambda(_g)?\b(?!_)", ["TL-008"]), "theta_via": (r"theta_vias?\b", ["TH-004"]), "theta_Cu": (r"theta_Cu", ["TH-006"]),
 "theta_FR4": (r"theta_FR4", ["TH-009"]), "theta_SA": (r"theta_SA\b", ["TH-010"]), "F_ris": (r"F_ris|f_res", ["AMD-009"]), "Z_target": (r"Z_target", ["AMD-001"]),
 "ampacity": (r"I_model", ["ECSS-027"]), "L_mount": (r"L_mount", ["EMC-048"])}
SCHEMA = ["id","name","category","description","principle_type","physical_basis","mathematical_expression","variables","units","assumptions","applicability_conditions","exceptions","required_inputs","design_variables","constraint_type","evaluation_method","proxy_metrics","computational_cost","differentiable","incrementally_evaluable","dependencies","conflicting_principles","source","evidence_quality","validation_method","limitations"]
norm = lambda s: re.sub(r"\s+", " ", s).strip()
recs = {}
for f in ("tl","emc","amd","th","ecss","mix"):
    for r in json.load(open(RAW/f"{f}.json")): assert r["id"] not in recs; recs[r["id"]] = r
bad = [i for i, r in recs.items() if norm(r["_ext"]["anchor"]) not in norm((PAGES/r["_ext"]["source_key"]/f"p{int(r['_ext']['pdf_page']):03d}.txt").read_text())]
assert not bad, bad
drop = {d: k for k, ds in MERGE.items() for d in ds}; assert len(drop) == sum(map(len, MERGE.values())) and not set(drop) & set(MERGE)
remap = lambda i: drop.get(i, i)
keep = {i: r for i, r in recs.items() if i not in drop}; ann = {}
conf = collections.defaultdict(set); clist = []
for a, b, v, n in CONFLICTS:
    a, b = remap(a), remap(b); assert a in keep and b in keep and a != b, (a, b); conf[a].add(b); conf[b].add(a); clist.append(dict(a=a, b=b, variable=v, note=n))
final = []
for r in keep.values():
    if "arxiv.org/pdf/2602.23540" in r["source"]["url"]: r["evidence_quality"] = r["evidence_quality"].replace("peer_reviewed", "preprint")
for i, r in keep.items():
    x = r.pop("_ext"); text = r["mathematical_expression"]+" "+" ".join(v.split(":")[0] for v in r["variables"])
    dep = sorted({p for rx, ps in PROVIDES.values() if re.search(rx, text) for p in ps if p != i and i not in ps})
    r["dependencies"], r["conflicting_principles"] = dep, sorted(conf[i])
    final.append({k: r[k] for k in SCHEMA}); assert set(r) == set(SCHEMA), set(r) ^ set(SCHEMA)
    x["anchor_sha256"] = hashlib.sha256(norm(x.pop("anchor")).encode()).hexdigest()[:16]; x["anchor_verified_on_cited_page"] = True
    x["corroborating_or_variant_sources"] = [dict(id=d, expression=recs[d]["mathematical_expression"], source=recs[d]["source"], limitations=recs[d]["limitations"]) for d in MERGE.get(i, [])]
    ann[i] = x
json.dump(final, open(OUT/"principles.json","w"), indent=1, ensure_ascii=False)
json.dump(ann, open(OUT/"annotations.json","w"), indent=1, ensure_ascii=False)
json.dump(clist, open(OUT/"conflicts.json","w"), indent=1)
json.dump(dict(raw=len(recs), merged_away=len(drop), final=len(final), **{k: dict(collections.Counter(g)) for k, g in {
  "category": [r["category"] for r in final], "principle_type": [r["principle_type"] for r in final], "constraint_type": [r["constraint_type"] for r in final],
  "formula_origin": [a["formula_origin"] for a in ann.values()], "cost_tier": [a["cost_tier"] for a in ann.values()], "rl_role_primary": [a["rl_role"][0] for a in ann.values()],
  "representation_primary": [a["representation"][0] for a in ann.values()], "evidence_quality": [r["evidence_quality"] for r in final],
  "differentiable": [str(r["differentiable"]) for r in final], "incremental": [str(r["incrementally_evaluable"]) for r in final], "source": [r["source"]["title"] for r in final]}.items()}), open(OUT/"stats.json","w"), indent=1)
print(json.dumps(json.load(open(OUT/"stats.json")), indent=1))
