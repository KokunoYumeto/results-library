"""Provenance cells 'ours: ...' that name no model get the model of their run (27 Nov 2026, the to-do of 13:47 UTC: the
README requires 'ours: <run> (<model> at effort <e>)'; after rebuild 62, 1,624 'ours' cells named none). Rules, in order:
1. the run's row in RUN_MODELS.tsv;
2. else the model the run's other entries name in their provenance (the most common), when they name one;
3. else, for a row an intake slice wrote (recorded_by '... taken in by main'), 'GPT-6.0 Astra (ChatGPT Pro mode)': every
   return intake_staging.py takes in is a Pro run.
A cell ending in the old extractor's parenthesis, an agent path or worker name ('(/root)', '(consequences_criteria)'),
gets '(<model>; agent <path>)'; any other cell gets ' (<model>)' appended. Cells left without a model (the Hexagon
postings, the connection maps, the archive sweeps' corrections: their authors are read where they are recorded) are
listed. The same exact replacement is made in every reading slice (staging/main*) that wrote the row, so a rebuild gives the
same master. The master tables are backed up first and check_index.py runs after. Main 329fb1e6 (Claude Opus 5.5 at
effort max). usage: python -I -B fix_missing_models.py [--dry-run]"""
import collections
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
DRY = "--dry-run" in sys.argv
PRO = "GPT-6.0 Astra (ChatGPT Pro mode)"
# models only (27 Nov 2026): an 'ours' cell that names Grothendieck or Hua as its source still lacks our model
NAMES = re.compile(r"(?i)gpt|claude|opus|fable|sonnet|haiku|gemini|astra|codex|\bsol\b|deep think")
MODEL_IN = re.compile(r"\((GPT-[^()]*(?:\([^()]*\))?[^()]*|Claude [^()]*|Codex[^()]*|Gemini [^()]*)\)\s*$")
AGENT_TAIL = re.compile(r"\s*\((/root[^()]*|[a-z][a-z0-9_]*(?:/[a-z0-9_]+)*)\)\s*$")
# rule 2 takes a model name standing alone, never a phrase about one reading ('Claude Opus 5.5 at effort max, reading
# 150_058-071' names the reader of 16 AG_CORRECTIONS entries, not of the others)
CLEAN = re.compile(r"^(?:GPT-\d(?:\.\d)? \w+ \(ChatGPT Pro mode\)|GPT-\d(?:\.\d)? \w+ at reasoning effort [\w ()-]+|"
                   r"Claude \w+ \d(?:\.\d)? at effort \w+|Gemini [\w .]+\([^()]*\))$")


def run_models():
    out = {}
    with open(os.path.join(HERE, "RUN_MODELS.tsv"), encoding="utf-8") as f:
        f.readline()
        for ln in f:
            c = ln.rstrip(NL).split(TAB)
            if len(c) > 1:
                out[c[0]] = c[1]
    return out


def main():
    rm = run_models()
    L = open(os.path.join(HERE, "ENTRIES.tsv"), encoding="utf-8", newline="").read().split(NL)
    H = L[0].split(TAB)
    ip, ib = H.index("provenance"), H.index("recorded_by")
    named = collections.defaultdict(collections.Counter)
    for ln in L[1:]:
        c = ln.split(TAB)
        if len(c) > ip and c[ip].startswith("ours:"):
            m = MODEL_IN.search(c[ip])
            if m and CLEAN.match(m.group(1)):
                named[c[0].split(":")[1]][m.group(1)] += 1
    repl, left, how = {}, collections.Counter(), collections.Counter()
    for ln in L[1:]:
        c = ln.split(TAB)
        if len(c) <= ib or not c[ip].startswith("ours:") or NAMES.search(c[ip]):
            continue
        run = c[0].split(":")[1]
        model, rule = rm.get(run), "RUN_MODELS"
        if not model and named[run]:
            model, rule = named[run].most_common(1)[0][0], "the run's other entries"
        if not model and "taken in by main" in c[ib]:
            model, rule = PRO, "an intake slice (Pro runs only)"
        if not model:
            left[("hexagon" if run.startswith("hexagon-") else run)] += 1
            continue
        m = AGENT_TAIL.search(c[ip])
        new = (c[ip][:m.start()] + " (%s; agent %s)" % (model, m.group(1))) if m else (c[ip] + " (%s)" % model)
        repl[(c[0], c[ip])] = new
        how[rule] += 1
    print("cells given a model:", len(repl), dict(how))
    print("left without a model (authors to read):", dict(left))
    for (e, old), new in list(repl.items())[:4]:
        print("  ", e, "|", old[:90], "->", new[-80:])
    if DRY:
        return
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bk = os.path.join(HERE, "master_backups", "before_missing_models_" + stamp)
    os.makedirs(bk, exist_ok=True)
    shutil.copy2(os.path.join(HERE, "ENTRIES.tsv"), os.path.join(bk, "ENTRIES.tsv"))
    n = collections.Counter()
    for p in [os.path.join(HERE, "ENTRIES.tsv")] + sorted(glob.glob(os.path.join(HERE, "staging", "main*", "ENTRIES.tsv"))):
        raw = open(p, encoding="utf-8", newline="").read()
        lines = raw.split(NL)
        h = lines[0].split(TAB)
        if "provenance" not in h:
            continue
        i = h.index("provenance")
        changed = 0
        for k in range(1, len(lines)):
            c = lines[k].split(TAB)
            if len(c) > i and (c[0], c[i]) in repl:
                c[i] = repl[(c[0], c[i])]
                lines[k] = TAB.join(c)
                changed += 1
        if changed:
            tmp = p + ".tmp_missing_models"
            open(tmp, "w", encoding="utf-8", newline="").write(NL.join(lines))
            os.replace(tmp, p)
            n[os.path.relpath(p, HERE).replace("\\", "/")] = changed
    print("rows changed:", dict(n))
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), ".", "--quiet"], cwd=HERE,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("check_index:", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1])


if __name__ == "__main__":
    main()
