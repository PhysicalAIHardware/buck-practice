"""Compile dataset principles into KiCad custom rules. Only thresholds stated in the cited source are used, for the stated interface.
Usage: python tools/to_kicad_dru.py > docs/usb3_example.kicad_dru      (scope: nets in class HS_USB3, 6 mil traces)"""
import json, pathlib
P = {p["id"]: p for p in json.load(open(pathlib.Path(__file__).parents[1]/"dataset"/"principles.json"))}
MIL = 0.0254; HS = "A.hasNetclass('HS_USB3')"; w = 6*MIL
RULES = [
 ("TL-024", "clearance", f"(min {5*w:.3f}mm)", f"{HS} && B.hasNetclass('HS_USB3') && !AB.isCoupledDiffPair() && A.Type == 'Track' && B.Type == 'Track'"),
 ("TL-025", "clearance", f"(min {30*MIL:.3f}mm)", f"{HS} && !B.hasNetclass('HS_USB3') && A.Type == 'Track' && B.Type == 'Track'"),
 ("TL-027", "skew", f"(max {5*MIL:.3f}mm) (within_diff_pairs)", HS),
 ("TL-031", "length", f"(max {3500*MIL:.2f}mm)", HS),
 ("TL-045", "via_count", "(max 2)", HS),
 ("TL-049", "track_angle", "(min 135)", HS),
 ("ECSS-044", "edge_clearance", "(min 0.7mm)", "A.Type == 'Track'")]
def render(canary=False):
    # kicad-cli 10.0.8 silently ignores the WHOLE file if one constraint fails to parse (seen with "135deg"),
    # so tests append a canary rule that must fire.
    o = ["(version 1)", "# Generated from dataset/principles.json. Interface-scoped vendor limits, not universal rules."]
    for i, c, a, cond in RULES:
        p = P[i]; o += [f"# {i}: {p['mathematical_expression'][:150]}", f"# {p['source']['title']}, {p['source']['page']}", f"(rule \"{i} {p['name']}\"", f"  (condition \"{cond}\")", f"  (constraint {c} {a}))"]
    if canary: o += ['(rule "CANARY" (constraint track_segment_length (max 0.01mm)))']
    return "\n".join(o)+"\n"
if __name__ == "__main__": print(render(), end="")
