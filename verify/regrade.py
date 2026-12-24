#!/usr/bin/env python3
"""Grades an earlier exam's boards again with today's stricter rules. usage: regrade.py EXAM_DIR method method ..."""
import sys, json, pathlib, collections
from concurrent.futures import ProcessPoolExecutor
from final_exam import grade
if __name__ == "__main__":
    D = pathlib.Path(sys.argv[1]); L = [l for l in json.loads((D/"layouts.json").read_text()) if l["name"].split("_")[0] in sys.argv[2:]]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(grade, [(str(D/"boards"/(l["name"]+".kicad_pcb")), l["load_A"], 12., 3.3) for l in L]))
    T = collections.defaultdict(list)
    for r in R: r.pop("wave", None); T[r["board"].split("_")[0]].append(r["works"])
    (D/"regrade_three_meshes.json").write_text(json.dumps(R, indent=1)); [print(k, f"{sum(w is True for w in v)}/{len(v)} works, {sum(w is None for w in v)} without a verdict") for k, v in T.items()]
