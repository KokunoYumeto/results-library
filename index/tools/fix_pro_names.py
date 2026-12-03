"""The Pro-mode model under one name in every provenance, who and recorded_by cell: 'GPT-6.0 Astra (ChatGPT Pro mode)'
(intake_staging.canon_pro), in the master tables and in every reading slice (staging/main*), so that a rebuild, which
re-merges the slices and keeps a scalar cell as the master has it, gives the same master.
27 Nov 2026, the to-do of 13:47 UTC (the index-wide normalization of model names), on the user's naming: 26 Nov, the exact
name of the Pro-mode model is GPT-6.0 Astra, ChatGPT Pro mode; 27 Nov ~13:2x UTC, "6.0 is meaningful" now that GPT-6.2
Astra at max exists. The cells said 'GPT-6 Astra Pro at effort not exposed', '... at inherited effort', 'GPT-6 Astra
(OpenAI)', 'GPT-6.0 Astra (ChatGPT Pro mode; effort set by the mode)' and more (canon_pro's comment lists them).
What a cell quotes after "; the run's record:" (the extractor's quotation of the run's own words) is left as written; a
cell naming Codex or a reasoning effort by its value is left as it is. The extractor writes the same name itself
(mech_index.canon_model), so its folders (staging/mech) are not touched.
Never during a rebuild. The master tables are backed up first; row counts and every other cell are checked after, and
check_index.py runs on the master. Main 329fb1e6 (Claude Opus 5.5 at effort max).
usage: python -I -B fix_pro_names.py [--dry-run]"""
import collections
import datetime
import glob
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from intake_staging import canon_pro, NOT_PRO  # noqa: E402

TAB, NL = "\t", "\n"
COLS = ("provenance", "who", "recorded_by")
QUOTE = "; the run's record:"
MASTER = ["ENTRIES.tsv", "CHECKS.tsv", "LINKS.tsv", "QUESTIONS.tsv", "OBJECTS.tsv", "TODO.tsv"]
DRY = "--dry-run" in sys.argv


def fix_cell(v):
    """The part before the quotation of the run's words, unless the whole cell, quotation included, names Codex or a
    reasoning effort by its value (the extractor writes a Codex run's model before its quotation without the word)."""
    if NOT_PRO.search(v):
        return v
    head, sep, tail = v.partition(QUOTE)
    return canon_pro(head) + sep + tail


def fix_file(path):
    """Returns (changed cells by column, rows) after checking that only the named columns changed."""
    raw = open(path, encoding="utf-8", newline="").read()
    lines = raw.split(NL)
    head = lines[0].split(TAB)
    idx = [i for i, c in enumerate(head) if c in COLS]
    if not idx:
        return {}, 0
    n = collections.Counter()
    out = [lines[0]]
    for l in lines[1:]:
        if not l:
            out.append(l)
            continue
        f = l.split(TAB)
        for i in idx:
            if i < len(f):
                nv = fix_cell(f[i])
                if nv != f[i]:
                    n[head[i]] += 1
                    f[i] = nv
        out.append(TAB.join(f))
    new = NL.join(out)
    a, b = raw.split(NL), new.split(NL)
    assert len(a) == len(b), path
    for x, y in zip(a, b):
        if x != y:
            fx, fy = x.split(TAB), y.split(TAB)
            assert len(fx) == len(fy) and all(fx[i] == fy[i] for i in range(len(fx)) if i not in idx), path
    if n and not DRY:
        tmp = path + ".tmp_pro_names"
        open(tmp, "w", encoding="utf-8", newline="").write(new)
        os.replace(tmp, path)
    return dict(n), len(lines) - 1


def main():
    if not DRY:
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        bk = os.path.join(HERE, "master_backups", "before_pro_names_" + stamp)
        os.makedirs(bk, exist_ok=True)
        for m in MASTER:
            shutil.copy2(os.path.join(HERE, m), os.path.join(bk, m))
        print("master backed up to", os.path.relpath(bk, HERE))
    total = collections.Counter()
    files = [os.path.join(HERE, m) for m in MASTER] + sorted(
        p for p in glob.glob(os.path.join(HERE, "staging", "main*", "*.tsv")))
    for p in files:
        n, rows = fix_file(p)
        if n:
            total.update(n)
            print("%-70s %s" % (os.path.relpath(p, HERE).replace("\\", "/"), n))
    print(("DRY RUN: would change" if DRY else "changed"), dict(total), "cells")
    if not DRY:
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), ".", "--quiet"], cwd=HERE,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("check_index:", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1])


if __name__ == "__main__":
    main()
