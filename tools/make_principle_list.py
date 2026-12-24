"""Write docs/design_principles.md: every principle, one row each, with how a place-and-route reward would use it.
The 'use' column is derived from the assigned RL role and the design variables each principle affects."""
import json, collections
P = json.load(open("dataset/principles.json")); A = json.load(open("dataset/annotations.json"))
SETUP = {"dielectric_height", "trace_thickness", "dielectric_constant", "layer_count", "board_thickness", "solder_mask_opening",
         "rise_time", "pad_size", "decap_count", "via_diameter", "via_length", "antipad_size"}     # fixed by stackup, parts or fab choice
def use(p):
    a = A[p["id"]]; v = {e["variable"] for e in a["effects"]}; r = a["rl_role"][0]
    if not v - SETUP: return "Setup"
    if r in ("feasibility_constraint", "action_mask") and a["formula_origin"] != "proposed_proxy": return "Hard rule"
    if r not in ("verification_criterion", "terminal_reward"): return "Guidance"      # an unvalidated proxy never becomes a hard rule
    return "Final check"
T = {"fundamental_physical": "physics", "engineering_approximation": "approximation", "empirical_heuristic": "rule of thumb",
     "manufacturing_requirement": "manufacturing", "device_specific": "device-specific"}
O = {"source_equation": "source equation", "source_rule_formalized": "source rule, our formula", "proposed_proxy": "unvalidated proxy"}
N = {"emc": "Electromagnetic compatibility", "grounding_return_paths": "Grounding and return paths", "manufacturing_assembly": "Manufacturing and assembly", "layer_stackup": "Layer stackup",
     "trace_routing": "Trace routing", "via_geometry": "Via placement and geometry", "timing": "Timing and propagation delay"}
import re
short = lambda t: (re.findall(r'\(([^()]+)\)$', t) or [t.split(':')[0]])[0].split(', ')[-1]
e = lambda s: s.replace("|", "\\|").replace("\n", " "); G = collections.defaultdict(list)
for p in P: G[p["category"]].append(p)
c = collections.Counter(map(use, P))
o = [f"# All {len(P)} PCB design principles\n", "Each row is one principle. Full records, including limits, exceptions and page citations, are in [principles.json](../dataset/principles.json).\n",
     "| Use in training | Meaning | Count |\n|---|---|---|",
     f"| Hard rule | Blocks an action or fails the board | {c['Hard rule']} |", f"| Guidance | Shapes the reward, ordering or input features | {c['Guidance']} |",
     f"| Final check | Judged on the finished board | {c['Final check']} |", f"| Setup | Fixed by stackup, part choice or fabrication before the policy starts | {c['Setup']} |\n",
     "These groups were assigned by a script from the earlier role labels; they are a starting point, not a reviewed decision. Many hard rules apply only to certain parts or interfaces.\n"]
for k in sorted(G, key=lambda k: -len(G[k])):
    o += [f"\n## {N.get(k, k.replace('_', ' ').capitalize())} ({len(G[k])})\n", "| ID | Principle | What it says | Formula | Kind | Use | Source page |\n|---|---|---|---|---|---|---|"]
    for p in G[k]:
        s = p["source"]; f = e(p["mathematical_expression"].replace("PROPOSED PROXY: ", "")).replace("`", "'")
        o.append(f"| {p['id']} | **{e(p['name'])}** | {e(p['description'])} | `{f}` ({O[A[p['id']]['formula_origin']]}) | {T[p['principle_type']]} | {use(p)} | [{e(short(s['title']))}]({s['url']}), {e(s['page'] or 'section ' + s['section'])} |")
open("docs/design_principles.md", "w").write("\n".join(o) + "\n"); print(c, len(P))
