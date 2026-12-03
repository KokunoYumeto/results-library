"""Find the index entries of a run's own ids (exact: an eid, a run id or an alias in run_ids), for writing a reading slice.
usage: python -I -B find_eid.py RUN ID [ID ...]      (an ID ending in * lists every id of the run with that prefix)
Prints: ID -> eid | kind | place (the place relative to the run's folder). Main 329fb1e6 (Claude Opus 5.5 at effort max),
26 Nov 2026."""
import csv
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 3:
    sys.exit(__doc__)
run, ids = sys.argv[1], sys.argv[2:]
rows = [e for e in csv.DictReader(open(os.path.join(HERE, "ENTRIES.tsv"), encoding="utf-8"), delimiter="\t")
        if e["eid"].startswith("E:%s:" % run)]
by = {}
for e in rows:
    keys = {e["eid"].split(":", 2)[2]} | {r.strip().split(":", 1)[1] for r in e["run_ids"].split(" ; ")
                                           if r.strip().startswith(run + ":")}
    for k in keys:
        by.setdefault(k, []).append(e)


def show(k, e):
    place = e["statement_at"].split("_unzipped/")[-1]
    print("%s -> %s | %s | %s" % (k, e["eid"], e["kind"], place))


for i in ids:
    if i.endswith("*"):
        hits = sorted(k for k in by if k.startswith(i[:-1]))
        for k in hits:
            show(k, by[k][0])
        if not hits:
            print("%s -> (none)" % i)
    elif i in by:
        for e in by[i]:
            show(i, e)
    else:
        print("%s -> (none)" % i)
