"""Restate in the master the places of a main slice's own entries that the slice now reads differently (27 Nov 2026, main
329fb1e6, Claude Opus 5.5 at effort max). merge_index.py keeps the master's statement_at for an eid it already holds and
writes a conflict; when the slice itself has corrected the place (it reads its source better), the master must follow.
For every ENTRIES row of the slice whose eid is in the master with another statement_at, and whose master row the slice
wrote (the same recorded_by and provenance), the master's statement_at becomes the slice's; nothing else changes. The
master's ENTRIES.tsv is backed up first (master_backups/before_restate_<slice>_<UTC>/). Then merge the slice as usual:
the merge unites the rest and adds the new places' texts to TEXT.jsonl. A row another writer made is listed and left.
Never during a rebuild.
usage: python -I -B restate_slice.py staging/<slice> [--apply]"""
import datetime
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
NL, TAB = chr(10), chr(9)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
folder = args[0] if os.path.isabs(args[0]) else os.path.join(HERE, args[0])


def read(p):
    L = [x for x in open(p, encoding="utf-8").read().split(NL) if x.strip()]
    return L[0].split(TAB), [x.split(TAB) for x in L[1:]]


sh, srows = read(os.path.join(folder, "ENTRIES.tsv"))
mpath = os.path.join(HERE, "ENTRIES.tsv")
mh, mrows = read(mpath)
si, mi = {x: k for k, x in enumerate(sh)}, {x: k for k, x in enumerate(mh)}
bad = [r[0] for r in mrows if len(r) != len(mh)]
if bad:
    sys.exit("NOT RESTATED: %d master rows have the wrong number of cells (%s)" % (len(bad), bad[:3]))
mine = {r[si["eid"]]: r for r in srows}
changed, left = [], []
for r in mrows:
    s = mine.get(r[mi["eid"]])
    if not s or s[si["statement_at"]] == r[mi["statement_at"]]:
        continue
    if r[mi["recorded_by"]] == s[si["recorded_by"]] and r[mi["provenance"]] == s[si["provenance"]]:
        changed.append((r[mi["eid"]], r[mi["statement_at"]], s[si["statement_at"]]))
        r[mi["statement_at"]] = s[si["statement_at"]]
    else:
        left.append(r[mi["eid"]])
for c in changed:
    print("restated", c[0], "|", c[1], "->", c[2])
if left:
    print("left (another writer's row):", left)
print("restated", len(changed), "| left", len(left), "" if "--apply" in sys.argv else "(dry run)")
if changed and "--apply" in sys.argv:
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bk = os.path.join(HERE, "master_backups", "before_restate_%s_%s" % (os.path.basename(folder.rstrip("/" + chr(92))), stamp))
    os.makedirs(bk)
    shutil.copy2(mpath, bk)
    with open(mpath, "w", encoding="utf-8", newline=NL) as f:
        f.write(TAB.join(mh) + NL)
        for r in mrows:
            f.write(TAB.join(r) + NL)
    print("master ENTRIES.tsv written; backup in", bk)
