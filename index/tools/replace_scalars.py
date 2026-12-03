"""Carry a regenerated slice's changed scalar cells into the master, in place (27 Nov 2026, main 329fb1e6, Claude Opus 5.5
at effort max). The merge keeps a scalar cell as the master has it, so a slice regenerated with a corrected provenance (an
entry) or who (a check row) changes nothing on its own. Given a copy of the slice from before and the slice now:
- ENTRIES.tsv: for every eid whose provenance changed, the master's and every reading slice's row of that eid that still
  has the old provenance gets the new one;
- CHECKS.tsv: for every (eid, record_at) whose who changed, the rows with that eid, record_at and old who get the new who.
Rows that differ in any other cell are listed, not touched (use unmerge_rows.py for those). The master tables are backed up
first; check_index.py runs after.
usage: python -I -B replace_scalars.py <old slice copy> <slice folder> [--dry-run]"""
import datetime
import glob
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAB, NL = "\t", "\n"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY = "--dry-run" in sys.argv
if len(args) != 2:
    sys.exit(__doc__)
OLD, NEW = args


def load(p, key):
    if not os.path.exists(p):
        return {}, []
    L = open(p, encoding="utf-8", newline="").read().split(NL)
    h = L[0].split(TAB)
    return {key(f, h): f for f in (x.split(TAB) for x in L[1:] if x)}, h


plan = {"ENTRIES.tsv": ("provenance", lambda f, h: f[0]), "CHECKS.tsv": ("who", lambda f, h: (f[0], f[h.index("record_at")]))}
repl, other = {}, []
for name, (col, key) in plan.items():
    o, h = load(os.path.join(OLD, name), key)
    n, _ = load(os.path.join(NEW, name), key)
    if not h:
        continue
    i = h.index(col)
    for k in o:
        if k in n and o[k] != n[k]:
            if [x for j, x in enumerate(o[k]) if j != i] == [x for j, x in enumerate(n[k]) if j != i]:
                repl[(name, k, o[k][i])] = n[k][i]
            else:
                other.append((name, k))
print("cells to carry:", len(repl), "| rows differing in other cells (not touched):", len(other), other[:5])
if DRY or not repl:
    sys.exit(0)
bk = os.path.join(HERE, "master_backups", "before_replace_scalars_%s_%s" % (
    os.path.basename(os.path.normpath(NEW)), datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")))
os.makedirs(bk, exist_ok=True)
for name in plan:
    shutil.copy2(os.path.join(HERE, name), os.path.join(bk, name))
for name, (col, key) in plan.items():
    files = [os.path.join(HERE, name)] + sorted(glob.glob(os.path.join(HERE, "staging", "main*", name)))
    for p in files:
        if os.path.normpath(p) == os.path.normpath(os.path.join(NEW, name)):
            continue
        L = open(p, encoding="utf-8", newline="").read().split(NL)
        h = L[0].split(TAB)
        if col not in h or (name == "CHECKS.tsv" and "record_at" not in h):
            continue
        i = h.index(col)
        n = 0
        for x in range(1, len(L)):
            f = L[x].split(TAB)
            if len(f) <= i:
                continue
            k = key(f, h)
            r = repl.get((name, k, f[i]))
            if r is not None:
                f[i] = r
                L[x] = TAB.join(f)
                n += 1
        if n:
            open(p + ".tmp", "w", encoding="utf-8", newline="").write(NL.join(L))
            os.replace(p + ".tmp", p)
            print(os.path.relpath(p, HERE), n)
r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), ".", "--quiet"], cwd=HERE,
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print("check_index:", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1])
