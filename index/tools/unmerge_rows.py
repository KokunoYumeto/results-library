"""Take out of the master the rows an earlier version of a slice wrote, before its new version is merged (main only).

merge_index.py only adds rows (LINKS, CHECKS, TODO) and unites list cells (ENTRIES), so a regenerated slice whose rows
changed would leave the old rows in the master beside the new ones. This removes from the master's LINKS.tsv, CHECKS.tsv
and TODO.tsv every row that is, exactly, a row of the old version's file (a copy of the slice folder kept before it was
regenerated). Rows another slice also wrote, identically, are restored when that slice is merged again; the report says how
many removed rows the new version writes again. ENTRIES are left alone (their list cells only ever grow). The master is
backed up first (master_backups/<UTC>_before_unmerge_<slice>/) and checked after.

usage: python -I -B unmerge_rows.py <old slice folder copy> <slice folder> [--dry-run]
Main 329fb1e6 (Claude Opus 5.5 at effort max), 27 Nov 2026."""
import datetime
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
NL = chr(10)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) != 2:
    sys.exit(__doc__)
old, new = args
dry = "--dry-run" in sys.argv


def body(path):
    if not os.path.exists(path):
        return []
    return [x for x in open(path, encoding="utf-8").read().split(NL)[1:] if x]


stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
bk = os.path.join(HERE, "master_backups", "%s_before_unmerge_%s" % (stamp, os.path.basename(os.path.normpath(new))))
report = {}
for name in ("LINKS.tsv", "CHECKS.tsv", "TODO.tsv"):
    gone = set(body(os.path.join(old, name)))
    if not gone:
        continue
    again = set(body(os.path.join(new, name)))
    p = os.path.join(HERE, name)
    lines = open(p, encoding="utf-8").read().split(NL)
    head, rows = lines[0], [x for x in lines[1:] if x]
    keep = [x for x in rows if x not in gone]
    report[name] = {"removed": len(rows) - len(keep), "written again by the new version": len(gone & again)}
    if not dry and len(keep) != len(rows):
        os.makedirs(bk, exist_ok=True)
        shutil.copy2(p, os.path.join(bk, name))
        with open(p + ".tmp", "w", encoding="utf-8", newline=NL) as f:
            f.write(NL.join([head] + keep) + NL)
        os.replace(p + ".tmp", p)
print(("DRY RUN: " if dry else "") + str(report) + ("" if dry else " | backup " + os.path.relpath(bk, HERE)))
if not dry:
    print(subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), HERE, "--quiet"],
                         capture_output=True, text=True, encoding="utf-8").stdout.strip().splitlines()[-1:])
