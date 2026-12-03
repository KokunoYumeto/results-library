"""Attach the statement-by-statement verdict tables of the 11-13 Nov reviews (Longue Marche and Derivateurs returns, which
predate the check-event files) to index entries, by EXACT run id (main 329fb1e6, Claude Opus 5.5 at effort max, 26 Nov
2026). Each review is listed with its run, reviewer and date from its own header (and the intake ledger for agent ids).
A table row '| ID | ... |' whose verdict column (headed Verdict or Outcome) begins with:
  correct / ok / confirmed  -> targeted-proof-check (the reviews say every proof was read and its steps rederived)
  wrong / false             -> refuted
  known                     -> other ("known: ...")
  unproved / open           -> no row (the review read an open statement; nothing was checked)
  sound / first half sound  -> targeted-proof-check (the anabelian intake of 14 Nov: it followed the proof)
  anything else             -> other (the verdict quoted: 'statement level', 'certificate', ...)
Writes staging/mech_review/<run>/CHECKS.tsv. Rows matching the 67c name filter are not used."""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
DOCS = r"~/Documents"
HERE = os.path.dirname(os.path.abspath(__file__))
BY = "Claude Opus 5.5 at effort max, agent main session 329fb1e6 (attach_review_checks.py)"
FILTER = re.compile(r"(?i)\btang(?![a-z])")
LM = "longue_marche_pro_pilot_20261104/pro_reviews_max_20261112/"
DR, DR0 = "derivateurs_companion_20261109/pro_reviews_max_20261112/", "derivateurs_companion_20261109/pro_reviews_20261110/"
REVIEWS = [
    (LM + "LM3_REVIEW_OPUS/REVIEW.md", "LM3_TEICHMULLER_TOWER", "Claude Opus 5.5 at effort max, agent a4e7fde3 (review)",
     "2026-11-12"),
    (LM + "LM3b_REVIEW_OPUS/REVIEW.md", "LM3b_TEICHMULLER_PUSH", "Claude Opus 5.5 at effort max, agent aac97df3 (review)",
     "2026-11-12"),
    (LM + "LM1_RERUN_REVIEW_OPUS/REVIEW.md", "LM1_GROUP_SCHEMES_rerun_20261112",
     "Claude Opus 5.5 at effort max, agent a9f76900 (review)", "2026-11-12"),
    (LM + "LM7/REVIEW_author.md", "LM7_FERMAT_TOWER", "Claude Fable 5.2 at effort max (review by the Longue Marche "
     "expert's successor)", "2026-11-13"),
    (DR + "PRETOT_REVIEW_OPUS/REVIEW.md", "PRETOT", "Claude Opus 5.5 at effort max (review, no sub-agents)", "2026-11-12"),
    (DR + "TOTEX_REVIEW_OPUS/REVIEW.md", "TOTEX", "Claude Opus 5.5 at effort max, agent a4b52ab1 (review, no sub-agents)",
     "2026-11-12"),
    (DR0 + "5_STRATA/REVIEW_author.md", "STRATA", "Claude Fable 5.2 at the session's default effort, agent a013997e "
     "(review by the prompt's author)", "2026-11-11"),
    (DR + "DERIVATEURS_EXPERT/REVIEW_MAIN_PROOFS_TOTEX2.md", "TOTEX2", "Claude Fable 5.2 at effort max (referee reading by "
     "the Derivateurs field expert)", "2026-11-13"),
    # 27 Nov 2026: the reviewer named with its effort, from the agent's own transcript (subagents/agent-a7b3c0a70067aaf7e.jsonl
    # of session 4656fb33: model claude-fable-5-2, "effort": "medium" on each of its 125 turns; its meta.json names none)
    (DR0 + "1_CATHOT/REVIEW.md", "CATHOT", "Claude Fable 5.2 at effort medium, agent a7b3c0a7 (review of the CATHOT return)",
     "2026-11-10"),
    # 26 Nov 2026: the intake of ANABELIAN_149_PUSH's final, verdict tables of its section 1 (sound / statement level /
    # certificate, in the intake's own words)
    ("pro_intake_20261114/INTAKE_ANABELIAN_149_FINAL_20261114.md", "ANABELIAN_149_PUSH", "Claude Fable 5.2 at effort high (intake of the final; sub-agent of the main session)", "2026-11-14"),
]
HEAD = ["eid", "date", "who", "type", "scope", "found", "record_at", "recorded_by"]
ROW = re.compile(r"^\|\s*([A-Z][A-Za-z0-9]*(?:[.-][A-Za-z0-9]+)+[a-z]?)\s*\|")


def split_row(ln):
    """The cells of a markdown table row; a '|' inside `code` or $math$ does not end a cell (26 Nov 2026)."""
    out, cur, code, math = [], [], False, False
    for ch in ln.strip().strip("|"):
        if ch == "`" and not math:
            code = not code
        elif ch == "$" and not code:
            math = not math
        if ch == "|" and not code and not math:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur).strip())
    return out


def rubric(v):
    w = v.replace("*", "").strip().lower()
    if w.startswith(("sound", "first half sound")):
        return "targeted-proof-check"  # the anabelian intake: 'sound' = it followed the proof and found no error
    if w.startswith(("correct", "ok", "confirmed")) or w in ("proved", "proved."):
        return "targeted-proof-check"  # 'proved' unqualified is the STRATA reviewer's word for a proof that holds
    if w.startswith(("wrong", "false")):
        return "refuted"
    if w.startswith(("unproved", "open")):
        return None
    return "other"


rid = {}
for e in csv.DictReader(open(os.path.join(HERE, "ENTRIES.tsv"), encoding="utf-8"), delimiter="\t"):
    for r in e["run_ids"].split(" ; "):
        if r.strip():
            rid[r.strip()] = e["eid"]
tot = {"reviews": 0, "rows": 0, "attached": 0, "not in the index": 0, "open rows": 0,
       "rows with more cells than their header (a | inside a cell): not read": 0}
for path, run, who, date in REVIEWS:
    p = os.path.join(DOCS, path)
    if not os.path.exists(p):
        continue
    lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
    vcol = rcol = None
    hlen = 0
    out = []
    for n, ln in enumerate(lines, 1):
        cells = split_row(ln)
        if ln.startswith("|") and cells and cells[0].lower() in ("id", "statement", "row", "item"):
            low = [c.lower() for c in cells]
            vcol = next((i for i, c in enumerate(low) if c in ("verdict", "outcome")), None)
            rcol = next((i for i, c in enumerate(low) if c in ("reason", "basis", "checked", "what i read")), None)
            hlen = len(cells)
            continue
        m = ROW.match(ln)
        if not m or vcol is None or len(cells) <= vcol or FILTER.search(ln):
            continue
        tot["rows"] += 1
        if len(cells) > hlen:
            tot["rows with more cells than their header (a | inside a cell): not read"] += 1
            continue
        typ = rubric(cells[vcol])
        if typ is None:
            tot["open rows"] += 1
            continue
        eid = rid.get("%s:%s" % (run, m.group(1)))
        if not eid:
            tot["not in the index"] += 1
            continue
        reason = cells[rcol] if rcol is not None and rcol < len(cells) else ""
        found = " ".join((cells[vcol] + (": " + reason if reason else "")).replace("**", "").split())
        found = found if len(found) <= 400 else found[:400].rsplit(" ", 1)[0] + " ..."
        out.append([eid, date, who, typ, ("" if typ != "other" else cells[vcol].replace("*", "")[:40] + ": ") + "the review's row " + m.group(1),
                    found, "%s:%d" % (path, n), BY])
    if out:
        od = os.path.join(HERE, "staging", "mech_review", run)
        os.makedirs(od, exist_ok=True)
        with open(os.path.join(od, "CHECKS.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\t".join(HEAD) + "\n")
            for o in out:
                f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in o) + "\n")
        tot["reviews"] += 1
        tot["attached"] += len(out)
    print("%-36s %4d rows attached" % (run, len(out)))
print(tot)
