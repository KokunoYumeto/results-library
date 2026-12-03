"""Attach the intakes' own check events to index entries, by EXACT id only (main 329fb1e6, Claude Opus 5.5 at effort
max, 25 Nov 2026). Source: field_experts/intake_*/intakes/*/INTAKE_<RUN>_<date>[_part]_CHECK_EVENTS.tsv. An id written
'RUN:ID' is used as is; a bare ID gets the run of the file name. A row whose id matches no entry's run_ids is left
out (counted). Writes staging/mech_intake/<file>/CHECKS.tsv, one folder per events file.

26 Nov 2026, second change: also the check-event files whose names do not follow INTAKE_<RUN>_<date> (referee passes,
general intakes, the conference and map checks of 24-25 Nov, the intake folders' own CHECK_EVENTS.tsv), under the
intake, report and register folders. Their ids must name the run themselves ('RUN:ID' or 'RUN ID'); a bare id there
is not guessed. Not read: copies of runs' own events (the overnight intake's text extracts, the GRH deposit folder) and
work copies. A check that two files record alike (same entry, date, checker, type and outcome) is attached once."""
import csv
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
DOCS = r"~/Documents"
HERE = os.path.dirname(os.path.abspath(__file__))
BY = "Claude Opus 5.5 at effort max, agent main session 329fb1e6 (attach_intake_checks.py)"
FILE = re.compile(r"^INTAKE_(.+?)_(20\d{6})")
sys.path.insert(0, HERE)
from intake_staging import canon_pro  # noqa: E402  27 Nov 2026: the Pro-mode model under its exact name in who cells
HEAD = ["eid", "date", "who", "type", "scope", "found", "record_at", "recorded_by"]
RUB = [("targeted proof check", "targeted-proof-check"), ("targeted-proof-check", "targeted-proof-check"),
       ("independent re-proof", "independent-re-proof"), ("independent-re-proof", "independent-re-proof"),
       ("computation or formal", "computation-or-formal-certificate"), ("computation-or-formal", "computation-or-formal-certificate"),
       ("used and rechecked", "used-and-rechecked"), ("used-and-rechecked", "used-and-rechecked"),
       ("carried", "carried-without-fault"), ("refuted", "refuted")]
# the files without a run in their name write the rubric more freely ('computation', 'independent derivation',
# 'targeted proof check: E.176 re-derived', 'INDEPENDENT_REPROOF'); these readings apply to them only
RUB_MISC = RUB + [("independent", "independent-re-proof"), ("computation", "computation-or-formal-certificate"),
                  ("targeted", "targeted-proof-check"), ("re-derivation", "independent-re-proof")]

rid = {}
with open(os.path.join(HERE, "ENTRIES.tsv"), encoding="utf-8") as f:
    for e in csv.DictReader(f, delimiter="\t"):
        for r in e["run_ids"].split(" ; "):
            if r.strip():
                rid[r.strip()] = e["eid"]
RUNS = {k.split(":")[0] for k in rid}
tot = {"files": 0, "rows": 0, "attached": 0, "rows withheld by the 67c filter": 0, "recorded twice, attached once": 0}
# 26 Nov 2026: the intakes also live in the sweep-3 register, the intake pile of 24 Nov (new re-checks, not copies) and the
# GRH deposit folder; each source gets its own staging folders, and nothing under a 67c path is read
SOURCES = [("fe", glob.glob(os.path.join(DOCS, "field_experts", "intake_*", "intakes", "*", "INTAKE_*CHECK_EVENTS*.tsv"))),
           ("sw3", glob.glob(os.path.join(DOCS, "results_register", "horizontal", "sweep3", "*", "INTAKE_*CHECK_EVENTS*.tsv"))),
           ("pile", glob.glob(os.path.join(DOCS, "reports_20261124", "INTAKE_PILE_20261124", "**", "INTAKE_*CHECK_EVENTS*.tsv"),
                              recursive=True)),
           ("grh", glob.glob(os.path.join(DOCS, "reports_20261120", "github_grh", "**", "INTAKE_*CHECK_EVENTS*.tsv"),
                             recursive=True))]
FILTER = re.compile(r"(?i)\btang(?![a-z])")
WORK = [(tag, p, FILE.match(os.path.basename(p))) for tag, ps in SOURCES for p in sorted(ps)
        if "67c" not in p.replace("\\", "/").lower()]
WORK = [(tag, p, m.group(1), m.group(2)) for tag, p, m in WORK if m]
seen_files = {os.path.normpath(p) for _, p, _, _ in WORK}
SKIP = re.compile(r"(?i)(/_work/|_work\.tsv$|/overnight_intake/|/github_grh/|67c)")
misc = set()
for top in ("pro_intake_2026*", "recent_results_2026*", "reports_2026*", "results_register", "field_experts",
            "claude_math_notes"):
    for d in glob.glob(os.path.join(DOCS, top)):
        for depth in ("*", "*/*", "*/*/*", "*/*/*/*", "*/*/*/*/*"):
            for p in glob.glob(os.path.join(d, depth)):
                rel = os.path.relpath(p, DOCS).replace("\\", "/")
                if (re.search(r"(?i)check_events.*\.tsv$", os.path.basename(p)) and not SKIP.search("/" + rel)
                        and os.path.normpath(p) not in seen_files):
                    misc.add(os.path.normpath(p))
WORK += [("misc", p, None, None) for p in sorted(misc)]
# 26 Nov 2026: the Pro intake runs filed with the research returns (INTAKE_A: five anabelian and section registers,
# GPT-6 Astra, ChatGPT Pro mode), newest folder of each only. From these files only the intake's own rows are read: its
# checker is a GPT model, and the row is neither a copy of a run's own event (where under intake_source/, outcome
# 'EARLIER ORIGINAL-RUN EVENT') nor of an earlier intake (where under *_earlier* or *_updates_*); those copies are attached
# from their originals
RR = os.path.join(DOCS, "grothendieck_archive_transcription_20261110", "research_returns")
_newest = {}
for _d in glob.glob(os.path.join(RR, "INTAKE_*_unzipped")):
    _m = re.match(r"^(INTAKE_[A-Z0-9]+)_(?:checkpoint_\d+|final)_(\d{8}T\d{4}Z)_unzipped$", os.path.basename(_d))
    if _m and (_m.group(1) not in _newest or _m.group(2) > _newest[_m.group(1)][0]):
        _newest[_m.group(1)] = (_m.group(2), _d)
OWN_ONLY = {os.path.normpath(p) for _, d in _newest.values()
            for p in glob.glob(os.path.join(d, "CHECK_EVENTS.tsv")) + glob.glob(os.path.join(d, "*", "CHECK_EVENTS.tsv"))}
WORK += [("intake_run", p, None, None) for p in sorted(OWN_ONLY)]
COPY = re.compile(r"(?i)^intake_source/|_earlier|_updates_")


def keys(cell, run):
    """The run ids a check row names. With a file run: the first token, split at ';' and ',', bare ids taking the file's
    run (the original reading). Without: only ids that name their run, 'RUN:ID' or 'RUN ID', anywhere in the cell."""
    if run is not None:
        out = []
        for tok in re.split(r"[;,]", cell.strip().split(" ")[0]):
            tok = tok.strip()
            if tok:
                out.append(tok if ":" in tok and tok.split(":")[0].isupper() else "%s:%s" % (run, tok))
        return out
    toks = [t.strip(".:") for t in re.split(r"[\s;,()\[\]]+", cell) if t.strip(".:")]
    out = []
    for i, t in enumerate(toks):
        if ":" in t and t.split(":")[0] in RUNS:
            out.append(t)
        elif t in RUNS and i + 1 < len(toks) and ":" not in toks[i + 1]:
            out.append("%s:%s" % (t, toks[i + 1]))
    return out


seen = set()
for tag, path, run, stamp in WORK:
    rel = os.path.relpath(path, DOCS).replace("\\", "/")
    with open(path, encoding="utf-8", errors="replace") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    if not rows:
        continue
    h = [x.strip().lower() for x in rows[0]]
    col = lambda *names: next((h.index(n) for n in names if n in h), None)
    ci, cd, ct, co = (col("statement_id", "statement id", "id", "statement"), col("date", "date_utc"),
                      col("type", "check_type", "how"), col("outcome", "result", "found", "verdict"))
    cw = next((i for i, x in enumerate(h) if x.startswith("who")), None)
    if ci is None:
        if run is None:
            continue
        ci = 0
    rub = RUB if run is not None else RUB_MISC
    out = []
    for n, r in enumerate(rows[1:], 2):
        tot["rows"] += 1
        if FILTER.search("\t".join(r)):  # read through the 67c name filter: such a row is not used at all
            tot["rows withheld by the 67c filter"] += 1
            continue
        if len(r) <= ci:
            continue
        if os.path.normpath(path) in OWN_ONLY:  # a Pro intake run's file: its own rows only (above)
            cwh = col("where")
            wcell = r[cwh] if cwh is not None and cwh < len(r) else ""
            ocell = r[co] if co is not None and co < len(r) else ""
            if (not (r[cw] if cw is not None and cw < len(r) else "").startswith("GPT-") or COPY.search(wcell.strip())
                    or ocell.strip().upper().startswith("EARLIER ORIGINAL-RUN EVENT")):
                tot["intake-run rows that copy earlier events: not read"] = tot.get(
                    "intake-run rows that copy earlier events: not read", 0) + 1
                continue
        for key in dict.fromkeys(keys(r[ci], run)):
            eid = rid.get(key)
            if not eid:
                continue
            t = (r[ct] if ct is not None and ct < len(r) else "").strip().lower()
            typ = next((v for k, v in rub if t.startswith(k)), "other")
            dm = re.search(r"20\d\d-\d\d-\d\d", r[cd] if cd is not None and cd < len(r) else "")
            date = dm.group(0) if dm else (stamp[:4] + "-" + stamp[4:6] + "-" + stamp[6:8] if stamp else "")
            if not date:
                continue
            who = canon_pro((r[cw] if cw is not None and cw < len(r) else "the intake")[:140])
            found = " ".join(((r[co] if co is not None and co < len(r) else "") or "-").split())[:400].rsplit(" ", 1)[0]
            k = (eid, date, " ".join(who.lower().split())[:60], typ, " ".join(found.lower().split())[:160])
            if k in seen:
                tot["recorded twice, attached once"] += 1
                continue
            seen.add(k)
            out.append([eid, date, who, typ, ("" if typ != "other" else t[:40] + ": ") + "the intake's check row " + r[ci][:80],
                        found or "-", "%s:%d" % (rel, n), BY])
    if out:
        name = os.path.basename(path)[:-4] if run is not None else re.sub(r"[^A-Za-z0-9_.+-]", "~", rel[:-4])
        od = os.path.join(HERE, "staging", "mech_intake", tag + "__" + name)
        os.makedirs(od, exist_ok=True)
        with open(os.path.join(od, "CHECKS.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\t".join(HEAD) + "\n")
            for o in out:
                o = [("(text withheld: it matches the 67c name filter)" if h in ("who", "scope", "found")
                      and re.search(r"(?i)\btang(?![a-z])", str(x)) else x) for h, x in zip(HEAD, o)]
                f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in o) + "\n")
        tot["files"] += 1
        tot["attached"] += len(out)
        if run is None:
            print("%s %-96s %4d" % ("misc" if tag == "misc" else tag, rel, len(out)))
print(tot)
