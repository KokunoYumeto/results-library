"""Exact replacements of model names in provenance cells (ENTRIES.tsv), in the master and in the slice files that wrote them,
so that a rebuild gives the same master. 27 Nov 2026 ~13:3x UTC, the user (a remark, left out) Main 329fb1e6 (Claude Opus 5.5 at effort max). The master is backed up first and checked after.
usage: python -I -B fix_model_names.py [--dry-run]"""
import datetime
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAB, NL = chr(9), chr(10)
NEW_S6 = "Codex: GPT-5.6 Sol to 4 Sep 2026, then GPT-6.0 Astra, both at reasoning effort max with ultra (sub-agent spawning) enabled"
REPL = [
    ("(Codex: GPT-5.6 Sol at reasoning effort ultra to 4 Sep 2026, then GPT-6 Astra at reasoning effort ultra)",
     "(%s)" % NEW_S6),
    ("(GPT-5.6 Sol at reasoning effort ultra to 4 Sep 2026, then GPT-6 Astra at reasoning effort ultra, in Codex)",
     "(%s)" % NEW_S6),
    ("(GPT-5.4 Pro, GPT-5.5 Pro or GPT-5.6 Pro (ChatGPT Pro mode, at reasoning effort ultra; each note's model by its date))",
     "(GPT-5.4 Pro, GPT-5.5 Pro or GPT-5.6 Pro (ChatGPT Pro mode, reasoning effort max with ultra enabled, the setting before "
     "24 Oct 2026; each note's model by its date))"),
    ("(Codex at reasoning effort ultra: GPT-6 Astra from 5 Sep 2026, GPT-5.6 Sol before (by date))",
     "(Codex: GPT-6.0 Astra at reasoning effort max with ultra (sub-agent spawning) enabled from 5 Sep 2026, GPT-5.6 Sol at the "
     "same setting before (by date))"),
    ("GPT-5-series Pro models (ChatGPT Pro mode, at reasoning effort ultra)",
     "GPT-5-series Pro models (ChatGPT Pro mode, reasoning effort max with ultra enabled)"),
]
FILES = ["ENTRIES.tsv", "staging/main_s6_workbench/ENTRIES.tsv", "staging/main_deposits/ENTRIES.tsv",
         "staging/main_areas/ENTRIES.tsv", "staging/main_objects/ENTRIES.tsv", "staging/main_wb_checks/ENTRIES.tsv"]
dry = "--dry-run" in sys.argv
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
for rel in FILES:
    p = os.path.join(HERE, rel)
    lines = open(p, encoding="utf-8").read().split(NL)
    pi = lines[0].split(TAB).index("provenance")
    n = 0
    for i in range(1, len(lines)):
        c = lines[i].split(TAB)
        if len(c) > pi:
            v = c[pi]
            for old, new in REPL:
                v = v.replace(old, new)
            if v != c[pi]:
                c[pi] = v
                lines[i] = TAB.join(c)
                n += 1
    print("%s%s: %d provenance cells" % ("DRY RUN: " if dry else "", rel, n))
    if n and not dry:
        bk = os.path.join(HERE, "master_backups", stamp + "_model_names", os.path.dirname(rel))
        os.makedirs(bk, exist_ok=True)
        shutil.copy2(p, os.path.join(bk, os.path.basename(rel)))
        with open(p + ".tmp", "w", encoding="utf-8", newline=NL) as f:
            f.write(NL.join(lines))
        os.replace(p + ".tmp", p)
if not dry:
    print(subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), HERE, "--quiet"],
                         capture_output=True, text=True, encoding="utf-8").stdout.strip().splitlines()[-1:])
