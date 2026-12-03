"""Write RUN_MODELS.tsv's models into the master's provenance cells that carry the extractor's fallback ("model and effort
as in the run's CHECK_EVENTS"), the same way mech_index.py now writes them, so that a rebuild gives the same master.
The master is backed up first (master_backups/<UTC time>_run_models/); the master is checked after.
Main 329fb1e6 (Claude Opus 5.5 at effort max), 27 Nov 2026. usage: python -I -B fix_run_models.py [--dry-run]"""
import csv
import datetime
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAB, NL = chr(9), chr(10)
OLD = "(model and effort as in the run's CHECK_EVENTS)"
dry = "--dry-run" in sys.argv
with open(os.path.join(HERE, "RUN_MODELS.tsv"), encoding="utf-8") as f:
    MODEL = {r["run"]: r["model"] for r in csv.DictReader(f, delimiter=TAB)}
p = os.path.join(HERE, "ENTRIES.tsv")
lines = open(p, encoding="utf-8").read().split(NL)
head = lines[0].split(TAB)
pi = head.index("provenance")
n, left, runs = 0, 0, set()
for i in range(1, len(lines)):
    if not lines[i]:
        continue
    c = lines[i].split(TAB)
    if len(c) > pi and OLD in c[pi]:
        run = c[0].split(":")[1]
        if run in MODEL:
            c[pi] = c[pi].replace(OLD, "(%s)" % MODEL[run])
            lines[i] = TAB.join(c)
            n += 1
            runs.add(run)
        else:
            left += 1
print("%sprovenance cells set: %d in %d runs; left with the fallback: %d" % ("DRY RUN: " if dry else "", n, len(runs), left))
if not dry and n:
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bk = os.path.join(HERE, "master_backups", stamp + "_run_models")
    os.makedirs(bk)
    shutil.copy2(p, os.path.join(bk, "ENTRIES.tsv"))
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline=NL) as f:
        f.write(NL.join(lines))
    os.replace(tmp, p)
    print("backup", os.path.relpath(bk, HERE))
    print(subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), HERE, "--quiet"],
                         capture_output=True, text=True, encoding="utf-8").stdout.strip().splitlines()[-1:])
