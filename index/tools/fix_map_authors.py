"""One-off, 27 Nov 2026 (main 329fb1e6, Claude Opus 5.5 at effort max): the connection maps of 24-25 Nov name their
author in the provenance (the README requires the model with its effort). The agents, from the registry
(field_experts/REGISTRY.md, model and effort from their own records): complexity a07441bc, Galois and anabelian adadbae6,
geometry a5d5ce46, homotopy and categories a7afd5d6, each Claude Opus 5.5 at effort max. The four slices' templates are
patched, and the cells are rewritten in place in the master and in every reading slice that carries them (the merge keeps
a scalar cell as the master has it). The master is backed up first. usage: python -I -B fix_map_authors.py"""
import datetime
import glob
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAB, NL = "\t", "\n"
AUTH = {"MAP_COMPLEXITY": "a07441bc", "MAP_GEOMETRY": "a5d5ce46", "MAP_GALOIS_ANABELIAN": "adadbae6"}
WHO = "by Claude Opus 5.5 at effort max, agent %s"
CELL = [(re.compile(r"connection map \((MAP_COMPLEXITY|MAP_GEOMETRY|MAP_GALOIS_ANABELIAN), ([^;()]+); "),
         lambda m: "connection map (%s, %s, %s; " % (m.group(1), m.group(2), WHO % AUTH[m.group(1)])),
        (re.compile(r"homotopy-and-categories connection map \((\d[^;()]*); "),
         lambda m: "homotopy-and-categories connection map (%s, %s; " % (m.group(1), WHO % "a7afd5d6"))]
TEMPL = {"staging/main_map_complexity/make_slice.py": ('"(MAP_COMPLEXITY, 24 Nov 2026; %s)', '"(MAP_COMPLEXITY, 24 Nov 2026, '
                                                       + WHO % "a07441bc" + '; %s)'),
         "staging/main_map_geometry/make_slice.py": ('"Nov 2026; %s)" % what', '"Nov 2026, ' + WHO % "a5d5ce46" +
                                                     '; %s)" % what'),
         "staging/main_s14b/make_slice.py": ('"2026; %s); no second reader" % what', '"2026, ' + WHO % "adadbae6" +
                                             '; %s); no second reader" % what'),
         "staging/main_map_homotopy/make_slice.py": ('"connection map (24 Nov 2026; %s)', '"connection map (24 Nov 2026, ' +
                                                     WHO % "a7afd5d6" + '; %s)')}


def fix(v):
    if not v.startswith("ours: proved in the") or "at effort" in v:
        return v
    for rx, f in CELL:
        v = rx.sub(f, v, count=1)
    return v


for p, (a, b) in TEMPL.items():
    s = open(os.path.join(HERE, p), encoding="utf-8").read()
    assert s.count(a) == 1, (p, s.count(a))
    open(os.path.join(HERE, p), "w", encoding="utf-8", newline="").write(s.replace(a, b))
bk = os.path.join(HERE, "master_backups", "before_map_authors_" +
                  datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
os.makedirs(bk, exist_ok=True)
shutil.copy2(os.path.join(HERE, "ENTRIES.tsv"), os.path.join(bk, "ENTRIES.tsv"))
for p in [os.path.join(HERE, "ENTRIES.tsv")] + sorted(glob.glob(os.path.join(HERE, "staging", "main*", "ENTRIES.tsv"))):
    lines = open(p, encoding="utf-8", newline="").read().split(NL)
    h = lines[0].split(TAB)
    if "provenance" not in h:
        continue
    i = h.index("provenance")
    n = 0
    for k in range(1, len(lines)):
        c = lines[k].split(TAB)
        if len(c) > i and c[0].startswith("E:map-"):
            nv = fix(c[i])
            if nv != c[i]:
                c[i] = nv
                lines[k] = TAB.join(c)
                n += 1
    if n:
        open(p + ".tmp", "w", encoding="utf-8", newline="").write(NL.join(lines))
        os.replace(p + ".tmp", p)
        print(os.path.relpath(p, HERE), n)
r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), ".", "--quiet"], cwd=HERE,
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print("check_index:", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1])
