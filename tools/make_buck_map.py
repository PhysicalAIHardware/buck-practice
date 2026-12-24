"""Write docs/buck_principles.md: where each of the 304 principles is used in the buck converter score. Assigned by hand per principle; not reviewed by an engineer."""
import json, collections
P = json.load(open("dataset/principles.json")); ID = {p["id"]: p for p in P}
G = {  # how it is used -> {ids: what does the work}
 "Always enforced": {
  "ECSS-045 ECSS-046 MIX-008 MIX-055": "illegal positions are blocked before the policy chooses", "ECSS-044 MIX-051 ECSS-021": "copper keeps 0.5 mm from the board edge", "ECSS-047 ECSS-001": "router keeps 0.2 mm clearance and 0.3 mm minimum width; KiCad rechecks",
  "TH-021 TH-005 TH-022 TH-025": "six vias under the chip into a solid ground layer", "EMC-023 EMC-042 TL-020": "bottom layer is ground copper beneath the parts", "TL-049": "router bends at 45 degrees", "TH-047 EMC-052": "input capacitors are part of the circuit; bulk capacitor gets two ground vias"},
 "Pass/fail check": {
  "TH-044 ECSS-030": "current in every via, from the simulation", "ECSS-026 ECSS-027 ECSS-028 ECSS-031 EMC-038 ECSS-032": "current in every power track, from the simulation", "TH-001 TH-006 TH-008 TH-009 TH-010 TH-012 TH-013 TH-015": "heat model, hottest part at most 125 C",
  "EMC-044 EMC-025 TH-043 EMC-048 EMC-045 AMD-019": "loop inductance from the copper drives the voltage-spike check", "TL-059 EMC-050 EMC-024 TL-035 TL-036 TL-037 TL-060": "ground layer with its cuts is modelled; bad return paths raise wobble", "EMC-031 AMD-008": "output capacitor connections drive the wobble check",
  "MIX-004": "every connection must be made", "EMC-033 EMC-016 TL-018 TL-019 TL-021 TL-022 ECSS-042": "estimated noise on the voltage-sensing line"},
 "Efficiency score": {
  "AMD-037 EMC-003": "copper loss", "MIX-009 MIX-011": "total track length", "EMC-032 ECSS-033": "number of vias (conflicts with current capacity, which wins)", "TH-002 TH-003": "temperature margin against area used"},
 "Starting hint": {
  "EMC-037 MIX-007": "order in which parts are placed", "EMC-028 EMC-059 MIX-010 EMC-034 EMC-011 EMC-012 EMC-029 TH-051 AMD-013": "pull weights of the rule-based designer the policy first copies", "MIX-002": "pull distance used by that designer"},
 "Applies, NOT covered": {
  "EMC-040": "loop direction is not scored", "EMC-035": "single quiet/power ground joining point is not modelled", "TH-052": "sensing line is not forced to start at the output capacitor", "EMC-041 EMC-014": "magnetic field of the coil on the sensing line is not modelled", "EMC-021 EMC-001 EMC-002 EMC-022": "radio interference is not simulated",
  "EMC-030": "no snubber in this circuit", "EMC-026 EMC-009": "no input filter in this circuit", "TH-004 TH-023 TH-024 TH-026 TH-027 TH-032 TH-033 TH-034 TH-035 ECSS-002 ECSS-012 ECSS-017 ECSS-048 ECSS-050 ECSS-051 MIX-050 MIX-054": "soldering and factory detail; a manufacturer should review it",
  "ECSS-015 TH-007 ECSS-020 ECSS-014 ECSS-011 MIX-049 MIX-052 ECSS-009": "fixed by the board recipe, assumed typical"}}
WHY = {"timing": "no high-speed data lines", "differential_pairs": "no paired signals", "impedance_control": "no impedance-controlled lines", "transmission_lines": "tracks are short for these signals", "signal_integrity": "no high-speed data lines", "layer_stackup": "needs more layers or parts this board lacks",
 "decoupling": "written for large digital chips", "crosstalk": "no digital buses", "mechanical": "no flexible board or enclosure", "reliability": "low voltage, not space hardware", "manufacturing_assembly": "package or process not on this board"}
u = {}
for g, d in G.items():
    for ids, why in d.items():
        for i in ids.split(): assert i in ID and i not in u, i; u[i] = (g, why)
for p in P: u.setdefault(p["id"], ("Does not apply", WHY.get(p["category"], "concerns a part or situation this board does not have")))
c = collections.Counter(g for g, _ in u.values()); o = ["# Where each design principle is used in the buck converter score\n", "All 304 principles, sorted by use. I assigned these by hand from each principle's text; no engineer has reviewed them. One check often covers many principles, because simulating the board captures their effect directly.\n", "| Use | Count |\n|---|---|"]
K = list(G)+["Does not apply"]; o += [f"| {k} | {c[k]} |" for k in K]
for k in K:
    o += [f"\n## {k} ({c[k]})\n", "| ID | Principle | How or why |\n|---|---|---|"]+[f"| {p['id']} | {p['name'].replace('|', '/')} | {u[p['id']][1]} |" for p in P if u[p["id"]][0] == k]
open("docs/buck_principles.md", "w").write("\n".join(o)+"\n"); print(dict(c), sum(c.values()))
