"""Rebuild the master tables of the results index after a change to mech_index.py or list_envs.py: the recipe of
task_notes/results_index_20261125.md as one command. Main 329fb1e6 (Claude Opus 5.5 at effort max), 26 Nov 2026.

usage: python -I -B ~/Documents/results_index/rebuild_master.py LABEL [--skip-mech] [--force]
0. (26 Nov 2026) stop before anything if a return folder the master or a main slice names is gone (refresh_pages.py for
   the second passes, repoint_retired.py for the research returns; --force starts anyway);
1. back up the master tables to master_backups/before_<LABEL>_<UTC>/ (mech_index's output is kept there too);
2. run mech_index.py over every research run (unless --skip-mech); check every staging/mech/<RUN>; stop on an error;
3. strip from ENTRIES, CHECKS and TODO the rows written by mech_index.py or attach_intake_checks.py, and the TEXT rows
   of entries no longer present;
4. merge every staging/mech/<RUN>; then every reading slice staging/main* in the order of its first merge (new slices
   after them, oldest first); then attach_intake_checks.py afresh and its folders;
5. check the master, rebuild the surveys, count the index lines that match the 67c name filter (must be 0), and print
   the runs whose number of entries changed;
6. (26 Nov 2026) report the eids that left the index or whose statement changed (EID_CHANGES.tsv in the backup), and if an
   eid left (unless --allow-leaving, for an intended removal) or a run's extractor folder failed to merge, put the
   master back to the backup and print RESTORED. The extractor's rows on other runs' statements (staging/mech_xrun) merge
   after every run's own folder.
"""
import collections
import csv
import datetime
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PY = [sys.executable, "-I", "-B"]
MECH_BY = ("(mech_index.py)", "(attach_intake_checks.py)", "(attach_review_checks.py)")
FILTER = re.compile(r"(?i)\btang(?![a-z])")
TABLES = ("QUESTIONS.tsv", "OBJECTS.tsv", "ENTRIES.tsv", "LINKS.tsv", "CHECKS.tsv", "TODO.tsv")


def run(args, check=True):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=HERE)
    if check and r.returncode != 0:
        print(r.stdout[-4000:])
        print(r.stderr[-4000:])
        sys.exit("FAILED: " + " ".join(os.path.basename(a) for a in args))
    return r


def rows_of(path):
    lines = [x for x in open(path, encoding="utf-8").read().split("\n") if x.strip()]
    return lines[0], lines[1:]


def per_run(path):
    c = collections.Counter()
    for ln in rows_of(path)[1]:
        eid = ln.split("\t", 1)[0]
        if eid.count(":") >= 2:
            c[eid.split(":")[1]] += 1
    return c


RETURN_DIR = re.compile(r"grothendieck_archive_transcription_20261110/(research_returns|second_pass_returns)/([^/:\t ;]+_unzipped)/")


def missing_folders():
    """26 Nov 2026 (rebuild 51 restored the master: MOONSHINE checkpoint 01, retired, was still named by main's rows): every
    return folder the master or a main slice names must exist before a rebuild starts."""
    docs = os.path.dirname(HERE)
    named = collections.defaultdict(set)
    files = [os.path.join(HERE, t) for t in TABLES]
    for d in os.listdir(os.path.join(HERE, "staging")):
        if d.startswith("main"):
            files += [os.path.join(HERE, "staging", d, t) for t in TABLES]
    cols = {"statement_at", "also_at", "proof_at", "asked_at", "written_at", "record_at", "defined_at"}
    for p in files:  # only the place columns: a folder named in free text (a map, a scope) is no place
        if os.path.exists(p):
            rows = open(p, encoding="utf-8", errors="replace").read().split(chr(10))
            head = rows[0].split(chr(9)) if rows else []
            ks = [k for k, h in enumerate(head) if h in cols]
            for ln in rows[1:]:
                f = ln.split(chr(9))
                for k in ks:
                    if k < len(f):
                        for part in f[k].split(" ; "):
                            if not part.startswith(("read:", "cite:")):
                                for m in RETURN_DIR.finditer(part):
                                    named[(m.group(1), m.group(2))].add(os.path.relpath(p, HERE))
    return {k: v for k, v in named.items()
            if not os.path.isdir(os.path.join(docs, "grothendieck_archive_transcription_20261110", k[0], k[1]))}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    gone = missing_folders()
    if gone and "--force" not in sys.argv:
        for (root, d), where in sorted(gone.items()):
            print("MISSING %s/%s, named in %s" % (root, d, ", ".join(sorted(where)[:6])))
        sys.exit("NOT STARTED: return folders the index names are gone. Second passes: python -I -B refresh_pages.py; "
                 "research returns: python -I -B repoint_retired.py <old> <new> [--old-copy <dir>] --apply")
    label = re.sub(r"[^A-Za-z0-9_-]", "_", args[0])
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bk = os.path.join(HERE, "master_backups", "before_%s_%s" % (label, stamp))
    os.makedirs(bk)
    for n in os.listdir(HERE):
        if n.endswith((".tsv", ".jsonl")):
            shutil.copy2(os.path.join(HERE, n), bk)
    before = per_run(os.path.join(bk, "ENTRIES.tsv"))
    print("backup:", os.path.relpath(bk, HERE))

    if "--skip-mech" not in sys.argv:
        for sub_ in ("mech", "mech_xrun"):  # regenerated whole: no stale run folder survives
            if os.path.isdir(os.path.join(HERE, "staging", sub_)):
                shutil.rmtree(os.path.join(HERE, "staging", sub_))
        r = run([os.path.join(HERE, "mech_index.py")])
        open(os.path.join(bk, "mech_index_stdout.txt"), "w", encoding="utf-8").write(r.stdout)
        print(r.stdout.strip().splitlines()[-1])
    mech = sorted(os.listdir(os.path.join(HERE, "staging", "mech")))
    bad = [m for m in mech if run([os.path.join(HERE, "check_index.py"), os.path.join("staging", "mech", m), "--quiet"],
                                  check=False).returncode != 0]
    if bad:
        sys.exit("FAILED: staging/mech folders that do not validate (master untouched): %s" % bad)

    # strip the mechanical rows
    keep_eids = set()
    for name in ("ENTRIES.tsv", "CHECKS.tsv", "TODO.tsv", "LINKS.tsv"):  # LINKS: mech_index's proof citations (26 Nov)
        head, body = rows_of(os.path.join(HERE, name))
        col = head.split("\t").index("recorded_by")
        kept = [ln for ln in body if not ln.split("\t")[col].strip().endswith(MECH_BY)] if body else []
        with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(head + "\n" + "".join(ln + "\n" for ln in kept))
        if name == "ENTRIES.tsv":
            keep_eids = {ln.split("\t", 1)[0] for ln in kept}
        print("stripped %s: %d -> %d rows" % (name, len(body), len(kept)))
    tp = os.path.join(HERE, "TEXT.jsonl")
    tl = [ln for ln in open(tp, encoding="utf-8") if ln.strip()]
    tk = [ln for ln in tl if json.loads(ln)["eid"] in keep_eids]
    with open(tp, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(tk)
    print("stripped TEXT.jsonl: %d -> %d rows" % (len(tl), len(tk)))

    def merge(folder):
        r = run([os.path.join(HERE, "merge_index.py"), folder, "--no-backup", "--no-final-check"], check=False)
        out = r.stdout.strip().splitlines()
        if r.returncode != 0 and "file not found" in r.stdout:
            # another session may be rewriting files the slice points to (26 Nov 2026: build_text_of_record.py rewrote the
            # archive pages during rebuild 32): wait and try once more
            time.sleep(60)
            r = run([os.path.join(HERE, "merge_index.py"), folder, "--no-backup", "--no-final-check"], check=False)
            out = r.stdout.strip().splitlines()
        if r.returncode != 0 or any(x.startswith("CONFLICT") for x in out) or "conflicts 0" not in r.stdout:
            print("MERGE PROBLEM", folder)
            print("\n".join(out[-12:]))
            return False
        return True

    ok = all([merge(os.path.join("staging", "mech", m)) for m in mech])
    mech_ok = ok
    # a run's check rows on other runs' statements, once every run's entries are back (26 Nov 2026, after rebuild 37)
    xr = os.path.join(HERE, "staging", "mech_xrun")
    if os.path.isdir(xr):
        ok = all([merge(os.path.join("staging", "mech_xrun", m)) for m in sorted(os.listdir(xr))]) and ok
    order = []
    for ln in rows_of(os.path.join(HERE, "MERGE_LOG.tsv"))[1]:
        f = ln.split("\t")[1].replace("\\", "/")
        if re.match(r"staging/main[^/]*$", f) and f not in order:
            order.append(f)
    rest = sorted((d for d in os.listdir(os.path.join(HERE, "staging")) if d.startswith("main")
                   and "staging/" + d not in order), key=lambda d: os.path.getmtime(os.path.join(HERE, "staging", d)))
    order += ["staging/" + d for d in rest]
    order = [f for f in order if os.path.isdir(os.path.join(HERE, f))]
    ok = all([merge(f) for f in order]) and ok
    mi = os.path.join(HERE, "staging", "mech_intake")
    if os.path.isdir(mi):
        shutil.rmtree(mi)
    print(run([os.path.join(HERE, "attach_intake_checks.py")]).stdout.strip())
    ok = all([merge(os.path.join("staging", "mech_intake", m)) for m in sorted(os.listdir(mi))]) and ok if os.path.isdir(mi) else ok
    # the statement-by-statement verdict tables of the 11-13 Nov reviews (26 Nov 2026)
    mr = os.path.join(HERE, "staging", "mech_review")
    if os.path.isdir(mr):
        shutil.rmtree(mr)
    print(run([os.path.join(HERE, "attach_review_checks.py")]).stdout.strip().splitlines()[-1])
    ok = all([merge(os.path.join("staging", "mech_review", m)) for m in sorted(os.listdir(mr))]) and ok if os.path.isdir(mr) else ok

    r = run([os.path.join(HERE, "check_index.py"), ".", "--quiet"], check=False)
    print("master:", " | ".join(r.stdout.strip().splitlines()[-2:]))
    run([os.path.join(HERE, "surveys.py")], check=False)
    hits = 0
    for n in sorted(os.listdir(HERE)) + [os.path.join("surveys", s) for s in os.listdir(os.path.join(HERE, "surveys"))]:
        p = os.path.join(HERE, n)
        if os.path.isfile(p) and n.endswith((".tsv", ".jsonl", ".md")):
            hits += sum(1 for ln in open(p, encoding="utf-8", errors="replace") if FILTER.search(ln))
    print("index lines matching the 67c name filter:", hits)
    after = per_run(os.path.join(HERE, "ENTRIES.tsv"))
    ch = sorted(((k, before.get(k, 0), after.get(k, 0)) for k in set(before) | set(after) if before.get(k, 0) != after.get(k, 0)),
                key=lambda x: -abs(x[2] - x[1]))
    print("runs whose entries changed (run before after):", "; ".join("%s %d %d" % c for c in ch[:60]) or "none")
    # 26 Nov 2026: an eid must keep its meaning. Report the eids that left the index, and those whose statement text changed
    # beyond a relabelled copy (labels and spacing aside, similarity under 0.6): rebuild 28 moved SPLIT_ZERO_AFTER_FGJM's
    # thm:main@main from paper 1's theorem to paper 4's copy without any error
    def texts(p):
        out_ = {}
        for ln in open(p, encoding="utf-8"):
            if ln.strip():
                d = json.loads(ln)
                out_[d["eid"]] = " ".join(re.sub(r"\\label\{[^}]*\}", "", d["text"]).split())
        return out_
    t0, t1 = texts(os.path.join(bk, "TEXT.jsonl")), texts(os.path.join(HERE, "TEXT.jsonl"))
    gone = sorted(set(t0) - set(t1))
    diff = [e for e in set(t0) & set(t1) if t0[e] != t1[e]]
    # the same beginning (the first 200 characters) is the same statement with another end line (a range tightened to
    # end before its proof, 26 Nov); otherwise a similarity under 0.6 is a change of statement
    same_start = lambda e: t0[e][:min(200, len(t0[e]), len(t1[e]))] == t1[e][:min(200, len(t0[e]), len(t1[e]))]
    ranged = sorted(e for e in diff if same_start(e))
    moved = sorted(e for e in diff if not same_start(e)
                   and difflib.SequenceMatcher(None, t0[e][:3000], t1[e][:3000], autojunk=False).ratio() < 0.6)
    # 26 Nov 2026 (rebuild 45): a statement that moves from the run's register row (a .csv or .tsv line) to the TeX
    # statement of the same id (an example titled 'Refuted', newly read) is the same statement at a sharper place, not a
    # change of meaning: reported apart, and it does not make the rebuild's result a problem
    def place_of(p):
        csv.field_size_limit(10 ** 9)
        out_ = {}
        for r_ in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
            out_[r_["eid"]] = r_["statement_at"].rsplit(":", 1)[0].lower()
        return out_
    p0, p1 = place_of(os.path.join(bk, "ENTRIES.tsv")), place_of(os.path.join(HERE, "ENTRIES.tsv"))
    to_tex = sorted(e for e in moved if p0.get(e, "").endswith((".csv", ".tsv")) and p1.get(e, "").endswith(".tex"))
    moved = [e for e in moved if e not in to_tex]
    # 26 Nov 2026 (rebuild 48): an archive page of the text of record that the second pass re-transcribed has a new text at
    # the same place (cote 148 scans 018, 020, 023, 027): the eid is the page, so this is no change of meaning; reported apart
    retrans = sorted(e for e in moved if "/text_of_record/pages/" in p1.get(e, "") and p0.get(e, "") == p1.get(e, ""))
    moved = [e for e in moved if e not in retrans]
    with open(os.path.join(bk, "EID_CHANGES.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("eid\tchange\n" + "".join("%s\tleft the index\n" % e for e in gone) +
                "".join("%s\tstatement text changed (similarity < 0.6)\n" % e for e in moved) +
                "".join("%s\tregister row -> TeX statement of the same id\n" % e for e in to_tex) +
                "".join("%s\tarchive page: same file, new text (re-transcribed, or the statement narrowed to its lines)\n" % e
                        for e in retrans) +
                "".join("%s\tsame beginning, other end line\n" % e for e in ranged))
    print("archive pages re-transcribed: %d" % len(retrans))
    print("eids that left the index: %d; eids whose statement text changed: %d; register rows now at their TeX statement: "
          "%d; ranges changed (same beginning): %d (list: %s)" % (len(gone), len(moved), len(to_tex), len(ranged),
                                                                 os.path.relpath(os.path.join(bk, "EID_CHANGES.tsv"), HERE)))
    ok = ok and not gone and not moved
    # 26 Nov 2026 (rebuild 37 lost 705 entries when three runs' folders failed to merge): if an eid left the index or a
    # run's extractor folder did not merge, the master goes back to this rebuild's backup and the rebuild says so
    if (gone and "--allow-leaving" not in sys.argv) or not mech_ok:  # --allow-leaving: an intended removal (copies)
        for n_ in os.listdir(bk):
            if n_.endswith((".tsv", ".jsonl")) and n_ != "EID_CHANGES.tsv":
                shutil.copy2(os.path.join(bk, n_), os.path.join(HERE, n_))
        print("RESTORED: the master is back to %s (eids that left: %d; extractor folders merged: %s)"
              % (os.path.relpath(bk, HERE), len(gone), mech_ok))
    print("slices merged in order:", " ".join(order))
    print("ALL MERGES CLEAN" if ok and r.returncode == 0 and hits == 0 else "PROBLEMS: see above")


if __name__ == "__main__":
    main()
