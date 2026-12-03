"""Put the runs' newest wording of their questions into the master (main 329fb1e6, Claude Opus 5.5 at effort max, 26 Nov
2026). A run's newer folder rewords the rows of its QUESTIONS.tsv (the state, the gate) and closes some; the master keeps
the wording of the folder it was entered from, so a re-merge of staging/main_run_questions reports a conflict. This tool
reads staging/main_run_questions/REFRESH.tsv (written by that slice: qid, newest wording, newest place, open or answered),
backs up QUESTIONS.tsv, and for each row sets the question's wording to the newest and puts the newest place first in
asked_at, keeping the earlier places. It then lists the questions the run now marks answered: their answering entries are
linked by reading (settles / partly_settles / refutes), not here.
usage: python -I -B refresh_run_questions.py [--dry-run]"""
import csv
import datetime
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAB = "\t"
rf = os.path.join(HERE, "staging", "main_run_questions", "REFRESH.tsv")
new = {r["qid"]: r for r in csv.DictReader(open(rf, encoding="utf-8"), delimiter="\t")}
lines = open(os.path.join(HERE, "QUESTIONS.tsv"), encoding="utf-8").read().split("\n")
hd = lines[0].split(TAB)
wi, ai = hd.index("question"), hd.index("asked_at")
changed, answered = 0, []
for k in range(1, len(lines)):
    f = lines[k].split(TAB)
    if len(f) != len(hd) or f[0] not in new:
        continue
    r = new[f[0]]
    places = [r["place"]] + [p.strip() for p in f[ai].split(" ; ") if p.strip() and p.strip() != r["place"]]
    if (f[wi], f[ai]) != (r["question"], " ; ".join(places)):
        f[wi], f[ai] = r["question"], " ; ".join(places)
        lines[k] = TAB.join(f)
        changed += 1
    if r["state"] != "open":
        answered.append((f[0], r["state"], r["place"]))
# the parents main set in the slice's PARENT map (a merge does not change a question's parent): an empty parent in the
# master takes the slice's
pi = hd.index("parent")
sq = {q["qid"]: q for q in csv.DictReader(open(os.path.join(HERE, "staging", "main_run_questions", "QUESTIONS.tsv"),
                                               encoding="utf-8"), delimiter="\t")}
for k in range(1, len(lines)):
    f = lines[k].split(TAB)
    if len(f) == len(hd) and f[0] in sq and sq[f[0]]["parent"] and not f[pi].strip():
        f[pi] = sq[f[0]]["parent"]
        lines[k] = TAB.join(f)
        changed += 1
        print("parent set:", f[0], "->", f[pi])
if changed and "--dry-run" not in sys.argv:
    st = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bk = os.path.join(HERE, "master_backups", "before_refresh_run_questions_" + st)
    os.makedirs(bk)
    shutil.copy2(os.path.join(HERE, "QUESTIONS.tsv"), bk)
    open(os.path.join(HERE, "QUESTIONS.tsv"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("backup", os.path.relpath(bk, HERE))
print("questions refreshed: %d%s" % (changed, " (dry run)" if "--dry-run" in sys.argv else ""))
print("now marked answered by their runs (link the answering entries by reading): %d" % len(answered))
for q, s, p in answered:
    print("  %s | %s | %s" % (q, s, p))
