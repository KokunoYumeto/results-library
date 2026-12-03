"""Merge a checked staging folder into the master tables of the results index (main only).

usage: python -I -B ~/Documents/results_index/merge_index.py staging/<agent id> [--dry-run]

1. The folder must pass check_index.py.
2. The master tables are backed up to master_backups/<UTC time>/.
3. ENTRIES: the statement text is copied from statement_at with its sha256 into TEXT.jsonl. An eid already in the master
   with the same statement_at gets its list cells united; with another statement_at it goes to CONFLICTS.tsv.
4. QUESTIONS and OBJECTS: new ids are added; known ids get their list cells united; a different wording of an existing
   question or name goes to CONFLICTS.tsv (the master keeps its own). A known question with no parent takes the slice's
   parent; a different parent goes to CONFLICTS.tsv (26 Nov 2026).
5. LINKS, CHECKS and TODO: rows not already present are appended.
6. A line goes to MERGE_LOG.tsv; the master is checked again.
Written by main 329fb1e6 (Claude Opus 5.5 at effort max), 25 Nov 2026.
"""
import datetime
import hashlib
import json
import re
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = r"~/Documents"
CHECK = os.path.join(HERE, "check_index.py")
SEP = " ; "
LISTS = {"QUESTIONS.tsv": ["objects", "asked_at"], "OBJECTS.tsv": ["also_written_as"],
         "ENTRIES.tsv": ["also_at", "run_ids", "questions", "objects"]}
WORDING = {"QUESTIONS.tsv": "question", "OBJECTS.tsv": "name", "ENTRIES.tsv": "statement_at"}


def read(path):
    if not os.path.exists(path):
        return None, []
    rows = [r for r in open(path, encoding="utf-8").read().split("\n") if r.strip()]
    head = rows[0].split("\t")
    return head, [dict(zip(head, r.split("\t"))) for r in rows[1:]]


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(head) + "\n")
        for r in rows:
            f.write("\t".join(r.get(h, "") for h in head) + "\n")


FILTER = re.compile(r"(?i)\btang(?![a-z])")  # the name filter of the 67c rule: no table stores a text that matches it
WITHHELD = "(text withheld: it matches the 67c name filter)"
KEEP_AS_IS = {"qid", "oid", "eid", "a", "b", "via", "target", "statement_at", "also_at", "proof_at", "asked_at",
              "defined_at", "written_at", "record_at", "run_ids", "questions", "objects", "parent"}


def guard(head, rows):
    """Replace every free-text field that matches the name filter (ids and places are left; they are checked apart)."""
    n = 0
    for r in rows:
        for h in head:
            if h not in KEEP_AS_IS and FILTER.search(r.get(h, "")):
                r[h] = WITHHELD
                n += 1
    return n


def unite(a, b):
    out = [x.strip() for x in a.split(SEP) if x.strip()]
    for x in b.split(SEP):
        if x.strip() and x.strip() not in out:
            out.append(x.strip())
    return SEP.join(out)


def text_at(place):
    path, _, rng = place.rpartition(":")
    a, _, b = rng.partition("-")
    a, b = int(a), int(b or a)
    with open(os.path.join(DOCS, path), encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")
    return "\n".join(lines[a - 1:b])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    dry = "--dry-run" in sys.argv
    folder = args[0] if os.path.isabs(args[0]) else os.path.join(HERE, args[0])
    r = subprocess.run([sys.executable, "-I", "-B", CHECK, folder, "--quiet"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        print(r.stdout)
        sys.exit("not merged: the folder does not pass check_index.py")
    now = datetime.datetime.now(datetime.timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    if not dry and "--no-backup" not in sys.argv:
        bk = os.path.join(HERE, "master_backups", stamp)
        os.makedirs(bk, exist_ok=True)
        for n in os.listdir(HERE):
            if n.endswith((".tsv", ".jsonl")):
                shutil.copy2(os.path.join(HERE, n), bk)
    conflicts, added, united, texts = [], {}, {}, []
    for name in ("OBJECTS.tsv", "QUESTIONS.tsv", "ENTRIES.tsv", "LINKS.tsv", "CHECKS.tsv", "TODO.tsv"):
        sh, srows = read(os.path.join(folder, name))
        if sh is None:
            continue
        if guard(sh, srows):
            print("withheld fields matching the name filter in", name)
        mh, mrows = read(os.path.join(HERE, name))
        added[name] = united[name] = 0
        if name in LISTS:
            index = {m[mh[0]]: m for m in mrows}
            for s in srows:
                key = s[sh[0]]
                if key in index:
                    m = index[key]
                    if m[WORDING[name]].strip() != s[WORDING[name]].strip():
                        conflicts.append([stamp, name, key, WORDING[name], m[WORDING[name]][:300], s[WORDING[name]][:300],
                                          os.path.relpath(folder, HERE)])
                        continue
                    for col in LISTS[name]:
                        m[col] = unite(m[col], s[col])
                    # a question's parent (26 Nov 2026, the areas): an empty parent takes the slice's; a different
                    # parent is a conflict and the master's stays (refresh_run_questions.py follows the same rule)
                    if name == "QUESTIONS.tsv" and s.get("parent", "").strip():
                        if not m.get("parent", "").strip():
                            m["parent"] = s["parent"].strip()
                        elif m["parent"].strip() != s["parent"].strip():
                            conflicts.append([stamp, name, key, "parent", m["parent"][:300], s["parent"][:300],
                                              os.path.relpath(folder, HERE)])
                    united[name] += 1
                else:
                    mrows.append(s)
                    index[key] = s
                    added[name] += 1
                if name == "ENTRIES.tsv" and not s["statement_at"].startswith("cite: "):
                    t = text_at(s["statement_at"])
                    if re.search(r"(?i)\btang(?![a-z])", t):  # the name filter of the 67c rule: never store such a text
                        continue
                    texts.append({"eid": key, "place": s["statement_at"], "sha256": hashlib.sha256(t.encode("utf-8")).hexdigest(),
                                  "text": t, "merged": stamp, "from": os.path.relpath(folder, HERE)})
        elif name == "CHECKS.tsv":
            have = {(m.get("eid", ""), m.get("record_at", "")) for m in mrows}
            for s in srows:
                k = (s.get("eid", ""), s.get("record_at", ""))
                if k not in have:
                    mrows.append(s)
                    have.add(k)
                    added[name] += 1
        else:
            have = {tuple(m.get(h, "") for h in mh) for m in mrows}
            for s in srows:
                t = tuple(s.get(h, "") for h in mh)
                if t not in have:
                    mrows.append(s)
                    have.add(t)
                    added[name] += 1
        if not dry:
            write(os.path.join(HERE, name), mh, mrows)
    tpath = os.path.join(HERE, "TEXT.jsonl")
    have_text = set()
    if os.path.exists(tpath):
        for ln in open(tpath, encoding="utf-8"):
            if ln.strip():
                j = json.loads(ln)
                have_text.add((j["eid"], j["place"], j["sha256"]))
    texts = [t for t in texts if (t["eid"], t["place"], t["sha256"]) not in have_text]
    if not dry:
        with open(tpath, "a", encoding="utf-8", newline="\n") as f:
            for t in texts:
                f.write(json.dumps(t, ensure_ascii=False) + "\n")
        cpath = os.path.join(HERE, "CONFLICTS.tsv")
        new = not os.path.exists(cpath)
        with open(cpath, "a", encoding="utf-8", newline="\n") as f:
            if new:
                f.write("when\ttable\tid\tcolumn\tmaster\tstaging\tfrom\n")
            for c in conflicts:
                f.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in c) + "\n")
        lpath = os.path.join(HERE, "MERGE_LOG.tsv")
        new = not os.path.exists(lpath)
        with open(lpath, "a", encoding="utf-8", newline="\n") as f:
            if new:
                f.write("when\tfrom\tadded\tunited\tconflicts\ttexts\n")
            f.write("\t".join([stamp, os.path.relpath(folder, HERE), json.dumps(added), json.dumps(united), str(len(conflicts)),
                               str(len(texts))]) + "\n")
    print(("DRY RUN: " if dry else "merged %s: " % os.path.relpath(folder, HERE)) + "added %s; united %s; conflicts %d; texts %d"
          % (added, united, len(conflicts), len(texts)))
    for c in conflicts[:20]:
        print("CONFLICT", c[1], c[2], "| master:", c[4][:100], "| staging:", c[5][:100])
    if not dry and "--no-final-check" not in sys.argv:
        r = subprocess.run([sys.executable, "-I", "-B", CHECK, HERE, "--quiet"], capture_output=True, text=True, encoding="utf-8")
        print("master after merge:", r.stdout.strip().splitlines()[-1])


if __name__ == "__main__":
    main()
