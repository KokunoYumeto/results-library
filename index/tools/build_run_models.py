"""RUN_MODELS.tsv: the model (with its effort) of each run whose index entries the extractor could not attribute, because
the run has no CHECK_EVENTS table naming who did the work (the runs before the CHECK_EVENTS rule of 17 Nov 2026, the S6
workbench snapshot, the split-zero corpus). For each such run the model is read from the run's own attribution: the
author line of its paper or the provenance line of its report or README ("AI-produced by GPT-6 Astra (OpenAI, ChatGPT
Pro mode)"); the evidence column gives the file and line. Where a run names no model itself, the row says which record
gives it (HAND below). mech_index.py reads the table when CHECK_EVENTS give no model; fix_run_models.py writes it into the
master's provenance cells. Main 329fb1e6 (Claude Opus 5.5 at effort max), 27 Nov 2026.

usage: python -I -B build_run_models.py
"""
import collections
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
TAB, NL = chr(9), chr(10)
FALLBACK = "model and effort as in the run's CHECK_EVENTS"
PRO = "GPT-6.0 Astra (ChatGPT Pro mode)"  # the exact name (the user; memory short-model-names-glossary)
HAND = {
    # 'ultra' is reasoning effort max with ultra (sub-agent spawning) enabled, and GPT-6 Astra is GPT-6.0 Astra, now that
    # GPT-6.2 Astra at max exists (the user)
    "S6_WORKBENCH": ("Codex: GPT-5.6 Sol to 4 Sep 2026, then GPT-6.0 Astra, both at reasoning effort max with ultra (sub-agent "
                     "spawning) enabled",
                     "s6_workbench_repo_20261112/survey_20261112/FINDINGS.md:43 (sub-agents GPT-5.6 Sol (Ultra) to 4 September, "
                     "GPT-6 Astra from 5 September); canonical_S6_snapshot/workbench_and_manuscript_overview.tex ('Codex "
                     "mathematical reconstruction with ChatGPT Pro review records')"),
    "SPLIT_ZERO_CORPUS": ("GPT-5.4 Pro, GPT-5.5 Pro or GPT-5.6 Pro (ChatGPT Pro mode, reasoning effort max with ultra enabled, "
                          "the setting before 24 Oct 2026; each note's model by its date)",
                          "reports_20261120/split_zero/EXTRACTION_20261121.md:14-18 (the notes were "
                          "written by ChatGPT GPT-5.4 Pro, GPT-5.5 Pro and GPT-5.6 Pro; the idea goes back to the Z1 series, "
                          "memory split-zero-provenance); the corpus files name no model"),
    "LM1_GROUP_SCHEMES": (PRO, "longue_marche_pro_pilot_20261104/answers/LM1_GROUP_SCHEMES/chat_text_copy_2026-11-11T2103Z.md "
                               "(the ChatGPT chat of the Pro prompt PROMPT(20261111-185445).md; RUNBOOK_20261110.md:771, "
                               "'Pro's later work'); the recovered paper names no author; its rerun of 12 Nov names itself "
                               "GPT-6 Astra (OpenAI, ChatGPT Pro mode)"),
    # 27 Nov 2026: the Gemini Z1 series, 5-8 Nov 2025 (the user, memory split-zero-provenance: 'It was a
    # conversation with Gemini 2.5 Pro, which eventually got formalized by Gemini 2.5, DeepThink')
    "GEMINI_Z1": ("Gemini 2.5 Deep Think (Gemini app, Deep Think mode); the user's idea, first with Gemini 2.5 Pro (Gemini app)",
                  "memory split-zero-provenance (the user); knowledge/INDEX.md:55; the files' dates "
                  "5-8 Nov 2025 (Papors/Eigen shizzle/DT/Gemini does science/Z1/)"),
    "ZETA_WORKBENCH": ("Codex: GPT-6.0 Astra at reasoning effort max with ultra (sub-agent spawning) enabled from 5 Sep 2026, "
                       "GPT-5.6 Sol at the same setting before (by date)",
                       "Papors/Chatnotes/Zeta-Function-Foundation/ACTIVE_RESEARCH_DIRECTION.md:204 ('All requested dispatches "
                       "use gpt-6-astra with ultra effort', 8 Sep 2026) and :360 ('Astra6 Ultra'); before 5 Sep by date, as in "
                       "the S6 workbench's survey (FINDINGS.md:43: GPT-5.6 Sol (Ultra) to 4 September)"),
    "ALP_MACHINE_run2003": (PRO,"reports_20261122/overnight_intake/ALP_MACHINE/run2003_cp08/LEDGER.md:4 (the run's own "
                                 "record: 'Model: GPT-6 Astra Pro. Effort setting is not exposed.')"),
    "EXIT_ONE_TYPE": (PRO,"longue_marche_pro_pilot_20261104/answers/EXIT_ONE_TYPE_final_20261113T0013Z_unzipped/EXIT_ONE_TYPE/"
                           "EXIT_ONE_TYPE_paper.tex:55 ('AI-produced research draft: GPT-6 Astra, OpenAI'); a Pro prompt "
                           "(RUNBOOK_20261110.md:1091, the Pro queue of 12 Nov)"),
}
ATT = re.compile(r"(AI-produced[^\n]{0,40}?GPT-6 Astra[^\n]{0,60}|GPT-6 Astra[^\n]{0,12}?(?:\(|\\\\)?OpenAI, ChatGPT Pro mode"
                 r"[^\n]{0,30}|GPT-6 Astra Pro\.[^\n]{0,40})")
runs, dirs = collections.Counter(), collections.defaultdict(collections.Counter)
with open(os.path.join(HERE, "ENTRIES.tsv"), encoding="utf-8") as f:
    h = f.readline().rstrip(NL).split(TAB)
    pi, si = h.index("provenance"), h.index("statement_at")
    for ln in f:
        r = ln.rstrip(NL).split(TAB)
        if len(r) > pi and FALLBACK in r[pi]:
            run = r[0].split(":")[1]
            runs[run] += 1
            parts = r[si].rsplit(":", 1)[0].replace("\\", "/").split("/")
            k = next((i for i, x in enumerate(parts) if x.endswith("_unzipped") or x in ("canonical_S6_snapshot",
                                                                                         "split_zero_corpus")), None)
            dirs[run]["/".join(parts[:k + 1]) if k is not None else "/".join(parts[:3])] += 1


def rank(rel):
    n = rel.lower()
    return (0 if n.endswith(("_paper.tex", "_report.md")) else 1 if os.path.basename(n).startswith("readme") else 2,
            n.count("/"), n)


rows, missing = [], []
for run, n in sorted(runs.items()):
    if run in HAND:
        rows.append((run, HAND[run][0], HAND[run][1], n))
        continue
    base = dirs[run].most_common(1)[0][0]
    full = os.path.join(DOCS, base)
    cands = []
    for dp, dn, fn in os.walk(full):
        dn[:] = [x for x in dn if x not in ("_from_earlier_checkpoints", "history", "checkpoint_history")]
        for name in fn:
            if name.lower().endswith((".md", ".txt", ".tex")):
                cands.append(os.path.relpath(os.path.join(dp, name), full).replace("\\", "/"))
    hit = None
    for rel in sorted(cands, key=rank):
        try:
            with open(os.path.join(full, rel), encoding="utf-8", errors="replace") as g:
                for i, line in enumerate(g, 1):
                    m = ATT.search(line)
                    if m:
                        hit = (rel, i, re.sub(r"\s+", " ", m.group(1)).strip()[:110])
                        break
        except OSError:
            continue
        if hit:
            break
    if not hit:
        missing.append(run)
        continue
    rows.append((run, PRO, "%s/%s:%d (the run's own attribution: '%s')" % (base, hit[0], hit[1], hit[2].replace(TAB, " ")), n))
rows += [(run, m, ev, 0) for run, (m, ev) in sorted(HAND.items()) if run not in runs]  # runs not yet in the master
# the table's earlier rows stay (once fix_run_models.py has run, the master no longer shows which runs they were)
old = {}
if os.path.exists(os.path.join(HERE, "RUN_MODELS.tsv")):
    for ln in open(os.path.join(HERE, "RUN_MODELS.tsv"), encoding="utf-8").read().splitlines()[1:]:
        c = ln.split(TAB)
        if len(c) >= 4:
            old[c[0]] = (c[0], c[1], c[2], c[3])
new = {r[0]: r for r in rows}
rows = [new.get(k, old.get(k)) for k in sorted(set(old) | set(new))]
rows = [r if r[0] not in old or r[0] not in new or new[r[0]][3] else (r[0], r[1], r[2], old[r[0]][3]) for r in rows]
with open(os.path.join(HERE, "RUN_MODELS.tsv"), "w", encoding="utf-8", newline=NL) as f:
    f.write(TAB.join(["run", "model", "evidence", "entries_then"]) + NL)
    for r in rows:
        f.write(TAB.join([r[0], r[1], r[2], str(r[3])]) + NL)
print("runs", len(runs), "| rows", len(rows), "| entries", sum(runs.values()), "| no attribution found:", missing)
