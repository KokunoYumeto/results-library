"""Check a staging folder (or the master tables) of the results index against the standard in README.md.

usage: python -I -B ~/Documents/results_index/check_index.py FOLDER [--quiet]
  FOLDER: staging/<agent id> (relative to results_index/) or an absolute path; "." checks the master tables.
Exit code 0 when there are no errors. Warnings do not fail. Written by main 329fb1e6 (Claude Opus 5.5 at effort max).
"""
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
DOCS = r"~/Documents"
HERE = os.path.dirname(os.path.abspath(__file__))
HEADERS = {
    "QUESTIONS.tsv": ["qid", "question", "parent", "objects", "asked_at", "recorded_by", "date"],
    "OBJECTS.tsv": ["oid", "name", "also_written_as", "defined_at", "recorded_by", "date"],
    "ENTRIES.tsv": ["eid", "kind", "statement_at", "also_at", "run_ids", "proof_at", "questions", "objects", "provenance",
                    "recorded_by", "date"],
    "LINKS.tsv": ["a", "kind", "b", "via", "map", "written_at", "recorded_by", "date"],
    "CHECKS.tsv": ["eid", "date", "who", "type", "scope", "found", "record_at", "recorded_by"],
    "TODO.tsv": ["action", "target", "owner", "why", "recorded_by", "date"],
}
ENTRY_KINDS = {"theorem", "proposition", "lemma", "corollary", "computation", "counterexample", "construction",
               "conjecture", "claim"}
LINK_KINDS = {"rests_on", "conditional_on", "same", "special_case_of", "generalizes", "sharpens", "settles",
              "partly_settles", "refutes", "reduces_to"}
CHECK_TYPES = {"targeted-proof-check", "independent-re-proof", "computation-or-formal-certificate", "used-and-rechecked",
               "carried-without-fault", "refuted", "other"}
QID = re.compile(r"^Q:[a-z0-9][a-z0-9.\-]*$")
OID = re.compile(r"^O:[a-z0-9][a-z0-9.\-]*$")
EID = re.compile(r"^E:[^\s:]+:\S+$")
DATE = re.compile(r"^20\d\d-\d\d-\d\d$")
PLACE = re.compile(r"^(?P<path>[^:]+?\.[A-Za-z0-9]+):(?P<a>\d+)(?:-(?P<b>\d+))?$")
SEP = " ; "
_lines = {}


def nlines(path):
    if path not in _lines:
        try:
            with open(os.path.join(DOCS, path), "rb") as f:
                _lines[path] = f.read().count(b"\n") + 1
        except OSError:
            _lines[path] = None
    return _lines[path]


_deferred = []


def check_place(p, errs, where, final=False):
    m = PLACE.match(p.strip())
    if not m:
        errs.append("%s: not a place (path:first-last): %r" % (where, p[:120]))
        return
    path = m.group("path").replace("\\", "/")
    if path.startswith(("C:/", "c:/")):
        errs.append("%s: give the path relative to ~/Documents: %r" % (where, path[:120]))
        return
    n = nlines(path)
    a, b = int(m.group("a")), int(m.group("b") or m.group("a"))
    if (n is None or not (1 <= a <= b <= n)) and not final:
        _deferred.append((p, errs, where, path))
        return
    if n is None:
        errs.append("%s: file not found: %s" % (where, path[:160]))
        return
    if not (1 <= a <= b <= n):
        errs.append("%s: lines %d-%d outside the file (%d lines): %s" % (where, a, b, n, path[-100:]))


def recheck_deferred():
    """Files that another session rewrites in place (the archive's text_of_record pages, rewritten by the second-pass
    loop every 10 minutes; 843 statements and 112 questions point into them) can be missing or short for a moment: on
    26 Nov 2026 a check during such a rewrite reported 862 errors that a second run did not. So a place whose file is
    missing or too short is read again once, after a pause, before it counts as an error."""
    if not _deferred:
        return
    time.sleep(5)
    for _, _, _, path in _deferred:
        _lines.pop(path, None)
    for p, errs, where, _ in _deferred:
        check_place(p, errs, where, final=True)
    del _deferred[:]


def cells(v):
    return [x.strip() for x in v.split(SEP) if x.strip()] if v.strip() else []


def read(folder, name):
    p = os.path.join(folder, name)
    if not os.path.exists(p):
        return None, []
    with open(p, encoding="utf-8") as f:
        raw = f.read().split("\n")
    rows = [r for r in raw if r.strip()]
    return (rows[0].split("\t") if rows else []), [(i + 2, r.split("\t")) for i, r in enumerate(rows[1:])]


def known_ids(folders):
    ids = set()
    for fo in folders:
        for name, key in (("QUESTIONS.tsv", 0), ("OBJECTS.tsv", 0), ("ENTRIES.tsv", 0)):
            h, rows = read(fo, name)
            ids.update(r[key] for _, r in rows if r)
    return ids


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    folder = args[0] if os.path.isabs(args[0]) else os.path.join(HERE, args[0])
    errs, warns = [], []
    stage_root = os.path.join(HERE, "staging")
    others = [HERE] + ([os.path.join(stage_root, d) for d in os.listdir(stage_root)] if os.path.isdir(stage_root) else [])
    ids = known_ids(set(others + [folder]))
    seen = {}
    counts = {}
    for name, head in HEADERS.items():
        h, rows = read(folder, name)
        if h is None:
            continue
        counts[name] = len(rows)
        if h != head:
            errs.append("%s: header must be exactly: %s" % (name, "\t".join(head)))
            continue
        for ln, r in rows:
            w = "%s:%d" % (name, ln)
            if len(r) != len(head):
                errs.append("%s: %d cells, need %d (a tab inside a cell?)" % (w, len(r), len(head)))
                continue
            d = dict(zip(head, r))
            if "recorded_by" in d and not ("effort" in d["recorded_by"] and "agent" in d["recorded_by"]):
                errs.append("%s: recorded_by must read '<model> at effort <e>, agent <id>'" % w)
            if "date" in d and not DATE.match(d["date"]):
                errs.append("%s: date must be YYYY-MM-DD" % w)
            if name == "QUESTIONS.tsv":
                if not QID.match(d["qid"]):
                    errs.append("%s: bad qid %r" % (w, d["qid"]))
                if d["parent"] and d["parent"] not in ids:
                    warns.append("%s: parent %s not defined anywhere yet" % (w, d["parent"]))
                for o in cells(d["objects"]):
                    if o not in ids:
                        errs.append("%s: object %s not defined in any OBJECTS.tsv" % (w, o))
                for p in cells(d["asked_at"]):
                    check_place(p, errs, w)
            elif name == "OBJECTS.tsv":
                if not OID.match(d["oid"]):
                    errs.append("%s: bad oid %r" % (w, d["oid"]))
                if d["defined_at"] and PLACE.match(d["defined_at"]):
                    check_place(d["defined_at"], errs, w)
            elif name == "ENTRIES.tsv":
                if not EID.match(d["eid"]):
                    errs.append("%s: bad eid %r (E:<RUN or source>:<id>)" % (w, d["eid"]))
                if d["kind"] not in ENTRY_KINDS:
                    errs.append("%s: kind %r not in %s" % (w, d["kind"], sorted(ENTRY_KINDS)))
                if not d["statement_at"]:
                    errs.append("%s: statement_at is required" % w)
                cited = d["statement_at"].startswith("cite: ")
                if cited and not re.match(r"^(known|outside): ", d["provenance"]):
                    errs.append("%s: 'cite: ...' in statement_at only for known or outside results" % w)
                for col in ("statement_at", "also_at", "proof_at"):
                    for p in cells(d[col]):
                        if not p.startswith("cite: "):
                            check_place(p, errs, w + " " + col)
                if len(cells(d["statement_at"])) > 1:
                    errs.append("%s: statement_at takes one place; put the others in also_at" % w)
                for q in cells(d["questions"]):
                    if q not in ids:
                        errs.append("%s: question %s not defined in any QUESTIONS.tsv" % (w, q))
                for o in cells(d["objects"]):
                    if o not in ids:
                        errs.append("%s: object %s not defined in any OBJECTS.tsv" % (w, o))
                if not re.match(r"^(ours|known|outside): \S", d["provenance"]):
                    errs.append("%s: provenance must start 'ours: ', 'known: ' or 'outside: '" % w)
            elif name == "LINKS.tsv":
                if d["kind"] not in LINK_KINDS:
                    errs.append("%s: kind %r not in %s" % (w, d["kind"], sorted(LINK_KINDS)))
                for col in ("a", "b"):
                    if d[col] not in ids:
                        errs.append("%s: %s %s is not an entry, question or object defined anywhere" % (w, col, d[col]))
                if d["kind"] == "reduces_to":
                    if not (d["a"].startswith("Q:") and d["b"].startswith("Q:") and d["via"].startswith("E:")):
                        errs.append("%s: reduces_to links two questions, with the proving entry in via" % w)
                if d["via"] and d["via"] not in ids:
                    errs.append("%s: via %s not defined" % (w, d["via"]))
                if d["kind"] in ("same", "special_case_of", "generalizes", "sharpens", "partly_settles") and not d["map"]:
                    errs.append("%s: %s needs the map (what is identified, up to what)" % (w, d["kind"]))
                if d["written_at"].startswith("read:"):
                    if len(d["written_at"]) < 12:
                        errs.append("%s: say what you compared after 'read:'" % w)
                else:
                    check_place(d["written_at"], errs, w + " written_at")
                k = (d["a"], d["kind"], d["b"])
                if k in seen:
                    warns.append("%s: same link already at %s" % (w, seen[k]))
                seen[k] = w
            elif name == "CHECKS.tsv":
                if d["eid"] not in ids:
                    errs.append("%s: entry %s not defined" % (w, d["eid"]))
                if d["type"] not in CHECK_TYPES:
                    errs.append("%s: type %r not in %s" % (w, d["type"], sorted(CHECK_TYPES)))
                if not DATE.match(d["date"]):
                    errs.append("%s: date must be YYYY-MM-DD" % w)
                if not d["scope"] or not d["found"]:
                    errs.append("%s: scope and found are required" % w)
                for p in cells(d["record_at"]):
                    check_place(p, errs, w + " record_at")
                if not d["record_at"]:
                    errs.append("%s: record_at is required (where the check is written down)" % w)
        ids_here = [r[0] for _, r in rows if r]
        if name in ("QUESTIONS.tsv", "OBJECTS.tsv", "ENTRIES.tsv"):
            dup = {x for x in ids_here if ids_here.count(x) > 1}
            for x in sorted(dup):
                errs.append("%s: id %s defined twice" % (name, x))
    recheck_deferred()
    print("checked %s: %s" % (os.path.relpath(folder, HERE), ", ".join("%s %d" % kv for kv in counts.items()) or "no tables"))
    for e in errs[:80]:
        print("ERROR", e)
    if len(errs) > 80:
        print("... and %d more errors" % (len(errs) - 80))
    if "--quiet" not in sys.argv:
        for x in warns[:30]:
            print("warning", x)
    print("%d errors, %d warnings" % (len(errs), len(warns)))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
