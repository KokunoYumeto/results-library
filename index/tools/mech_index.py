"""The mechanical layer of the results index: for each research run, every labelled statement of its newest return
(exact place from the TeX), its own ids (CROSSWALK, where present) and its own check events attached by EXACT id.
Nothing here is judged: no links, no 'same'; those come from reading. Run ids not matched exactly stay unattached. Two
readings of main's are applied by path or id, not judged here: the areas of the runs' papers (AREA_MAP.tsv, written to
'questions'; 26 Nov 2026) and the aliases main's slices give entries (MAIN_RIDS). Main 329fb1e6 (Claude Opus 5.5 at
effort max), 25-26 Nov 2026.

usage: python -I -B mech_index.py [RUN ...]     (no RUN: every research run of field_experts/INTAKE_LEDGER.tsv)
Writes staging/mech/<RUN>/{ENTRIES,CHECKS,TODO}.tsv and prints one line per run."""
import collections
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
DOCS = r"~/Documents"
HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, "list_envs.py")
ROOTS = ["grothendieck_archive_transcription_20261110/research_returns", "longue_marche_pro_pilot_20261104/answers",
         "s6_pro_prompts_20261112_work/returns", "grothendieck_archive_transcription_20261110/stage_a_20261118_sent/returns",
         "grothendieck_archive_transcription_20261110/working_through_20261118"]
SKIP_DIRS = {"_from_earlier_checkpoints", "deposit_sheets", "build", "pages", ".git", "__pycache__", "pages_main"}
BY = "Claude Opus 5.5 at effort max, agent main session 329fb1e6 (mech_index.py)"
D = "2026-11-25"
KIND = {"thm": "theorem", "theoremx": "theorem", "maintheorem": "theorem", "statement": "claim", "result": "claim", "prop": "proposition", "lem": "lemma",
        "cor": "corollary", "conj": "conjecture"}
# 30 Nov 2026: an environment a paper names from a kind word ('mainthm', declared \newtheorem{mainthm}{Theorem} in
# VOL_III_B_CRYSTALS' papers; D3's 'theoremA', 'corollaryC') is of that kind; such statements were 'claim'
KIND_WORD = re.compile(r"^(?:main|key)?(thm|theorem|prop|proposition|lem|lemma|cor|corollary|conj|conjecture)"
                       r"(?:[A-Z]|\d|x)?$")
KIND_OF_WORD = {"thm": "theorem", "theorem": "theorem", "prop": "proposition", "proposition": "proposition",
                "lem": "lemma", "lemma": "lemma", "cor": "corollary", "corollary": "corollary", "conj": "conjecture",
                "conjecture": "conjecture"}


def kind_of(env):
    if env in KIND:
        return KIND[env]
    m = KIND_WORD.match(env)
    return KIND_OF_WORD[m.group(1)] if m else env
# <RUN>_checkpoint_NN_<stamp>_unzipped, _final_, _return_, and (26 Nov) _final_INCOMPLETE_ or no word at all
# (LM4_FINITE_GROUP_ACTIONS_20261114T0406Z_unzipped, Q03_DEPOSIT_20261115T0022Z_unzipped)
STAMP = re.compile(r"_(?:(?:checkpoint_(\d+)|final(?:_INCOMPLETE)?|return)_)?(\d{8}T\d{4}Z)_unzipped$")
INNER = re.compile(r"^[^/]+_(?:checkpoint_\d+|final(?:_INCOMPLETE)?)(?:_[^/]*)?/")


def inner_path(p):
    """A file's path inside a run folder without the run's own checkpoint folder (POLISH_CRISTAUX_checkpoint_50/...), so that a
    LABEL@file entry keeps its key when the next checkpoint renames that folder (26 Nov 2026)."""
    return INNER.sub("", p.replace("\\", "/"), count=1)
H = {"ENTRIES.tsv": ["eid", "kind", "statement_at", "also_at", "run_ids", "proof_at", "questions", "objects", "provenance",
                     "recorded_by", "date"],
     "CHECKS.tsv": ["eid", "date", "who", "type", "scope", "found", "record_at", "recorded_by"],
     "TODO.tsv": ["action", "target", "owner", "why", "recorded_by", "date"],
     # 26 Nov 2026: the links 'rests_on' read from the \ref's of the statements' proofs (below)
     "LINKS.tsv": ["a", "kind", "b", "via", "map", "written_at", "recorded_by", "date"]}
ROOTS.append("grothendieck_archive_transcription_20261110/second_pass_returns")
FOLDERS = {}
# two runs of one prompt under one name, with different statements under the same ids: the other run gets its own name
# (26 Nov 2026: HODGE_DIVISION run A is checkpoint 34, run B checkpoint 28, PRIMER_HODGE_DIVISION_20261123.md:7-11)
RUN_SPLIT = {"HODGE_DIVISION_checkpoint_34_20261122T1208Z_unzipped": "HODGE_DIVISION_A",
             # 27 Nov 2026: Codex's SIGNED_COUNTS_AND_WINDING is two runs under one name: the final of 23 Nov ('Signed counts,
             # winding, and critical-line questions', five papers) and a re-run of 24-25 Nov after Alpoge's theorem ('Signed
             # counts, winding and Riemann hypotheses', four papers, checkpoint 08); the first gets its own name
             "SIGNED_COUNTS_AND_WINDING_final_20261123T1114Z_unzipped": "SIGNED_COUNTS_AND_WINDING_A"}


def is_supplement(folder):
    """27 Nov 2026: a continuation supplement holds only the work since an earlier checkpoint, with that checkpoint inside it as
    a ZIP (FINMON_CP2 checkpoint 55: base_checkpoint27/FINMON_CP2_checkpoint_27_part1.zip). The run's paper stays in the
    earlier folder, so the supplement is not taken as the run's newest folder; its accepted results come in through a reading
    slice (staging/main_finmon55)."""
    # 27 Nov 2026: FINMON_CP2's checkpoints 56-63 are deltas without base_checkpoint (IMMUTABLE_CHECKPOINT_DELTA_WITH_CURRENT_
    # DELIVERABLES: new histories, *_supplement_NNN folders, current_deliverables_NN; the 18,374 unchanged files stay in the
    # earlier folders), so a top-level supplement or current-deliverables folder marks one too
    try:
        return any(x.startswith("base_checkpoint") or re.search(r"(^|_)supplement_\d+$", x) or
                   re.match(r"^current_deliverables_\d+$", x) for x in os.listdir(folder))
    except OSError:
        return False


SUPPLEMENTS = []
for rt in ROOTS:
    p = os.path.join(DOCS, rt)
    if os.path.isdir(p):
        for d in os.listdir(p):
            if d.endswith("_unzipped") and is_supplement(os.path.join(p, d)):
                SUPPLEMENTS.append(rt + "/" + d)
                continue
            m = STAMP.search(d)
            if d in RUN_SPLIT and os.path.isdir(os.path.join(p, d)):
                FOLDERS.setdefault(RUN_SPLIT[d], []).append((m.group(2) if m else "00000000T0000Z", rt + "/" + d))
            elif m and os.path.isdir(os.path.join(p, d)):
                FOLDERS.setdefault(d[:m.start()], []).append((m.group(2), rt + "/" + d))
            elif d.endswith("_unzipped") and os.path.isdir(os.path.join(p, d)):  # <RUN>_unzipped (S6_01_INVARIANTS)
                FOLDERS.setdefault(d[:-len("_unzipped")], []).append(("00000000T0000Z", rt + "/" + d))
# returns filed outside the roots (26 Nov 2026): GCT_OBS checkpoint 15 exists only as the overnight intake's text copy
# (the research_returns folder is checkpoint 05); ALP_MACHINE's second run (started 20:03; checkpoint 08) is its own source
ALL_TEX_RUNS = {"ALP_MACHINE_run2003", "ZETA_WORKBENCH", "GEMINI_Z1"}  # ZETA_WORKBENCH: main.tex inputs 43 of 61 satellites
# statements main read as corrected in place in the text the index holds (27 Nov 2026): a 'refuted' event on them is of an
# earlier printed form, which staging/main_s6_changed_20261127 keeps as E:<run>:<label>@checkpoint_129
READ_IN_PLACE = {
    ("S6_SERIES_PUBLISH", "maps:src:B.6.18"): "read by main: checkpoint 140 has a^(-1-2B_0)b^(B_0), the printed form "
    "a^(1-2B_0)b^(B_0) is E:S6_SERIES_PUBLISH:maps:src:B.6.18@checkpoint_129",
    ("S6_SERIES_PUBLISH", "maps:src:B.6.22"): "read by main: checkpoint 140 has ell_U = 4kl, the printed ell = -4kl is "
    "E:S6_SERIES_PUBLISH:maps:src:B.6.22@checkpoint_129",
    ("S6_SERIES_PUBLISH", "maps:src:B.6.23"): "read by main: checkpoint 140 has k_U = kl, the printed k_cup = -kl is "
    "E:S6_SERIES_PUBLISH:maps:src:B.6.23@checkpoint_129"}
EXTRA_FOLDERS = {"GCT_OBS": [("20261122T1338Z", "reports_20261122/overnight_intake/GCT_OBS_cp15/text")],
                 "ALP_MACHINE_run2003": [("20261122T0000Z", "reports_20261122/overnight_intake/ALP_MACHINE/run2003_cp08")],
                 # 27 Nov 2026: the S6 workbench (Codex's S6 research of September; the repository snapshot of 12 Nov): its
                 # workbench.tex with the 44 research files it inputs, and its preprints and drafts at the top level
                 "S6_WORKBENCH": [("20261112T0000Z", "s6_workbench_repo_20261112/codex_workspace/canonical_S6_snapshot")],
                 # 27 Nov 2026: the split-zero corpus of Apr-Jul 2026 (papers 01-16; ChatGPT, after the Gemini 2.5 originals),
                 # as SPLIT_ZERO_AFTER_FGJM was sent it (copied out of its sent packet into results_index/run_inputs/)
                 "SPLIT_ZERO_CORPUS": [("20260701T0000Z",
                                        "results_index/run_inputs/SPLIT_ZERO_AFTER_FGJM/ours/split_zero_corpus")],
                 # 27 Nov 2026: the user's RH workbench (Codex, Aug-Sep 2026; main.tex of 13 Sep and its satellites and
                 # proofs, every TeX file read: ALL_TEX_RUNS). SPLIT_ZERO_AFTER_FGJM re-checked 63 of its statements; its
                 # packet's 61 satellites are byte-identical to these
                 "ZETA_WORKBENCH": [("20260913T0000Z", "Papors/Chatnotes/Zeta-Function-Foundation/tex")],
                 # 27 Nov 2026: the Gemini Z1 series (5-8 Nov 2025): the user's idea of the split zero, first with Gemini
                 # 2.5 Pro, formalized by Gemini 2.5 Deep Think (Gemini app, Deep Think mode; memory split-zero-provenance).
                 # Seven of its papers have TeX (2, 3, 5, 7, 10, extensions/4, extensions/11), every TeX file read; the
                 # others are PDFs only (a to-do). SPLIT_ZERO_AFTER_FGJM refutes 15 Z1 propositions (register rows SZG-*)
                 "GEMINI_Z1": [("20251108T0000Z", "Papors/Eigen shizzle/DT/Gemini does science/Z1")]}
for _run, _lst in EXTRA_FOLDERS.items():
    for _st, _f in _lst:
        if os.path.isdir(os.path.join(DOCS, _f)):
            FOLDERS.setdefault(_run, []).append((_st, _f))
# TeX files of a run's folder that its paper does not \input but that state the run's results (26 Nov 2026: ZETA_NEXT's
# non-CM gate NG01-NG07 is noncm/findings.tex, outside the input tree of ZETA_NEXT.tex)
EXTRA_TEX = {"ZETA_NEXT": ["noncm/findings.tex"]}
# runs that finish one paper per checkpoint (26 Nov 2026: S6_SERIES_PUBLISH holds Papers I, IV and V last at checkpoint 34, II
# at 52, III at 116): each paper is read from the newest folder that has its main file at the folder's top level
MULTI_PAPER = {"S6_SERIES_PUBLISH": re.compile(r"^S6_SERIES_PUBLISH_(?:I|II|III|IV|V|VI)\.tex$")}
# The entries already in the index (26 Nov 2026): an eid, once in the index, stays. An entry of this extractor that a run's
# newest folder no longer yields (a statement withdrawn, relabelled or moved; a heading now read as a section holding
# statements) is carried over at its old place while that file exists, with a to-do to read what became of it (rebuild 27:
# 17 entries of FERMAT_SECTIONS cp13, GT_AFTER_H17 cp07 and SPLIT_ZERO_AFTER_FGJM cp30 vanished with their newer returns).
# Read from the master at the start: in a rebuild the master is still whole then (rebuild_master.py strips it afterwards).
PREV = collections.defaultdict(list)
ADJ = collections.defaultdict(set)
WITHDRAWN = set()
MAIN_LINKS = set()
GLOBAL_RID = {}  # every run id in the master -> its eid: a run's check row may name another run's statement (26 Nov 2026)
try:
    with open(os.path.join(HERE, "ENTRIES.tsv"), encoding="utf-8") as _f:
        _hd = _f.readline().rstrip("\n").split("\t")
        for _ln in _f:
            _r = _ln.rstrip("\n").split("\t")
            if len(_r) == len(_hd) and _r[_hd.index("recorded_by")].strip().endswith("(mech_index.py)"):
                PREV[_r[0].split(":")[1]].append(_r)
            if len(_r) == len(_hd):
                for _x in _r[_hd.index("run_ids")].split(" ; "):
                    if _x.strip():
                        GLOBAL_RID.setdefault(_x.strip(), _r[0])
    with open(os.path.join(HERE, "LINKS.tsv"), encoding="utf-8") as _f:
        for _l in csv.DictReader(_f, delimiter="\t"):  # any link between a carried entry and a current one = read
            ADJ[_l["a"]].add(_l["b"])
            ADJ[_l["b"]].add(_l["a"])
    with open(os.path.join(HERE, "LINKS.tsv"), encoding="utf-8") as _f:  # the links main has read: not written again
        MAIN_LINKS = {(_l["a"], _l["kind"], _l["b"]) for _l in csv.DictReader(_f, delimiter="\t")
                      if not _l["recorded_by"].strip().endswith("(mech_index.py)")}
    with open(os.path.join(HERE, "CHECKS.tsv"), encoding="utf-8") as _f:  # or a reading that found it withdrawn
        WITHDRAWN = {_c["eid"] for _c in csv.DictReader(_f, delimiter="\t")
                     if _c["scope"].startswith("withdrawn in a newer folder")}
except OSError:
    pass
# a run id without its 'RUN:' prefix -> the eids that carry it (26 Nov 2026: MAS_ARTIN's CHECK_EVENTS name GRH_NIGHT's
# 'MT-S504' ... 'MT-S508' bare; its full-proof checks of them did not attach). Used by xbare() in one().
BARE = collections.defaultdict(set)
for _k, _v in GLOBAL_RID.items():
    if ":" in _k:
        BARE[_k.split(":", 1)[1]].add(_v)
# the objects: OBJECT_MAP.tsv (oid, TeX pattern), main's reading (26 Nov 2026), matched in one() on the first 2,500
# characters of each statement, TeX comments and the sentences that begin 'No new' or say 'not newly' removed (long
# statements end with remarks and references that name objects in passing or in the negative)
OBJ_RULES = []
try:
    with open(os.path.join(HERE, "OBJECT_MAP.tsv"), encoding="utf-8") as _f:
        for _r in csv.DictReader(_f, delimiter="\t"):
            _p = _r["pattern"]
            OBJ_RULES.append((_r["oid"], re.compile(_p[5:]) if _p.startswith("(?-i)") else re.compile(_p, re.I)))
except OSError:
    pass
OBJ_NEGATIVE = re.compile(r"\b(?:No new|not newly)\b")
OBJ_COMMENT = re.compile(r"(?<!\\)%[^\n]*")
_obj_files = {}


def object_text(t):
    """The first 2,500 characters of a statement for its objects: TeX comments removed, and each sentence (from the full
    stop before to the one after) that contains 'No new' or 'not newly'. Linear: a pattern starting [^.]* backtracked
    quadratically on long statements with few full stops (26 Nov 2026)."""
    t = OBJ_COMMENT.sub("", t[:6000])
    out, last = [], 0
    for m in OBJ_NEGATIVE.finditer(t):
        s = max(t.rfind(".", 0, m.start()) + 1, last)
        e = t.find(".", m.end())
        e = len(t) if e < 0 else e + 1
        out.append(t[last:s])
        last = max(last, e)
    out.append(t[last:])
    return " ".join(out)[:2500]


def objects_of(place):
    """The objects of the statement at place (OBJ_RULES); none for a text the 67c name filter matches."""
    p_, _, r_ = place.rpartition(":")
    a_, _, b_ = r_.partition("-")
    if not a_.isdigit() or p_.startswith("cite"):
        return []
    if p_ not in _obj_files:
        if len(_obj_files) > 400:
            _obj_files.clear()
        try:
            with open(os.path.join(DOCS, p_), encoding="utf-8", errors="replace") as f_:
                _obj_files[p_] = f_.read().split("\n")
        except OSError:
            _obj_files[p_] = []
    t_ = "\n".join(_obj_files[p_][int(a_) - 1:int(b_ or a_)])
    if FILTER.search(t_):
        return []
    t_ = object_text(t_)
    return [oid for oid, rx in OBJ_RULES if rx.search(t_)]


# the areas of the runs' papers: AREA_MAP.tsv (run, path pattern, areas), main's reading (26 Nov 2026), applied in one()
AREA_RULES = collections.defaultdict(list)
try:
    with open(os.path.join(HERE, "AREA_MAP.tsv"), encoding="utf-8") as _f:
        for _r in csv.DictReader(_f, delimiter="\t"):
            AREA_RULES[_r["run"]].append((re.compile(_r["path"]), _r["areas"]))
except OSError:
    pass
# the run ids main's slices give extractor entries (26 Nov 2026: NIGHT_AFTER_ALPOGE 'B.ZERO_GRAM_IDENTITY' for
# zg:original-cell, CONNES_AFTER_RH 'EX-01' for CA-009, read by main): the run's own check rows naming them attach too.
# Read from the slices themselves (staging/main*/ENTRIES.tsv), not from the master, so that an alias lives only while a
# slice of main's gives it; the extractor's own ids still win (match.setdefault below).
MAIN_RIDS = collections.defaultdict(set)
_st = os.path.join(HERE, "staging")
for _d in sorted(os.listdir(_st)) if os.path.isdir(_st) else []:
    _p = os.path.join(_st, _d, "ENTRIES.tsv")
    if _d.startswith("main") and os.path.isfile(_p):
        try:
            with open(_p, encoding="utf-8") as _f:
                for _e in csv.DictReader(_f, delimiter="\t"):
                    for _x in (_e.get("run_ids") or "").split(" ; "):
                        if _x.strip():
                            MAIN_RIDS[_e["eid"]].add(_x.strip())
        except (OSError, csv.Error, KeyError):
            pass
# returns kept one level deeper (Derivateurs work folders, and their checkpoints/ subfolders: TOTEX2), and plain folders
# named after the run (older returns)
DW = "derivateurs_companion_20261109/pro_prompts_max_20261112_work"
for sub in (os.listdir(os.path.join(DOCS, DW)) if os.path.isdir(os.path.join(DOCS, DW)) else []):
    for sp_rel in (sub, sub + "/checkpoints"):
        sp = os.path.join(DOCS, DW, sp_rel)
        if os.path.isdir(sp):
            for d in os.listdir(sp):
                m = STAMP.search(d)
                if m and os.path.isdir(os.path.join(sp, d)):
                    FOLDERS.setdefault(d[:m.start()], []).append((m.group(2), "%s/%s/%s" % (DW, sp_rel, d)))
PLAIN = [("longue_marche_pro_pilot_20261104/answers", "{run}"), ("longue_marche_pro_pilot_20261104/pro_returns_20261111", "{run}"),
         ("derivateurs_companion_20261109/pro_returns_20261110", None)]
for rt, pat in PLAIN:
    p = os.path.join(DOCS, rt)
    if not os.path.isdir(p):
        continue
    for d in os.listdir(p):
        if not os.path.isdir(os.path.join(p, d)) or STAMP.search(d):
            continue
        if pat:  # answers/<RUN> (or answers/<RUN>_unzipped: FLAGGED_149, 26 Nov)
            FOLDERS.setdefault(re.sub(r"_unzipped$", "", d), []).append(("00000000T0000Z", rt + "/" + d))
        else:    # pro_returns_20261110/<n>_<RUN>/<RUN>, or the files directly in <n>_<RUN> (BISITE, TOTAL_ASPHERICITY)
            run = re.sub(r"^\d+_", "", d)
            if os.path.isdir(os.path.join(p, d, run)):
                FOLDERS.setdefault(run, []).append(("00000000T0000Z", "%s/%s/%s" % (rt, d, run)))
            else:
                FOLDERS.setdefault(run, []).append(("00000000T0000Z", "%s/%s" % (rt, d)))


def walk(top, depth=5):
    tex, tsv = [], []
    base = os.path.join(DOCS, top)
    for cur, dirs, files in os.walk(base):
        rel = os.path.relpath(cur, base)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        if rel != "." and rel.count(os.sep) >= depth:
            dirs[:] = []
        for f in files:
            if "_before_" in f:
                continue
            if f.endswith(".tex"):
                tex.append(os.path.join(cur, f))
            elif f.endswith(".tsv") and ("CHECK_EVENTS" in f or f == "CROSSWALK.tsv"):
                tsv.append(os.path.join(cur, f))
    return tex, tsv


DRAFT_DIRS = {"research", "history", "inputs", "code", "drafts", "old", "superseded", "archive", "scratch", "work_in_progress",
              # material given to a run (literature, our attached files), not its results (25 Nov: 3,153 rows came from these)
              "input_material", "input", "sources", "source", "references", "attachments", "attachment", "literature", "lit",
              "third_party", "external", "source_cache", "ours", "prompt_inputs", "attached", "upstream", "vendor", "imported",
              "background",
              # 26 Nov 2026: HECKE_DIV's work/primary_sources/ holds Severn's paper; its 26 statements had become HECKE_DIV's
              "primary_sources", "primary_source", "secondary_sources",
              # copies: previews, snapshots, recovered texts, other runs' returns given as inputs (25 Nov sample)
              "preview", "previews", "snapshot", "snapshots", "recovered", "source_inputs"}
# folder names of copies, builds, histories, audits, ledgers and outside texts (25 Nov samples: SGA 1's source inside a run,
# checkpoint histories, build attempts, extracts, filing copies)
COPYPAT = re.compile(r"(build|histor|snapshot|preview|backup|_before|before_|filing|pending|attempt|copy|copies|^old$|"
                     r"archive|_source$|source_|^sources?$|audit|isolation|ledger|recovered|_inputs$|^return_|sga|^ega|smf_|^lit_|"
                     # earlier checkpoints kept inside the newest folder (26 Nov: S6_02_PUSH/retained/checkpoint_01..09)
                     r"^retained$|^checkpoints?$|^checkpoint_?\d+$|^cp_?\d+$|"
                     # states of earlier checkpoints kept by name (26 Nov: SPLIT_ZERO_AFTER_FGJM checkpoint 50's
                     # workbench/checks/checkpoint37_failed_final1, checkpoint4x_preintegration_state: paper copies)
                     r"^checkpoint_?\d+[_-])", re.I)
VERSION = re.compile(r"^v(\d+)$", re.I)  # a paper's version folder: only the highest version among siblings is the paper
INPUT = re.compile(r"\\(?:input|include|subfile|InputIfFileExists)\{([^}]+)\}")


def paper_files(tex, run="", base=""):
    """Only the statements that are in a paper: the files with \\documentclass (outside draft folders) and the files they
    \\input, recursively. Exact syntax; a run with no such main file keeps its sections/ files and top-level files."""
    def drafty(p):
        if os.path.basename(p).lower().startswith(("dictionary", "glossary")) or "snapshot" in os.path.basename(p).lower():
            return True
        parts = {x.lower() for x in (os.path.relpath(p, base) if base else p).replace("\\", "/").split("/")[:-1]}
        raw = (os.path.relpath(p, base) if base else p).replace("\\", "/").split("/")
        # a file or folder named after another run is a copy of that run's material, unless the name is this run's own
        # (26 Nov 2026: ANABELIAN_A1_SUCCESSOR_paper.tex begins with 'ANABELIAN_A1_' and was taken for a copy; so were
        # FINMON_CP2, LM1_GROUP_SCHEMES_rerun_20261112, RESEARCH_SA08_C3_D031 and RESEARCH_SA22_run2's own files)
        other = any(x.startswith("RETURN_") or x.endswith("_inputs") or
                    any(x.startswith(r + "_") and r != run and not (x == run or x.startswith(run + "_") or
                                                                    x.startswith(run + ".")) for r in OTHER_RUNS)
                    for x in raw)
        copyish = any(COPYPAT.search(x) for x in raw[:-1])
        for i_, x in enumerate(raw[:-1]):  # an older sibling version folder (v1 next to v2)
            vm = VERSION.match(x)
            if vm:
                parent = os.path.join(base, *raw[:i_]) if base else os.path.join(*raw[:i_]) if i_ else (base or ".")
                try:
                    sib = [int(VERSION.match(d).group(1)) for d in os.listdir(parent) if VERSION.match(d)
                           and os.path.isdir(os.path.join(parent, d))]
                except OSError:
                    sib = []
                if sib and int(vm.group(1)) < max(sib):
                    copyish = True
        return bool(parts & DRAFT_DIRS) or "superseded" in p.lower() or any(x.startswith("lit_") for x in parts) or other or copyish
    tex = sorted({os.path.normpath(p) for p in tex})  # one spelling per file: a file must never be read twice
    mains = []
    for p in tex:
        if drafty(p):
            continue
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                head = f.read(4000)
        except OSError:
            continue
        if "\\documentclass" in head:
            mains.append(p)
    # reading order (26 Nov 2026): each main file, then its \input files depth-first in the order they occur; commented-out
    # lines are not followed; a path is tried relative to the inputting file, then to the main file (as LaTeX does)
    # main files in this order (26 Nov 2026): the papers' own folders first, then the other main files, then held copies
    # (notes, checks, audits, continuation or candidate files); a statement's primary place is its first file in reading
    # order, and POLISH_TOPOLOGY_PERIODS's thm:tubes was placed at notes/continuation_paper01_main_candidate.tex, which
    # sorts before papers/01_tubes/main.tex
    def main_priority(p):
        raw = (os.path.relpath(p, base) if base else p).replace("\\", "/").lower().split("/")
        held = any(x in ("notes", "checks", "check", "audit", "audits", "continuation", "continuations")
                   for x in raw[:-1]) or any(w in raw[-1] for w in ("continuation", "candidate"))
        paper = any(x in ("papers", "paper") for x in raw[:-1])
        return (2 if held else 0 if paper else 1, p)
    keep, order = set(), []
    for root in sorted(mains, key=main_priority):
        stack = [root]
        while stack:
            p = stack.pop()
            if p in keep or not os.path.exists(p):
                continue
            keep.add(p)
            order.append(p)
            try:
                src = re.sub(r"(?<!\\)%.*", "", open(p, encoding="utf-8", errors="replace").read())
            except OSError:
                continue
            kids = []
            for m in INPUT.finditer(src):
                for d in (os.path.dirname(p), os.path.dirname(root)):
                    q = os.path.normpath(os.path.join(d, m.group(1).strip()))
                    q = q if q.endswith(".tex") else q + ".tex"
                    if os.path.exists(q):
                        kids.append(q)
                        break
            stack.extend(reversed(kids))
    if order:
        return order
    return sorted(p for p in tex if not drafty(p) and ("sections" in p.replace("\\", "/").split("/")[-2:][0] or True))


REFUTING_TITLE = re.compile(r"\\begin\{example\*?\}\s*\[\s*(?:Refuted|Counterexample|Counter-example)\b", re.I)


def refuting_example(place):
    """An example environment whose title opens with 'Refuted' or 'Counterexample' ('\\begin{example}[Refuted: the final
    IV 19.5.6(ii); corrected scope]') states a counterexample of the run's: a result. Other examples stay out (26 Nov 2026:
    RESEARCH_SA23's D-6, D-13 and C-9 refute EGA IV 19.5.6(ii), the stalk assertion of IV 20.1.3 and the 0_IV 15
    forecast of cote 23, scan 054, and were in the index only by their results.csv rows)."""
    path, _, rng = place.rpartition(":")
    try:
        first = int(rng.split("-")[0])
        with open(os.path.join(DOCS, path), encoding="utf-8", errors="replace") as f:
            for k, ln in enumerate(f, 1):
                if k == first:
                    return bool(REFUTING_TITLE.search(ln))
    except (OSError, ValueError):
        pass
    return False


NOT_STATEMENTS = ("definition", "defn", "remark", "example", "question", "problem")
LABEL_CMD = re.compile(r"\\label\{[^}]*\}")
ENV_LINE = re.compile(r"^\s*\\(?:begin|end)\{[A-Za-z*]+\}(?:\[[^\]]*\])?")


def unlabelled_id(r):
    """27 Nov 2026. The id of a statement without a label (list_envs.py gives '-'): its kind and the first 8 hex digits of
    the sha1 of its text (labels, the environment's own lines, comments and spacing left out), so the id survives line
    shifts and changes when the statement does: 'lemma-3f2a9c1b'. Before this the extractor left such statements out
    (304 in 22 runs at rebuild 59; 144 of them in the split-zero corpus, which SPLIT_ZERO_AFTER_FGJM's register names by
    'lemma statement 3; line 132')."""
    p, _, rng = r[0].rpartition(":")
    a, _, b = rng.partition("-")
    path = p if os.path.isabs(p) else os.path.join(DOCS, p)
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()[int(a) - 1:int(b or a)]
    except (OSError, ValueError):
        lines = [r[3]]
    t = " ".join(ENV_LINE.sub("", LABEL_CMD.sub("", re.sub(r"(?<!\\)%.*$", "", x))) for x in lines)
    return "%s-%s" % (re.sub(r"[^a-z]", "", r[1].lower()) or "statement",
                      hashlib.sha1(" ".join(t.split()).encode("utf-8")).hexdigest()[:8])


def envs(files):
    out = []
    for i in range(0, len(files), 60):
        r = subprocess.run([sys.executable, "-I", "-B", LIST, "--examples"] + files[i:i + 60], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        out += [l.split("\t") for l in r.stdout.splitlines() if l.count("\t") >= 3]
    return out


REG_SKIP_ID = re.compile(r"(?i)^(def|defn|rem|not|notation|conv)[:.]")
REG_SKIP_STATUS = re.compile(r"^(definition|notation|convention|remark|comment|setup)")


def register_rows(folder):
    """The run's register (*_results.csv at depth <= 2 of its folder, outside draft folders and earlier-checkpoint copies):
    each row with its id, where_proved, status and its exact lines in the CSV file (26 Nov 2026)."""
    base = os.path.join(DOCS, folder)
    out = []
    for cur, dirs, files in os.walk(base):
        relp = os.path.relpath(cur, base)
        if relp != "." and (relp.count(os.sep) >= 2 or {x.lower() for x in relp.split(os.sep)} & DRAFT_DIRS
                            or "_from_earlier" in relp):
            dirs[:] = []
            continue
        for f in sorted(files):
            if not f.endswith("_results.csv"):
                continue
            p = os.path.join(cur, f)
            try:
                with open(p, encoding="utf-8", errors="replace", newline="") as fh:
                    rd = csv.reader(fh)
                    head = next(rd, None)
                    if not head:
                        continue
                    h = [x.strip().lower() for x in head]
                    last = rd.line_num
                    for row in rd:
                        a, b = last + 1, rd.line_num
                        last = rd.line_num
                        d = dict(zip(h, row))
                        i = (d.get("id") or "").strip()
                        if i:
                            out.append({"id": i, "where": d.get("where_proved") or d.get("where") or "",
                                        "status": (d.get("status") or "").strip(),
                                        "path": os.path.relpath(p, DOCS).replace("\\", "/"), "a": a, "b": b})
            except (OSError, csv.Error):
                continue
    return out


def reg_status(folder):
    """27 Nov 2026. id -> status from the run's REGISTER*.tsv files at depth <= 2 of its folder (not in earlier-checkpoint
    copies, snapshots, outage or history folders; shallower files first): the id column (id, statement_id, register_id or
    permanent_tag) and the status column (status or current_status). Used to read a check event of type 'refuted'
    recorded under a statement the run marks proved (one(), below)."""
    out, found = {}, []
    base = os.path.join(DOCS, folder)
    for cur, dirs, files in os.walk(base):
        rel = os.path.relpath(cur, base)
        if rel != "." and (rel.count(os.sep) >= 2 or re.search(r"(?i)_from_earlier|snapshot|outage|histor", rel)):
            dirs[:] = []
            continue
        found += [(rel.count(os.sep) + (rel != "."), os.path.join(cur, f)) for f in files
                  if re.match(r"(?i)^(ROOT_)?REGISTER.*\.tsv$", f)]
    for _, t in sorted(found):
        try:
            with open(t, encoding="utf-8", errors="replace", newline="") as f:
                rd = csv.reader(f, delimiter="\t")
                h = [x.strip().lower() for x in next(rd, [])]
                ci = next((h.index(c) for c in ("id", "statement_id", "register_id", "permanent_tag") if c in h), None)
                si = next((h.index(c) for c in ("status", "current_status") if c in h), None)
                if ci is None or si is None:
                    continue
                for r in rd:
                    if len(r) > max(ci, si) and r[ci].strip():
                        out.setdefault(r[ci].strip(), r[si].strip())
        except (OSError, csv.Error):
            continue
    return out


STOP = re.compile(r"\s*\\(statement\{|paragraph\*?\{|subparagraph|(sub)*section\*?[\[{]|chapter|part\*?\{|begin\{|end\{document)")


def opened_statements(path, want):
    """The places, in one .tex file, of the statements that open with one of the wanted ids (26 Nov 2026, for the register
    completion): \\begin{ENV}{ID} or \\begin{ENV}[...]{ID} up to its \\end{ENV}; \\statement{ID}{...}, \\paragraph{Statement
    ID ...} or \\paragraph{ID ...} up to the line before the next statement, heading or environment (at most 120 lines)."""
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    except OSError:
        return {}
    rel = os.path.relpath(path, DOCS).replace("\\", "/")
    out = {}
    for n, ln in enumerate(lines):
        if "%" in ln.split("\\%")[0][:1]:
            continue
        for m in re.finditer(r"\\begin\{([A-Za-z*]+)\}\s*(?:\[[^\]]*\]\s*)?\{\s*([^{}]+?)\s*\}", ln):
            i = m.group(2)
            if i in want and i not in out and m.group(1).rstrip("*") not in ("definition", "defn", "remark", "example",
                                                                              "proof", "notation"):
                end = next((k for k in range(n, min(n + 400, len(lines)))
                            if "\\end{" + m.group(1) + "}" in lines[k]), n)
                out[i] = "%s:%d-%d" % (rel, n + 1, end + 1)
        m = re.match(r"\s*\\(?:statement\{\s*([^{}]+?)\s*\}|paragraph\*?\{\s*(?:(?:Statement|Theorem|Proposition|Lemma|"
                     r"Corollary|Claim|Result|Finding)\s+)?([A-Za-z][\w.:\-]*\w))", ln)
        if m:
            i = m.group(1) or m.group(2)
            if i in want and i not in out:
                end = next((k - 1 for k in range(n + 1, min(n + 120, len(lines))) if STOP.match(lines[k])),
                           min(n + 119, len(lines) - 1))
                while end > n and not lines[end].strip():
                    end -= 1
                out[i] = "%s:%d-%d" % (rel, n + 1, end + 1)
    return out


def cut(x, n=220):
    x = " ".join(x.split())
    return x if len(x) <= n else x[:n].rsplit(" ", 1)[0] + " ..."


def rtype(t):
    t = (t or "").strip().lower()
    for k, v in (("targeted proof check", "targeted-proof-check"), ("computation or formal", "computation-or-formal-certificate"),
                 ("used and rechecked", "used-and-rechecked"), ("carried as background", "carried-without-fault"),
                 ("refuted", "refuted")):
        if t.startswith(k):
            return v, ""
    if t.startswith("independent re-proof") or t.startswith("independent reproof"):
        return "other", "re-proof from the statement by a sibling worker of the same run (same model, per the run's record): "
    return "other", (t[:50] + ": ") if t else ""


FALLBACK_MODEL = "model and effort as in the run's CHECK_EVENTS"
# 27 Nov 2026: a run whose CHECK_EVENTS name no model (the runs before the CHECK_EVENTS rule of 17 Nov, the S6 workbench
# snapshot, the split-zero corpus: 53 runs, 9,432 entries) takes its model from RUN_MODELS.tsv, which build_run_models.py
# reads from the run's own attribution (its paper's author line, its report), with the file and line as evidence
RUN_MODEL = {}
if os.path.exists(os.path.join(HERE, "RUN_MODELS.tsv")):
    with open(os.path.join(HERE, "RUN_MODELS.tsv"), encoding="utf-8") as _f:
        RUN_MODEL = {_r["run"]: _r["model"] for _r in csv.DictReader(_f, delimiter="\t")}


MODEL_RE = re.compile(r"(?i)(GPT-?\s?\d(?:\.\d)?\s*(?:Astra|Sol|Terra|Luna)(?:\s*Pro\b)?|Claude\s+(?:Opus|Fable|Sonnet|Haiku)"
                      r"\s+\d(?:\.\d)?|Gemini\s+\d(?:\.\d)?(?:\s*Pro|\s*Deep\s*Think)?)")
EFFORT_RE = re.compile(r"(?i)(?:reasoning\s+)?effort[:\s]+(max|ultra|xhigh|high|medium|low)\b")


def canon_model(text):
    """27 Nov 2026. The exact model, with its effort, that a run's own words name (a who or model cell), or '': GPT-6 Astra
    in ChatGPT Pro mode is 'GPT-6.0 Astra (ChatGPT Pro mode)' (the exact name; 27 Nov: '6.0 is meaningful'
    now that GPT-6.2 Astra at max exists), unless the words say Codex or a reasoning effort without Pro; any other model
    keeps its name, with the effort the words give ('ultra' is reasoning effort max with ultra, sub-agent spawning,
    enabled: the user). Before this the extractor took the cell's first ';'-part, which for some runs is an agent
    path ('/root', 'sites_twistor') or another column (a paper number, a date)."""
    t = " ".join((text or "").split())
    m = MODEL_RE.search(t)
    if not m:
        return ""
    name = " ".join(m.group(1).split())
    if re.match(r"(?i)GPT-?\s?6(?:\.0)?\s*Astra", name) and not re.match(r"(?i)GPT-?\s?6\.[1-9]", name):
        # 27 Nov 2026: 'inherited reasoning effort' (RESEARCH_SA08, SA12, SA22_run2) is the Pro runs' phrase; only a
        # reasoning effort with its value (max, ultra, ...) or Codex marks a run outside Pro mode (as intake_staging.NOT_PRO)
        if re.search(r"(?i)\bpro\b|chatgpt", t) or not re.search(
                r"(?i)codex|reasoning\s+effort\s+(?:max|ultra|xhigh|high|medium|low)\b|\bat\s+max\b", t):
            return "GPT-6.0 Astra (ChatGPT Pro mode)"
        name = "GPT-6.0 Astra"
    e = EFFORT_RE.search(t)
    if not e:
        return name
    eff = e.group(1).lower()
    if name.lower().startswith("claude"):
        return "%s at effort %s" % (name, eff)
    return "%s at reasoning effort %s" % (name, "max with ultra (sub-agent spawning) enabled" if eff == "ultra" else eff)


def model_of(rows, run=""):
    """The run's model: the exact name its check rows' who (or model) cells give most often (canon_model); a run whose rows
    name none takes RUN_MODELS.tsv's (its own attribution), else the fallback."""
    c = collections.Counter(canon_model(r[2] if len(r) > 2 else "") for r in rows)
    c.pop("", None)
    if c:
        return c.most_common(1)[0][0]
    return RUN_MODEL.get(run, FALLBACK_MODEL)


OTHER_RUNS = sorted({r["run"] for r in csv.DictReader(open(os.path.join(DOCS, "field_experts/INTAKE_LEDGER.tsv"), encoding="utf-8"), delimiter="	") if r["kind"] == "research"}, key=len, reverse=True)
FILTER = re.compile(r"(?i)\btang(?![a-z])")  # the 67c name filter: no free-text field that matches it is written
WITHHELD = "(text withheld: it matches the 67c name filter)"
FREE = {"who", "scope", "found", "action", "why", "provenance"}
# the archive's transcription second passes (26 Nov 2026): no results; SR runs are its second readings (blind visual
# transcriptions whose check rows say mathematical validity was not checked)
TRANSCRIPTION = re.compile(r"^(?:SP|IM|DM|SR)\d\d_")
NOT_RESULTS = {"EGA_ES_FINISH", "GRH_ALGORITHMS_FINISH"}  # GRH_ALGORITHMS_FINISH: the 67c paper, read only through its tex_read.py with the tang filter; EGA_ES_FINISH: an edition (the Spanish EGA): Grothendieck-Dieudonne's statements, not our results


def statements_register(folder):
    """The runs' STATEMENTS.tsv registers (26 Nov 2026: FERMAT_SECTIONS, GT_AFTER_H17, NIGHT_AFTER_ALPOGE, HODGE_FINISH,
    CONNES_AFTER_RH, ... at depth <= 3 of the newest folder, outside earlier-checkpoint copies): for each row, its id (tag,
    permanent_tag, permanent_local_tag, local_id or statement_id), the 'file#label' or 'file:label' its locator columns
    name, its depends_on ids and its line. Exact syntax only."""
    base = os.path.join(DOCS, folder)
    out = []
    for cur, dirs, files in os.walk(base):
        relp = os.path.relpath(cur, base)
        if relp != "." and (relp.count(os.sep) >= 3 or "_from_earlier" in relp or
                            any(COPYPAT.search(x) or x.lower() in DRAFT_DIRS for x in relp.split(os.sep))):
            dirs[:] = []
            continue
        if "STATEMENTS.tsv" not in files:
            continue
        p = os.path.join(cur, "STATEMENTS.tsv")
        rows = list(csv.reader(open(p, encoding="utf-8", errors="replace"), delimiter="\t"))
        if not rows:
            continue
        h = [x.strip().lower() for x in rows[0]]
        ci = next((h.index(c) for c in ("tag", "permanent_tag", "permanent_local_tag", "local_id", "statement_id")
                   if c in h), None)
        loc = [h.index(c) for c in ("proof", "paper_statement", "location", "where", "source_file") if c in h]
        dep = h.index("depends_on") if "depends_on" in h else None
        if ci is None or not loc:
            continue
        for n, r in enumerate(rows[1:], 2):
            if len(r) <= ci or not r[ci].strip():
                continue
            hits = []
            for c in loc:
                if c < len(r):
                    hits += re.findall(r"([\w./\-]+\.tex)\s*[#:]\s*([A-Za-z][\w:.\-]*\w)", r[c])
            deps = [x.strip() for x in re.split(r"[;,]\s*", r[dep]) if x.strip()] if dep is not None and dep < len(r) else []
            out.append({"id": r[ci].strip(), "hits": hits, "deps": deps, "path": os.path.relpath(p, DOCS).replace("\\", "/"),
                        "line": n})
    return out


NODEP = re.compile(r"(?i)depend|uses|input|parent|rests|requir|cite|earlier|supersed|replac|predecessor|old_|_old")
NOTAG = re.compile(r"(?i)depend|uses|input|parent|rests|requir|cite")
LOC_HASH = re.compile(r"([\w./\-]+\.tex)\s*[#:]\s*([A-Za-z][\w:.\-]*\w)")  # file.tex#label, file.tex:label
LOC_PAREN = re.compile(r"([\w./\-]+\.tex)\s*\(([^()]*)\)")  # file.tex (label) or file.tex (label;label)
LOC_PREFIX = re.compile(r"^([A-Za-z][\w./\-]*?)(?:\.tex)?\s*:\s+([A-Za-z][\w:.\-]*\w)$")  # 'paper_I: thm:main', 'stem: lab'


def register_aliases(run, folder, tsv, ev_rows, ids, extra, lab_eid, clustered, row_of):
    """26 Nov 2026. The run's registers in any layout (REGISTER.tsv, ROOT_REGISTER.tsv, a CROSSWALK.tsv or STATEMENTS.tsv
    the readers above do not take): a row with a cell that is exactly an id the run's own check rows use and that names no
    entry yet, and whose other cells name exactly one statement of the run, gives that statement the id as an alias, so
    those check rows attach. A cell names a statement by its label alone, 'file.tex#label', 'file.tex:label', 'file.tex
    (label)' or 'folder: label'; a label kept apart (one label in several files) only together with its file or folder.
    Cells under a header naming dependencies, inputs or earlier versions name no statement of the row; ids under a header
    naming dependencies or inputs are not the row's. An id that rows give to two statements is left out. Cases:
    POLISH_ALGEBRAIC_GEOMETRY 'ROOT:A2-equality-normalization-torsor' (CROSSWALK: paper_02, cor:normalized-equality-
    torsor), HODGE_EFFECTIVE 'UNFILED.029' (main.tex#thm:eisenstein-eightfolds), BEYOND_DIRICHLET 'BD-K01' (paper_I:
    thm:main). Exact syntax only; nothing is inferred from prose."""
    known = set()
    for eid_, (sid_, lab_, al_) in ids.items():
        known |= {x for x in [sid_, lab_] + list(al_) if x}
    for xs in extra.values():
        known |= set(xs)
    ctoks = set()
    for _, r in ev_rows:
        if r:
            ctoks |= {x.strip() for x in re.split(r"[;,]", r[0].split(" ")[0]) if x.strip()}
            ctoks |= {x.strip() for x in re.split(r"[;,]", r[0]) if x.strip() and " " not in x.strip()}
    ctoks = {t for t in ctoks if t not in known and t not in lab_eid and t not in clustered
             and t.split(":", 1)[0] not in FOLDERS}
    if not ctoks:
        return 0
    base = os.path.join(DOCS, folder)

    def by_place(lab, fpart):  # the statement with this label whose file (or folder) the cell names
        if lab in lab_eid:
            return {lab_eid[lab]}
        if lab in clustered and fpart:
            f_ = fpart.strip("/").lower()
            c_ = [x for x, fp in clustered[lab] if fp.lower().endswith("/" + f_) or fp.lower().endswith("/" + f_ + ".tex")
                  or ("/%s/" % f_) in "/" + fp.lower()]
            if len(c_) == 1:
                return {c_[0]}
        return set()

    got = collections.defaultdict(set)
    for t in tsv:
        relp = os.path.relpath(t, base)
        if "check_events" in os.path.basename(t).lower() or relp.startswith("..") or \
                any(COPYPAT.search(x) or x.lower() in DRAFT_DIRS or "_from_earlier" in x for x in relp.split(os.sep)[:-1]):
            continue
        try:
            if os.path.getsize(t) > 30000000:
                continue
            with open(t, encoding="utf-8", errors="replace") as f:
                rd = list(csv.reader(f, delimiter="\t"))
        except (OSError, csv.Error):
            continue
        if len(rd) < 2:
            continue
        hdr = [x.strip() for x in rd[0]]
        for r in rd[1:]:
            cells = [(k, c.strip()) for k, c in enumerate(r) if c.strip()]
            tags = {c for k, c in cells if c in ctoks and not (k < len(hdr) and NOTAG.search(hdr[k]))}
            if not tags:
                continue
            folders = [c for k, c in cells if ("/" in c or c.endswith(".tex")) and " " not in c]  # 'weil.tex' too
            cands = set()
            for k, c in cells:
                if c in tags or (k < len(hdr) and NODEP.search(hdr[k])):
                    continue
                if c in lab_eid:
                    cands.add(lab_eid[c])
                elif c in clustered:
                    for fo in folders:
                        cands |= by_place(c, fo)
                for f_, l_ in LOC_HASH.findall(c):
                    cands |= by_place(l_, f_)
                for f_, ls_ in LOC_PAREN.findall(c):
                    labs = [x.strip() for x in re.split(r"[;,]", ls_) if x.strip()]
                    if len(labs) == 1:
                        cands |= by_place(labs[0], f_)
                m_ = LOC_PREFIX.match(c)
                if m_ and not LOC_HASH.search(c):
                    cands |= by_place(m_.group(2), m_.group(1))
            if len(cands) == 1:
                e1 = next(iter(cands))
                for t2 in tags:
                    got[t2].add(e1)
    n = 0
    for t2, es in sorted(got.items()):
        if len(es) == 1:
            eid_ = next(iter(es))
            if eid_ in row_of and "%s:%s" % (run, t2) not in row_of[eid_][4].split(" ; "):
                row_of[eid_][4] += " ; %s:%s" % (run, t2)
            extra[eid_].append(t2)
            n += 1
    return n


# The S6 series' check-event files are cumulative (26 Nov 2026): S6_SERIES_GRIND's CHECK_EVENTS repeats 6,501 events of
# S6_10_PAPERS's, S6_SERIES_PUBLISH's repeats all 7,197 of GRIND's. An event was made on the version of the statement in
# the run that first recorded it, so it is attached there only: a later S6 run skips a row whose event (statement id,
# date, type, outcome start) an earlier S6 run's file records, when some S6 run has that statement (the first file's run
# attaches it, to its own statement or by s6_label to another S6 run's). The same-links between the runs' versions
# (staging/main_s6_labels) carry it to the later versions; counted once, as made.
S6_ORDER = ["S6_01_INVARIANTS", "S6_02_FAMILY", "S6_02_PUSH", "S6_03_CDP", "S6_04_MAPS_MANIFOLDS", "S6_05_ARITHMETIC",
            "S6_06_BLIND", "S6_07_PAPER", "S6_09_PAPERS", "S6_10_PAPERS", "S6_SERIES_GRIND", "S6_SERIES_PUBLISH"]
_s6_first = {}


def ev_header_cols(hd):
    """The columns (id, date, who, type, outcome) of a CHECK_EVENTS header, as one() reads them."""
    pick = lambda names, dflt: next((hd.index(n) for n in names if n in hd), dflt)
    return (pick(("statement_id", "statement id", "id", "statement"), 0), pick(("date", "date_utc"), 1),
            next((k for k, x in enumerate(hd) if x.startswith("who")), 2), pick(("type", "check_type"), 3),
            pick(("outcome", "result", "found", "verdict"), 4))


def ev_key(r):
    """An event's identity across files: statement id, date, type, outcome start (r as one() maps it)."""
    g = lambda k: r[k] if len(r) > k else ""
    return (g(0).split(" ")[0], g(1)[:10], g(3).strip().lower()[:30], " ".join(g(4).split())[:100])


def s6_carried(run):
    """The keys of the events in run's file that an earlier S6 run's file records for a statement that run has."""
    if run not in S6_ORDER:
        return set()
    if not _s6_first:
        _s6_first["_done"] = True
        for r6 in S6_ORDER:
            if r6 not in FOLDERS:
                continue
            try:
                f6 = sorted(FOLDERS[r6])[-1][1]
                ev6 = [t for t in walk(f6)[1] if os.path.basename(t) == "CHECK_EVENTS.tsv"]
            except Exception:
                continue
            if not ev6:
                continue
            with open(ev6[0], encoding="utf-8", errors="replace") as fh:
                rows6 = list(csv.reader(fh, delimiter="\t"))
            if not rows6:
                continue
            cols6 = ev_header_cols([x.strip().lower() for x in rows6[0]])
            for x in rows6[1:]:
                if not x:
                    continue
                m6 = [x[c] if c < len(x) else "" for c in cols6]
                k6 = ev_key(m6)
                sid6 = m6[0].split(" ")[0]
                # the first S6 run whose file records the event, if some S6 run has the statement (its own, or another
                # S6 run's through s6_label in one(): S6_09_PAPERS has no CHECK_EVENTS, so S6_10_PAPERS's file is the
                # first record of S6_09's events, attached to S6_09's statements)
                if k6 not in _s6_first and ("%s:%s" % (r6, sid6) in GLOBAL_RID or
                                            any(e_.split(":")[1] in S6_ORDER for e_ in BARE.get(sid6, ()))):
                    _s6_first[k6] = r6
    pos = S6_ORDER.index(run)
    return {k for k, r6 in _s6_first.items() if k != "_done" and r6 != run and S6_ORDER.index(r6) < pos}


BEGIN_PROOF = re.compile(r"\\begin\{proof\}")
END_PROOF = re.compile(r"\\end\{proof\}")
REF = re.compile(r"\\(?:(?:c|C|auto|Auto|name)?ref|SeriesRef)\*?\{([^{}]*)\}")
# the S6 series records each statement's inputs: \StatementRecord{label}{status}{tag or history}{inputs, as \SeriesRef{...}}
RECORD = re.compile(r"\\StatementRecord\{[^{}]*\}\{[^{}]*\}\{(?:[^{}]|\{[^{}]*\})*\}\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}")
HEADING_P = re.compile(r"\s*\\(?:part|chapter|section|subsection|subsubsection|paragraph)\*?[\[{]")


def proofs_and_refs(run, srcdirs, out, ids, tex):
    """Proofs and what they cite (26 Nov 2026), by exact syntax. The proof of a statement is: the proof environment, or the
    '\\paragraph{Proof.}' paragraph, that follows it after blank lines, comments and labels only; for a heading whose
    section holds its proof, the first proof environment inside its place; or a proof elsewhere whose optional argument
    \\ref's it ('\\begin{proof}[Proof of Theorem~\\ref{thm:x}]'). proof_at is that place. Every \\ref, \\cref, \\Cref,
    \\autoref or \\nameref in the proof to another statement of the run gives a link 'rests_on' (map: the proof cites it);
    a label kept apart as LABEL@file resolves to the one in the proof's own file, else the one in its folder."""
    lab2e = collections.defaultdict(list)
    for eid, (sid, lab, aliases) in ids.items():
        lab2e[lab].append(eid)
        if sid:
            lab2e[sid].append(eid)
    place = {e[0]: e[2] for e in out["ENTRIES.tsv"]}
    fl = {}

    def flines(p):
        if p not in fl:
            try:
                fl[p] = open(os.path.join(DOCS, p), encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                fl[p] = []
        return fl[p]

    def env_end(L, k):  # the \end{proof} closing the \begin{proof} at line k (nesting counted)
        depth = 0
        for j in range(k, min(k + 4000, len(L))):
            depth += len(BEGIN_PROOF.findall(L[j])) - len(END_PROOF.findall(L[j]))
            if depth <= 0:
                return j
        return None

    def para_end(L, k):  # '\paragraph{Proof.}' at k runs to the line before the next heading of paragraph level or higher
        for j in range(k + 1, min(k + 4000, len(L))):
            if HEADING_P.match(L[j]) or re.match(r"\s*\\end\{document\}", L[j]):
                return j - 1
        return min(k + 3999, len(L) - 1)

    span = {}
    for e in out["ENTRIES.tsv"]:
        if not any(e[2].startswith(s_ + "/") for s_ in srcdirs):
            continue  # carried over from an earlier folder
        p_, _, rng = e[2].rpartition(":")
        a_, _, b_ = rng.partition("-")
        if not a_.isdigit():
            continue
        a0, b0 = int(a_), int(b_ or a_)
        L = flines(p_)
        if not L:
            continue
        inside = next((j for j in range(a0, min(b0, len(L))) if BEGIN_PROOF.search(L[j])), None)
        k, n_ = b0, 0
        while k < len(L) and n_ < 8 and (not L[k].strip() or L[k].lstrip().startswith("%")
                                         or re.match(r"\s*\\label\{[^}]*\}\s*$", L[k])):
            k, n_ = k + 1, n_ + 1
        if inside is not None:
            j = env_end(L, inside)
            if j is not None:
                span[e[0]] = (p_, inside + 1, j + 1)
        elif k < len(L) and re.match(r"\s*\\begin\{proof\}", L[k]) and not REF.search(L[k].split("]", 1)[0]):
            j = env_end(L, k)
            if j is not None:
                span[e[0]] = (p_, k + 1, j + 1)
        elif k < len(L) and re.match(r"\s*\\paragraph\*?\{\s*Proof\b", L[k]):
            span[e[0]] = (p_, k + 1, para_end(L, k) + 1)
    # proofs placed elsewhere, naming their statement in the optional argument
    for t in tex:
        p_ = os.path.relpath(t, DOCS).replace("\\", "/")
        L = flines(p_)
        for k, ln in enumerate(L):
            m = re.match(r"\s*\\begin\{proof\}\s*\[(.*)", ln)
            if not m:
                continue
            labs = [x.strip() for r_ in REF.findall(m.group(1).split("]", 1)[0]) for x in r_.split(",")]
            if len(labs) != 1:
                continue
            tg = [x for x in lab2e.get(labs[0], []) if x not in span]
            if len(tg) == 1:
                j = env_end(L, k)
                if j is not None:
                    span[tg[0]] = (p_, k + 1, j + 1)
    got = {(l[0], l[2]) for l in out["LINKS.tsv"] if l[1] == "rests_on"}  # a pair the register already gave is not repeated
    for e in out["ENTRIES.tsv"]:
        # the inputs a statement's own record names (S6 series, \StatementRecord ... {\SeriesRef{...}}), at the statement
        if any(e[2].startswith(s_ + "/") for s_ in srcdirs):
            p0, _, rng0 = e[2].rpartition(":")
            a_, _, b_ = rng0.partition("-")
            if a_.isdigit():
                st_text = " ".join(flines(p0)[int(a_) - 1:int(b_ or a_) + 3])
                for rec in RECORD.findall(st_text):
                    for r_ in REF.findall(rec):
                        for lab in (x.strip() for x in r_.split(",")):
                            tg = [x for x in lab2e.get(lab, []) if x != e[0]]
                            if len(tg) == 1 and (e[0], tg[0]) not in got and (e[0], "rests_on", tg[0]) not in MAIN_LINKS:
                                got.add((e[0], tg[0]))
                                out["LINKS.tsv"].append([e[0], "rests_on", tg[0], "", "its record names \\SeriesRef{%s} "
                                                         "among its inputs" % lab, e[2], BY, D])
        if e[0] not in span:
            continue
        p_, s0, s1 = span[e[0]]
        if not e[5]:
            e[5] = "%s:%d-%d" % (p_, s0, s1)
        text = " ".join(flines(p_)[s0 - 1:s1])
        for r_ in REF.findall(text):
            for lab in (x.strip() for x in r_.split(",")):
                tg = [x for x in lab2e.get(lab, []) if x != e[0]]
                if len(tg) > 1:  # a label kept apart as LABEL@file: the one in the proof's own file, else its folder
                    tg = [x for x in tg if place.get(x, "").rpartition(":")[0] == p_] or \
                         [x for x in tg if place.get(x, "").rpartition(":")[0].rsplit("/", 1)[0] == p_.rsplit("/", 1)[0]]
                if len(tg) != 1 or (e[0], tg[0]) in got or (e[0], "rests_on", tg[0]) in MAIN_LINKS:
                    continue
                got.add((e[0], tg[0]))
                out["LINKS.tsv"].append([e[0], "rests_on", tg[0], "", "its proof cites \\ref{%s}" % lab,
                                         "%s:%d-%d" % (p_, s0, s1), BY, D])


def one(run):
    out = {k: [] for k in H}
    out["XCHECKS"] = []  # check rows on other runs' statements (staging/mech_xrun)
    # a Pro intake filed with the research returns (INTAKE_A, 26 Nov 2026) states no results of its own; its check rows
    # are attached by attach_intake_checks.py, its own rows only
    if run in NOT_RESULTS or re.match(r"^INTAKE_[A-Z0-9]+$", run):
        return None
    cands = sorted(FOLDERS.get(run, []))
    if not cands:
        return None
    stamp, folder = cands[-1]
    if TRANSCRIPTION.match(run):
        # 26 Nov 2026: the SP passes over archive cotes (CW, C13) record their mathematical checks in CHECK_EVENTS.tsv;
        # staging/main_transcription_checks attaches them to the archive pages, so only the other passes keep this to-do
        if not re.match(r"^SP\d+_(?:CW|C13)_", run) and not run.startswith("SR"):  # SR: blind readings, no mathematics
            out["TODO.tsv"].append(["read this transcription second pass's notes (*_notes.md) and CHECK_EVENTS.tsv for "
                                    "mathematical remarks of ours; its folder holds scan drafts, collations and doubts, not "
                                    "results", "E:%s:-" % run, "main", "folder %s" % folder, BY, D])
        return folder, out, 0, 0
    tex, tsv = walk(folder)
    RSTAT = reg_status(folder)  # 27 Nov 2026: the run's register statuses, for 'refuted' events (below)
    tex_all = list(tex)  # every .tex of the folder, for the files the register names (register completion, below)
    # every TeX file of a small source whose main file inputs none of its statement files (26 Nov 2026: ALP_MACHINE's second
    # run, checkpoint 08: ALP_MACHINE.tex is the abstract, the statements are headings in oscillator_sign.tex)
    tex = tex if run in ALL_TEX_RUNS else paper_files(tex, run, os.path.join(DOCS, folder))
    for _x in EXTRA_TEX.get(run, []):  # (above)
        _p = os.path.join(DOCS, folder, _x)
        if os.path.isfile(_p) and os.path.normpath(_p) not in {os.path.normpath(t) for t in tex}:
            tex = list(tex) + [_p]
    srcdirs = [folder]  # the folders this run's statements are read from now
    if run in MULTI_PAPER:  # (above)
        got = {os.path.basename(t) for t in tex if MULTI_PAPER[run].match(os.path.basename(t))}
        for _st, f_ in sorted(FOLDERS.get(run, []), reverse=True):
            if f_ == folder or not os.path.isdir(os.path.join(DOCS, f_)):
                continue
            for name in sorted(os.listdir(os.path.join(DOCS, f_))):
                if MULTI_PAPER[run].match(name) and name not in got:
                    got.add(name)
                    known_ = {os.path.normpath(t) for t in tex}
                    tex = list(tex) + [t for t in paper_files([os.path.join(DOCS, f_, name)], run, os.path.join(DOCS, f_))
                                       if os.path.normpath(t) not in known_]
                    if f_ not in srcdirs:
                        srcdirs.append(f_)
    cw, earlier, cw_file = {}, 0, ""
    cw_earlier = []  # (paper label, paper, [earlier ids]) from crosswalks that map earlier ids to paper labels (below)
    cw_all = collections.defaultdict(list)  # every crosswalk id of a paper statement (26 Nov: GRH-P058 and GRH-P074)
    for t in tsv:
        if os.path.basename(t) == "CROSSWALK.tsv":
            with open(t, encoding="utf-8", errors="replace") as f:
                rd = list(csv.reader(f, delimiter="\t"))
            # 26 Nov 2026: also the layouts with 'permanent_local_tag' / 'permanent_tag' ids (NIGHT_AFTER_ALPOGE,
            # NIGHT_GROTHENDIECK_QUESTIONS) and a 'paper_label' column (VPVNP_WIRE_GEOMETRY); a paper statement given by
            # its printed number ('Proposition2.1') matches no label and is left to the reading layer
            idcol = next((c for c in ("staging_id", "statement_id", "permanent_local_tag", "permanent_tag")
                          if rd and c in rd[0]), None)
            stcol = next((c for c in ("paper_statement", "paper_label") if rd and c in rd[0]), None)
            if rd and stcol and idcol:
                a, b = rd[0].index(idcol), rd[0].index(stcol)
                # only the layouts read before 26 Nov (staging_id or statement_id, with paper_statement) name entries; the
                # ids of the newer layouts are aliases only, so that the entries keep their eids (rebuild 25 renamed 107
                # SPLIT_ZERO_AFTER_FGJM and 166 VPVNP_WIRE_GEOMETRY entries to SZ1-/WG- ids and broke main's links)
                if idcol in ("staging_id", "statement_id") and stcol == "paper_statement":
                    cw.update({r[b].strip(): r[a].strip() for r in rd[1:] if len(r) > max(a, b) and r[a].strip()})
                for r in rd[1:]:
                    if len(r) > max(a, b) and r[a].strip() and r[b].strip() and r[a].strip() not in cw_all[r[b].strip()]:
                        cw_all[r[b].strip()].append(r[a].strip())
                if "earlier_ids" in rd[0]:
                    e_ = rd[0].index("earlier_ids")
                    earlier += sum(1 for r in rd[1:] if len(r) > e_ and r[e_].strip() and "derived in this task" not in r[e_])
                    cw_file = os.path.relpath(t, DOCS).replace("\\", "/")
            # 26 Nov 2026: a crosswalk that gives a paper label with the earlier ids it replaces (POLISH_CRISTAUX: paper,
            # paper_statement 'lem:weighted-kernel; ...', earlier_ids / resolved_register_ids 'lem:B-RD64-weighted-kernel'):
            # the earlier ids that the run's own check rows use become aliases of that label's statement (below)
            if rd and "paper_statement" in rd[0] and ("earlier_ids" in rd[0] or "resolved_register_ids" in rd[0]):
                h_ = rd[0]
                ps_, pp_ = h_.index("paper_statement"), (h_.index("paper") if "paper" in h_ else None)
                ec_ = [h_.index(c) for c in ("earlier_ids", "resolved_register_ids") if c in h_]
                for r in rd[1:]:
                    m_ = re.match(r"\s*([A-Za-z][\w.\-]*:[\w:.\-]*\w)", r[ps_]) if len(r) > ps_ else None
                    if not m_:
                        continue
                    olds = [x.strip() for c in ec_ if c < len(r) for x in re.split(r"[;,]", r[c])
                            if x.strip() and " " not in x.strip()]
                    if olds:
                        cw_earlier.append((m_.group(1), r[pp_].strip() if pp_ is not None and pp_ < len(r) else "", olds))
    regrows = register_rows(folder)  # the run's register: its own list of results and where each is proved (below)
    root_events = [t for t in tsv if os.path.basename(t) == "CHECK_EVENTS.tsv"]
    ev_rows = []
    for t in root_events[:1]:
        with open(t, encoding="utf-8", errors="replace") as f:
            allrows = list(csv.reader(f, delimiter="\t"))
        # 26 Nov 2026: the columns by their header (NIGHT_AFTER_ALPOGE writes 'part' first), as (id, date, who, type,
        # outcome); a file without these names keeps the positions 0-4 it was read with before
        hd = [x.strip().lower() for x in allrows[0]] if allrows else []
        pick = lambda names, dflt: next((hd.index(n) for n in names if n in hd), dflt)
        # 27 Nov 2026: a file without a 'who' column but with 'model' (and 'effort') columns gives those (POLISH_TOPOLOGY_
        # PERIODS: position 2 was its paper number, which became the run's model)
        whoc = next((k for k, x in enumerate(hd) if x.startswith("who")), None)
        modc, effc = pick(("model", "checker_model"), None), pick(("effort",), None)
        cols = (pick(("statement_id", "statement id", "id", "statement"), 0), pick(("date", "date_utc"), 1),
                whoc if whoc is not None else (modc if modc is not None else 2), pick(("type", "check_type"), 3),
                pick(("outcome", "result", "found", "verdict"), 4))
        # 26 Nov 2026: a 'permanent_tags' column names the statements a row checks (VPVNP_WIRE_GEOMETRY: row WG-ES-001
        # checks WG-009), as a sixth cell
        tagc = pick(("permanent_tags", "permanent_tag"), None)
        evc = pick(("evidence",), None)  # 27 Nov 2026: a seventh cell, for reading 'refuted' events (below)
        ev_rows = [(i + 1, [r[c] if c < len(r) else "" for c in cols] +
                    [r[tagc] if tagc is not None and tagc < len(r) else ""] +
                    [r[evc] if evc is not None and evc < len(r) else ""]) for i, r in enumerate(allrows)][1:]
        # the model and effort columns join the who cell (27 Nov 2026: NEG_NIGHT's who is '/root', its model column 'GPT-6
        # Astra Pro'; NIGHT_GROTHENDIECK_QUESTIONS writes 'checker_model'), so canon_model finds the model
        if modc is not None or effc is not None:
            for (i_, rr_), r0 in zip(ev_rows, allrows[1:]):
                add_ = [r0[modc].strip()] if modc is not None and modc != cols[2] and modc < len(r0) and r0[modc].strip() else []
                if effc is not None and effc < len(r0) and r0[effc].strip():
                    add_.append("effort " + r0[effc].strip())
                if add_:
                    rr_[2] = "; ".join(([rr_[2]] if rr_[2].strip() else []) + add_)
    # the ids the run's own records name (its check rows and its crosswalk)
    named = set(cw.values()) | set(cw.keys())
    for _, r in ev_rows:
        if r:
            named |= {x.strip() for x in re.split(r"[;,]", r[0].split(" ")[0]) if x.strip()}
    rows, seen_rows = [], set()
    for r in envs(tex):  # place, env, id, words, src, mark (list_envs.py)
        if (r[0], r[2]) not in seen_rows:
            seen_rows.add((r[0], r[2]))
            rows.append(r + [""] * (7 - len(r)))
    for r in rows:  # an example titled as a refutation is a counterexample, a result (refuting_example)
        if r[2] != "-" and r[1].rstrip("*") == "example" and refuting_example(r[0]):
            r[1] = "counterexample"
    for r in rows:  # 27 Nov 2026: a statement without a label is entered under an id from its kind and text (unlabelled_id)
        if r[2] == "-" and r[1].rstrip("*").lower() not in NOT_STATEMENTS:
            r[2] = unlabelled_id(r)
            r[4] = "text"
    rows = [r for r in rows if r[2] != "-" and r[1] not in NOT_STATEMENTS]
    for r in rows:  # a 'cited' environment quotes an outside result (26 Nov 2026: S6_SERIES_PUBLISH, Viaclovsky's lemmas)
        if r[1].rstrip("*").lower() in ("cited", "citedtheorem", "citedthm", "citedresult"):
            r[5] = "known"
    # an environment carrying the heading's id (as label or as its first argument) is that statement: it wins
    env_ids = {r[2] for r in rows if not r[1].startswith("section")} | {r[6] for r in rows if not r[1].startswith("section") and r[6]}
    rows = [r for r in rows if not (r[1].startswith("section") and r[2] in env_ids)]
    # A heading whose place strictly contains other statements of the run (26 Nov 2026):
    # - exactly one, an environment that opens right under the heading: the same statement; the environment's entry takes
    #   the heading's id as an alias run id (TRACE_DET B-01, GHOSTS C03), and the heading row goes;
    # - otherwise an item with sub-results when the run's own records name its id (ALP_MACHINE AM-R-019, JAC1964 H9-T6);
    # - otherwise a section of the paper, not a statement (RESEARCH_SA21 B.2 with 4 statements, S6_09 C.3 with 24,
    #   MAS_ARTIN PF26: the module on OpenAI's preprint).
    def span(r):
        path, _, rng = r[0].rpartition(":")
        a, _, b = rng.partition("-")
        return path, int(a), int(b or a)
    by_path = collections.defaultdict(list)
    for r in rows:
        by_path[span(r)[0]].append(r)
    lines_of = {}

    def first_content(path, a):
        if path not in lines_of:
            lines_of[path] = open(os.path.join(DOCS, path), encoding="utf-8", errors="replace").read().split("\n")
        ls = lines_of[path]
        k = a  # the line after the heading (1-based a is the heading line)
        while k < len(ls) and (not ls[k].strip() or ls[k].lstrip().startswith("%") or re.match(r"\s*\\label\{[^}]*\}\s*$", ls[k])):
            k += 1
        return k + 1
    heading_alias, drop = {}, set()
    for r in rows:
        if not r[1].startswith("section"):
            continue
        p_, a_, b_ = span(r)
        inner = [x for x in by_path[p_] if x is not r and a_ <= span(x)[1] and span(x)[2] <= b_ and span(x)[1:] != (a_, b_)]
        if not inner:
            continue
        if len(inner) == 1 and not inner[0][1].startswith("section") and first_content(p_, a_) == span(inner[0])[1]:
            heading_alias[(inner[0][0], inner[0][2])] = r[2]
            drop.add((r[0], r[2]))
        elif r[2] not in named:
            drop.add((r[0], r[2]))
    rows = [r for r in rows if (r[0], r[2]) not in drop]
    single_ids = {r[2] for r in rows if r[1] != "section-pair"}  # a heading 'ID and ID:' yields only ids found nowhere else
    rows = [r for r in rows if not (r[1] == "section-pair" and r[2] in single_ids)]
    # a heading 'B.2. Title' is a section number, not a statement, when the run numbers statements B.2.x (S6_02: B.2.1)
    all_ids = {r[2] for r in rows} | {r[6] for r in rows if r[6]}
    # an argument id is an alias when it names one label only (the same theorem copied into two files is one label: K17's
    # [K17-P2-MOMENT]\label{thm:pro2-kernel} in K17.tex and evidence/work/pro2_section.tex, 26 Nov)
    arg_labs = collections.defaultdict(set)
    for r in rows:
        if r[6] and r[6] != r[2]:
            arg_labs[r[6]].add(r[2])
    argcount = {k: len(v) for k, v in arg_labs.items()}
    rows = [r for r in rows if not (r[1] == "section" and re.search(r"\{\s*" + re.escape(r[2]) + r"[.:]\s", r[3])
                                    and any(x.startswith(r[2] + ".") for x in all_ids))]
    model = model_of([r for _, r in ev_rows], run)
    if model == FALLBACK_MODEL and run in RUN_MODEL:
        model = RUN_MODEL[run]
    prov ="ours: %s %s (%s)" % (run, folder.rsplit("/", 1)[-1].replace(run + "_", "").replace("_unzipped", ""), model)
    known = "known: marked Known, or quoted in a 'cited' environment, by the run itself, %s %s" % (
        run, folder.rsplit("/", 1)[-1].replace(run + "_", "").replace("_unzipped", ""))
    # One entry per id (26 Nov 2026). An id that occurs in several files of the run: a run id (heading, first argument,
    # crosswalk id) is one item, so one entry; a \label is one entry when its statement text is the same in every place
    # (a paper included twice, a copy), and otherwise one entry per distinct text (LABEL@file), with no check row
    # attached to any of them, since the row cannot say which one it means. The primary place is the first in the paper's
    # reading order (paper_files); the other places go to also_at.
    rank = {os.path.relpath(p, DOCS).replace("\\", "/"): i for i, p in enumerate(tex)}
    cache = {}

    def norm_text(place):
        path, _, rng = place.rpartition(":")
        if path not in cache:
            cache[path] = open(os.path.join(DOCS, path), encoding="utf-8", errors="replace").read().split("\n")
        a, _, b = rng.partition("-")
        t = " ".join(cache[path][int(a) - 1:int(b or a)])
        t = re.sub(r"\\label\{[^}]*\}", "", t)
        t = re.sub(r"^\s*\\begin\{[^}]*\}\*?(\[[^\]]*\])?", "", t)
        return " ".join(t.split())

    groups = collections.OrderedDict()
    for r in rows:
        groups.setdefault(r[2], []).append(r)
    # the register's id is an alias of the statement whose LaTeX label its where_proved names, when it names exactly one
    # (26 Nov 2026: PRETOT 'LaTeX label A:projective', TOTEX 'TOTEX_paper.tex, label A:R1', TOTEX2 'sections/x.tex
    # [A:main]', FREX 'sections/A.tex (A:coinvariants)', CYCLOTOMIC_KERNEL 'paper.tex; res:A1'); only labels (with a colon,
    # or written 'label X') count, since a bare id there is usually a dependency; a label named by two rows gives no alias
    by_lab = collections.defaultdict(set)
    for r in regrows:
        w = r["where"]
        toks = {t for t in re.findall(r"[A-Za-z][\w:.\-]*\w", w) if ":" in t and t in groups and t != r["id"]}
        toks |= {t for t in re.findall(r"(?i)\blabel\s+([A-Za-z][\w:.\-]*\w)", w) if t in groups and t != r["id"]}
        if len(toks) == 1 and not re.search(r"(?i)\blabels\b", w):
            by_lab[toks.pop()].add(r["id"])
    reg = {lab: next(iter(x)) for lab, x in by_lab.items() if len(x) == 1}
    ids, used, ambiguous = {}, set(), []
    foreign_ = []  # statements labelled with another run's entry id (restated copies; 26 Nov 2026, CLOSING_UP_PVSNP)
    clustered = collections.defaultdict(list)  # a label kept apart as LABEL@file -> [(eid, its file)] (registers, checks)
    prev_at = {}  # (label, file path inside the run folder) -> the key of an earlier LABEL@file entry (below)
    prev_stamp = {}
    for r_ in PREV.get(run, []):
        k_ = r_[0].split(":", 2)[2] if r_[0].count(":") >= 2 else ""
        if "@" in k_:
            # 26 Nov 2026: the path without the run's inner checkpoint folder (POLISH_CRISTAUX_checkpoint_45/ became
            # POLISH_CRISTAUX_checkpoint_50/ and gave 24 statements a second eid); of two earlier entries at one such path
            # the one in the newest folder keeps its key
            ik_ = (k_.split("@", 1)[0], inner_path(r_[2].rpartition(":")[0].split("_unzipped/", 1)[-1]))
            st_ = (re.search(r"_(\d{8}T\d{4}Z)_unzipped/", r_[2]) or re.search(r"()", "")).group(1)
            if ik_ not in prev_at or st_ >= prev_stamp[ik_]:
                prev_at[ik_], prev_stamp[ik_] = k_, st_
    for lab, rs in groups.items():
        sid = cw.get(lab, "")
        if len(rs) == 1 or sid or all(r[4] in ("arg", "head") for r in rs):
            clusters = [rs]
        else:
            byt = collections.OrderedDict()
            for r in rs:
                byt.setdefault(norm_text(r[0]), []).append(r)
            clusters = list(byt.values())
        if len(clusters) > 1:
            ambiguous.append(lab)
        clusters = [sorted(c, key=lambda r: (rank.get(r[0].rsplit(":", 1)[0], 10 ** 6),
                                             int(r[0].rsplit(":", 1)[1].split("-")[0]))) for c in clusters]
        # A LABEL@file entry keeps its eid across folders (26 Nov 2026): the cluster whose primary file has the same path
        # inside the run folder as an earlier LABEL@file entry of this label takes that entry's key, before any other key
        # is given (SPLIT_ZERO_AFTER_FGJM thm:main@main was paper 1's theorem at checkpoint 30 and became paper 4's copy in a
        # snapshot folder at checkpoint 50, since the suffix went to the first cluster in reading order)
        keys = [None] * len(clusters)
        if len(clusters) > 1:
            for k_, c in enumerate(clusters):
                pk = prev_at.get((lab, inner_path(c[0][0].rsplit(":", 1)[0].split("_unzipped/", 1)[-1])))
                if pk and "E:%s:%s" % (run, pk) not in used and pk not in keys:
                    keys[k_] = pk
        for k_, c in enumerate(clusters):
            prim = c[0]
            key = sid or lab
            if len(clusters) > 1 and keys[k_]:
                key = keys[k_]
            elif len(clusters) > 1:
                fpath = prim[0].rsplit(":", 1)[0]
                key = "%s@%s" % (lab, os.path.basename(fpath)[:-4])
                if "E:%s:%s" % (run, re.sub(r"\s+", "_", key)) in used or key in keys:
                    key = "%s@%s" % (lab, re.sub(r"[^A-Za-z0-9_.-]", "_", inner_path(fpath.split("_unzipped/", 1)[-1])[:-4]))
            # a label that is already an index id (26 Nov 2026: CLOSING_UP_PVSNP labels its statements as the index format
            # asks, \label{E:CLOSING_UP_PVSNP:square-quad-defect}, and restates earlier runs' statements under their ids,
            # \label{E:COUNTING_VARIETIES:CV-THM-MAIN}; rebuild 52 made 123 doubled ids E:RUN:E:RUN2:x of them): the run's own
            # id is the eid as written; another run's id is that run's statement restated, not a new entry of this run (its
            # place becomes that entry's also_at through the run's own index tables, intake_staging.py, or by reading)
            full_ = re.match(r"^E:([A-Za-z0-9_-]+):(\S+)$", key)
            if full_ and full_.group(1) != run:
                foreign_.append((key, prim[0]))
                continue
            eid = key if full_ else "E:%s:%s" % (run, re.sub(r"\s+", "_", key))
            if eid in used:
                continue
            used.add(eid)
            if len(clusters) > 1:
                clustered[lab].append((eid, prim[0].rsplit(":", 1)[0]))
            # the run's own id written as the first argument next to a \label: an alias, when no other statement has it
            alias = prim[6] if prim[6] and prim[6] != lab and argcount.get(prim[6]) == 1 and prim[6] not in groups else ""
            halias = heading_alias.get((prim[0], prim[2]), "")  # the run's id from the heading right above it
            halias = halias if halias and halias not in groups and halias not in (lab, alias) else ""
            ralias = reg.get(lab, "") if len(clusters) == 1 else ""  # the register's id for this label (above)
            ralias = ralias if ralias and ralias not in groups and ralias not in (lab, alias, halias, sid) else ""
            aliases = [x for x in (alias, halias, ralias) if x]
            # the statement's further labels (list_envs.py's eighth column, 26 Nov 2026): aliases, unless a label of
            # another statement of the run
            aliases += [x for x in (prim[7].split(",") if len(prim) > 7 else []) if x and x != lab and x not in aliases
                        and x not in groups]
            if len(clusters) == 1:  # the other crosswalk ids of the same paper statement
                aliases += [x for x in cw_all.get(lab, []) if x != sid and x not in aliases and x not in groups and x != lab]
            if len(clusters) == 1:
                ids[eid] = (sid, lab, aliases)
            run_ids = " ; ".join(x for x in ["%s:%s" % (run, sid) if sid else "", "%s:%s" % (run, lab)] +
                                 ["%s:%s" % (run, x) for x in aliases] if x)
            e2 = prim[1][len("section-"):] if prim[1].startswith("section-") else prim[1]  # 'Theorem D.2.26 (...)' headings
            k2 = "conjecture" if prim[5] == "open" else kind_of(e2)
            k2 = k2 if k2 in ("theorem", "proposition", "lemma", "corollary", "computation", "counterexample", "construction",
                              "conjecture", "claim") else "claim"
            also = " ; ".join(r[0] for r in c[1:])
            out["ENTRIES.tsv"].append([eid, k2, prim[0], also, run_ids, "", "", "", known if prim[5] == "known" else prov, BY, D])
    if foreign_ and not any(os.path.isdir(os.path.join(dp_, "INDEX_STAGING")) for dp_, _d, _f in
                            os.walk(os.path.join(DOCS, folder)) if "_from_earlier_checkpoints" not in dp_):
        out["TODO.tsv"].append(["record the %d statements of this run labelled with other runs' entry ids (restated copies, "
                                "e.g. %s at %s) as also_at of those entries" % (len(foreign_), foreign_[0][0], foreign_[0][1]),
                                "E:%s:-" % run, "reading layer", "the run has no INDEX_STAGING of its own to take in", BY, D])
    if ambiguous:
        out["TODO.tsv"].append(["%d labels of this run name different statements in different files (kept apart as "
                                "LABEL@file, e.g. %s); no check row naming them is attached: attach each row to the "
                                "statement it means" % (len(ambiguous), ", ".join(ambiguous[:4])), "E:%s:-" % run,
                                "reading layer", "exact: the same label with different statement texts", BY, D])
    # Register completion (26 Nov 2026). Every row of the run's register whose id no entry carries yet (2,371 of 11,875
    # register ids were missing in rebuild 17: statements in the runs' agent and work folders, environments and headings
    # the extractor does not know, registers that point by line). In this order:
    # (1) where_proved gives 'file.tex:LINE' and one entry's place covers that line: the id is an alias of that entry;
    # (2) where_proved names .tex files of the folder (any folder but the earlier-checkpoint copies): a statement there
    #     carrying the id as its own id or first argument is entered at its place;
    # (3) otherwise the entry is the register row itself, at its lines in the CSV (the row states the result).
    # Definitions, notations and remarks stay out, as everywhere in the index.
    extra = collections.defaultdict(list)
    have = {x.split(":", 1)[1] for e in out["ENTRIES.tsv"] for x in e[4].split(" ; ") if ":" in x}
    pending = [r for r in regrows if r["id"] not in have and not REG_SKIP_ID.match(r["id"])
               and not REG_SKIP_STATUS.match(r["status"].lower())]
    placed = {"line": 0, "file": 0, "register row": 0}
    if pending:
        by_place = collections.defaultdict(list)
        for e in out["ENTRIES.tsv"]:
            p_, _, rng = e[2].rpartition(":")
            a_, _, b_ = rng.partition("-")
            if a_.isdigit():
                by_place[p_].append((int(a_), int(b_ or a_), e))
        rest = []
        for r in pending:
            m_ = re.search(r"([\w./\-]+\.tex):(\d+)", r["where"])
            hit = []
            if m_:
                suf, ln_ = m_.group(1).replace("\\", "/"), int(m_.group(2))
                for p_, lst in by_place.items():
                    if p_ == suf or p_.endswith("/" + suf):
                        hit += [e for a_, b_, e in lst if a_ <= ln_ <= b_]
            if len(hit) == 1:
                hit[0][4] = hit[0][4] + " ; %s:%s" % (run, r["id"])
                extra[hit[0][0]].append(r["id"])
                placed["line"] += 1
            else:
                rest.append(r)
        names = {n.replace("\\", "/") for r in rest for n in re.findall(r"([\w./\-]+\.tex)", r["where"])}
        files = []
        for f_ in tex_all:
            fr = os.path.relpath(f_, os.path.join(DOCS, folder)).replace("\\", "/")
            if "_from_earlier" in fr or COPYPAT.search(fr.rsplit("/", 1)[0] if "/" in fr else ""):
                continue
            if any(fr == n or fr.endswith("/" + n) for n in names):
                files.append(f_)
        found = {}
        want = {r["id"] for r in rest}
        for f_ in sorted(set(files)):
            for k_, place in opened_statements(f_, want).items():
                found.setdefault(k_, [place])
        for r in rest:
            eid = "E:%s:%s" % (run, re.sub(r"\s+", "_", r["id"]))
            if eid in used:
                continue
            used.add(eid)
            st = r["status"].lower()
            kind = "conjecture" if st.startswith(("open", "unresolved", "undecided", "conjecture")) else "claim"
            pv = known if st.startswith("known") else prov
            x = found.get(r["id"])
            if x:
                out["ENTRIES.tsv"].append([eid, kind, x[0], "", "%s:%s" % (run, r["id"]), "", "", "", pv, BY, D])
                placed["file"] += 1
            else:
                out["ENTRIES.tsv"].append([eid, kind, "%s:%d-%d" % (r["path"], r["a"], r["b"]), "", "%s:%s" % (run, r["id"]),
                                           "", "", "", pv + " (placed at the run's register row: the statement was not "
                                           "found in the TeX by the extractor)", BY, D])
                placed["register row"] += 1
            extra[eid].append(r["id"])
        if placed["register row"]:
            out["TODO.tsv"].append(["%d statements of this run are placed at its register rows (%s): find each one's TeX place "
                                    "and enter it as also_at" % (placed["register row"], regrows[0]["path"]),
                                    "E:%s:-" % run, "reading layer", "register completion of the extractor, %s" % placed,
                                    BY, D])
    # The run's STATEMENTS.tsv registers (26 Nov 2026; statements_register above): a row whose locator names one statement
    # of the run ('file#label', the label's own entry, or among a label kept apart the one in that file) gives that entry
    # its id as an alias, so check rows naming the id attach; its depends_on ids that resolve so give 'rests_on' links.
    row_of = {e[0]: e for e in out["ENTRIES.tsv"]}
    lab_eid = {}
    for eid_, (sid_, lab_, al_) in ids.items():
        lab_eid.setdefault(lab_, eid_)
    tag_eid, reg_rows = {}, statements_register(folder)
    for rr in reg_rows:
        cands = set()
        for f_, lab_ in rr["hits"]:
            if lab_ in lab_eid:
                cands.add(lab_eid[lab_])
            elif lab_ in clustered:
                c_ = [x for x, fp in clustered[lab_] if fp.endswith("/" + f_) or fp == f_]
                if len(c_) == 1:
                    cands.add(c_[0])
        if len(cands) == 1:
            eid_ = cands.pop()
            tag_eid[rr["id"]] = eid_
            if eid_ in row_of and "%s:%s" % (run, rr["id"]) not in row_of[eid_][4].split(" ; "):
                row_of[eid_][4] += " ; %s:%s" % (run, rr["id"])
            extra[eid_].append(rr["id"])
    # the crosswalks' earlier ids (above) that the run's own check rows use: aliases of the paper label's statement, the one
    # in the row's paper folder when the label is kept apart
    for lab_, paper_, olds in cw_earlier:
        if lab_ in lab_eid:
            eid_ = lab_eid[lab_]
        else:
            c_ = [x for x, fp in clustered.get(lab_, []) if paper_ and "/%s/" % paper_.lower() in "/" + fp.lower()]
            eid_ = c_[0] if len(c_) == 1 else None
        if not eid_:
            continue
        for o_ in olds:
            if o_ in named and o_ != lab_ and o_ not in lab_eid and o_ not in clustered:
                if eid_ in row_of and "%s:%s" % (run, o_) not in row_of[eid_][4].split(" ; "):
                    row_of[eid_][4] += " ; %s:%s" % (run, o_)
                extra[eid_].append(o_)
    register_aliases(run, folder, tsv, ev_rows, ids, extra, lab_eid, clustered, row_of)
    for eid_ in row_of:  # main's aliases of this run's current entries (MAIN_RIDS above)
        for x_ in sorted(MAIN_RIDS.get(eid_, ())):
            if x_.startswith(run + ":") and x_.split(":", 1)[1] not in extra[eid_]:
                extra[eid_].append(x_.split(":", 1)[1])
    for rr in reg_rows:
        a_ = tag_eid.get(rr["id"])
        for d_ in rr["deps"]:
            b_ = tag_eid.get(d_)
            if a_ and b_ and a_ != b_ and (a_, "rests_on", b_) not in MAIN_LINKS:
                out["LINKS.tsv"].append([a_, "rests_on", b_, "", "its register row lists %s under depends_on" % d_,
                                         "%s:%d" % (rr["path"], rr["line"]), BY, D])
    # the carry-over (above): this run's earlier entries that the newest folder no longer yields
    now = {e[0] for e in out["ENTRIES.tsv"]}
    current = set(now)
    carried, lost, copies_dropped = [], [], []
    for r in PREV.get(run, []):
        if r[0] in now:
            continue
        p_ = r[2].rpartition(":")[0]
        if r[2].startswith("cite:") or not os.path.isfile(os.path.join(DOCS, p_)):
            lost.append(r[0])
            continue
        # an entry read from a folder the rules now treat as a copy or draft was the extractor's mistake: not carried
        if any(x.lower() in DRAFT_DIRS or COPYPAT.search(x) for x in p_.split("_unzipped/", 1)[-1].split("/")[:-1]):
            copies_dropped.append(r[0])
            continue
        # so was a doubled id E:RUN:E:RUN2:x, a label that is already an index id (26 Nov 2026, above): not carried
        if re.match(r"^E:%s:E:[A-Za-z0-9_-]+:\S+$" % re.escape(run), r[0]):
            copies_dropped.append(r[0])
            continue
        out["ENTRIES.tsv"].append(r[:9] + [BY, r[10]])
        now.add(r[0])
        if not any(r[2].startswith(s_ + "/") for s_ in srcdirs):  # one of the current folders: a heading now a section
            carried.append(r[0])
        extra[r[0]] += [x.split(":", 1)[1] for x in r[4].split(" ; ") if x.startswith(run + ":")]
    # read: linked (same, sharpens, ...) to a current entry, or checked 'withdrawn in a newer folder ...' by a reading
    unread = [e for e in carried if not (ADJ[e] & current) and e not in WITHDRAWN]
    if unread:
        out["TODO.tsv"].append(["read what became of %d statements of an earlier folder of this run that its newest folder "
                                "(%s) no longer yields, carried over at their old places: withdrawn, relabelled or moved; "
                                "link a relabelled one 'same' to its new entry" % (len(unread), folder.rsplit("/", 1)[-1]),
                                "E:%s:-" % run, "reading layer", "carried over: %s" % ", ".join(unread[:8]), BY, D])
    if copies_dropped:
        print("%-34s entries read from copy folders, dropped: %d (%s)" % (run, len(copies_dropped),
                                                                          ", ".join(copies_dropped[:3])))
    if lost:
        out["TODO.tsv"].append(["find %d statements of an earlier folder of this run whose file is gone (the entries left "
                                "the index): %s" % (len(lost), ", ".join(lost[:8])), "E:%s:-" % run, "main",
                                "the carry-over found no file at their places", BY, D])
    for e in out["ENTRIES.tsv"]:  # a paper read from an older folder (MULTI_PAPER): its own folder in the provenance
        s_ = next((s_ for s_ in srcdirs[1:] if e[2].startswith(s_ + "/")), None)
        if s_:
            lab_ = lambda f: f.rsplit("/", 1)[-1].replace(run + "_", "").replace("_unzipped", "")
            e[8] = e[8].replace(lab_(folder), lab_(s_))
    proofs_and_refs(run, srcdirs, out, ids, tex)
    match = {}
    for eid, (sid, lab, aliases) in ids.items():
        for k in [sid, lab, "%s:%s" % (run, sid) if sid else None, "%s:%s" % (run, lab)] + aliases + \
                 ["%s:%s" % (run, x) for x in aliases]:
            if k:
                match[k] = eid
    for eid, xs in extra.items():
        for x in xs:
            match.setdefault(x, eid)
            match.setdefault("%s:%s" % (run, x), eid)
    evf = os.path.relpath(root_events[0], DOCS).replace("\\", "/") if root_events else ""
    part_of = {}  # a check id naming a part of a statement -> the part's name (below)
    own_pfx = {re.match(r"[A-Za-z][A-Za-z\-]*", x).group(0) for v in ids.values() for x in [v[0], v[1]] + list(v[2])
               if x and re.match(r"[A-Za-z]", x)}
    blob_, bare_named = [], set()

    def xbare(t):
        """Another run's statement named by its bare id (26 Nov 2026: MAS_ARTIN's full checks of GRH_NIGHT 'MT-S504'..):
        a hyphenated id with a letter and a digit, no id of this run, whose letter prefix is no prefix of this run's own
        ids, carried by exactly one other run, which this run's own files name (CONNES_AFTER_RH's own EX-01..07, not in
        the index, would otherwise attach to VPVNP_HINGE's EX-01; BEYOND_DIRICHLET's own CA-002 to CONNES_AFTER_RH's)."""
        if t in match:
            return True
        if ":" in t or "-" not in t or not re.search(r"\d", t) or not re.match(r"[A-Za-z]", t):
            return False
        if re.match(r"[A-Za-z][A-Za-z\-]*", t).group(0) in own_pfx:
            return False
        tg_ = {e_ for e_ in BARE.get(t, ()) if not e_.startswith("E:%s:" % run)}
        if len(tg_) != 1:
            return False
        e_ = next(iter(tg_))
        if not blob_:  # read once, when a bare id of another run first needs it; TeX writes RUN\_NAME
            txt_ = []
            for f_ in tex + tsv:
                try:
                    with open(f_, encoding="utf-8", errors="replace") as fh_:
                        txt_.append(fh_.read().replace("\\_", "_"))
                except OSError:
                    pass
            blob_.append("\n".join(txt_))
        if not re.search(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9])" % re.escape(e_.split(":")[1]), blob_[0]):
            return False
        match[t] = e_
        bare_named.add(t)
        return True
    carried_s6 = s6_carried(run)  # the S6 events this run's file repeats from an earlier S6 run's file (s6_carried)
    n_carried = 0
    s6_named = set()

    def s6_label(t):
        """In an S6 run, a label of another S6 run's statement (26 Nov 2026: S6_SERIES_PUBLISH's checks of Paper I-V labels
        of S6_SERIES_GRIND, S6_10_PAPERS, S6_09_PAPERS, e.g. 'ari:C.1.3' = I.5.3): the statement of the run carrying it,
        or, when several S6 runs carry it, the one main's S6-label slice made the 'same' target of the others."""
        if run not in S6_ORDER or t in match:
            return t in match
        cand = {e_ for e_ in BARE.get(t, ()) if e_.split(":")[1] in S6_ORDER and not e_.startswith("E:%s:" % run)}
        if not cand:
            return False
        canon = [e_ for e_ in cand if not any((e_, "same", x_) in MAIN_LINKS for x_ in cand)]
        pick = next(iter(cand)) if len(cand) == 1 else (canon[0] if len(canon) == 1 else None)
        if not pick:
            return False
        match[t] = pick
        s6_named.add(t)
        return True
    for i, r in ev_rows:
        if not r:
            continue
        if carried_s6 and ev_key(r) in carried_s6:
            n_carried += 1
            continue
        # every ';'- or ','-separated part of the id cell that has no space (26 Nov 2026: 'paper12:thm:main;
        # paper12:thm:conditional' kept only its first id)
        toks = [x.strip() for x in re.split(r"[;,]", r[0].split(" ")[0]) if x.strip()]  # the first word (the old reading)
        toks += [x.strip() for x in re.split(r"[;,]", r[0]) if x.strip() and " " not in x.strip() and x.strip() not in toks]
        toks += [x.strip() for x in re.split(r"[;,]", r[5] if len(r) > 5 else "") if x.strip() and x.strip() not in toks]
        hit = set()  # one check row per entry, whichever of the row's ids names it
        for tok in list(toks):
            # a label qualified by its paper (26 Nov 2026: POLISH_CRISTAUX 'paper12:thm:main') names the one statement of
            # a label kept apart whose file lies in that paper's folder
            if tok not in match and ":" in tok:
                pre_, lab_ = tok.split(":", 1)
                c_ = [x for x, fp in clustered.get(lab_, []) if "/%s/" % pre_.lower() in "/" + fp.lower()]
                if len(c_) == 1:
                    match[tok] = c_[0]
                # another run's statement named as 'RUN:ID' (26 Nov 2026: MAS_ARTIN rechecking ALPOGE_BRIDGES:AQ-136-...)
                elif pre_ != run and pre_ in FOLDERS and tok in GLOBAL_RID:
                    match[tok] = GLOBAL_RID[tok]
            if tok not in match:
                xbare(tok)
            if tok not in match:
                s6_label(tok)
            # a part of one statement: the statement's id, then '.', '-' or ':' and a part name (26 Nov 2026: AN_GRH
            # 'A05.Step4', 'A08-EGA-INPUT'; ALP_MACHINE 'ALP-LIFT-06:numerics'), unless the rest begins with another id
            if tok not in match:
                for i_ in range(len(tok) - 1, 1, -1):
                    if tok[i_] in ".:-" and re.search(r"\d", tok[:i_]) and (tok[:i_] in match or xbare(tok[:i_])):
                        rest_ = tok[i_ + 1:]
                        if re.match(r"[A-Za-z]", rest_) and not re.match(r"[A-Z]{1,4}\d+[a-z]?(?:$|[.:\-])", rest_):
                            match[tok] = match[tok[:i_]]
                            part_of[tok] = rest_
                            if tok[:i_] in bare_named:
                                bare_named.add(tok)
                        break
        for tok in toks:
            if tok in match and match[tok] not in hit:
                hit.add(match[tok])
                typ, pre = rtype(r[3] if len(r) > 3 else "")
                # 27 Nov 2026: a 'refuted' event that reaches the run's correct statement is the refutation of a source
                # claim, not of this statement, when the run's register marks the id proved (SPLIT_ZERO_AFTER_FGJM SZ1-041:
                # Gemini's thm:pythagorean_S refuted), when its outcome names this statement as the refinement ('refuted,
                # with refined statement in prop:contracted-presentation'), or when its evidence names a source outside
                # the run's papers and the id is not this statement's own label (SZ1-036: the corpus's associator package)
                if typ == "refuted":
                    e_ = match[tok]
                    own_ = e_.split(":", 2)[2].split("@")[0] if e_.count(":") >= 2 else ""
                    if (run, own_) in READ_IN_PLACE:
                        # 27 Nov 2026: main read the indexed text as the corrected statement; the run's refutation is of
                        # an earlier printed form, kept as its own entry (staging/main_s6_changed_20261127)
                        typ, pre = "other", ("the run's refutation of an earlier printed form of this statement, which the "
                                             "run corrected in place (%s): " % READ_IN_PLACE[(run, own_)])
                if typ == "refuted":
                    st_ = RSTAT.get(tok, "")
                    out_, evd_ = (r[4] if len(r) > 4 else ""), (r[6] if len(r) > 6 else "")
                    ref_ = re.findall(r"(?i)refine(?:d statement(?:\s+in)?|d as|ment)\s+([A-Za-z][\w:.\-]*\w)", out_)
                    why_ = ("its register marks the id '%s'" % " ".join(st_.split())[:50]
                            if re.match(r"(?i)\s*(proved|proven|independently|verified)", st_) else
                            "its outcome names this statement as the refinement"
                            if any(x == own_ or lab_eid.get(x) == e_ or x in extra.get(e_, []) for x in ref_) else
                            "its evidence names a source outside the run's papers, which the run refined"
                            if tok != own_ and re.search(r"(?i)(^|[\s;/])(ours|source|literature)/|consult|gemini", evd_)
                            and re.search(r"(?i)refine", out_) else "its register marks the id '%s', a record of a refuted claim the run places in this "
                                 "statement" % " ".join(st_.split())[:50]
                            if tok != own_ and re.match(r"(?i)\s*refut", st_) else "")
                    # 27 Nov 2026: a refutation of a step of the statement's proof or of an intermediate claim, whose outcome
                    # says the statement's conclusion stands (S6_SERIES_PUBLISH checkpoint 140: maps:src:B.6.24 'Its zero
                    # oriented-return conclusion stands', B.6.19, D.2.15, D.2.53 'All theorem conclusions stand', B.6.31
                    # 'The owner proposition remains proved'): the statement is not refuted, whether or not the run's text
                    # pass has applied the repair. A refuted clause of the statement itself, refined under the same id
                    # but not yet applied in the text the index holds (Paper III is read at checkpoint 116), stays
                    # 'refuted'; so does a refinement under another id ('Refined id night:P4R.13:elliptic-components').
                    if not why_ and re.search(r"(?i)\bconclusions?\s+(?:stands?|remains?\s+(?:true|proved|valid))\b|"
                                              r"\b(?:owner|current|main)\s+(?:proposition|theorem|lemma|statement)\s+"
                                              r"remains?\s+proved\b", out_):
                        why_ = "STANDS"
                    if why_ == "STANDS":
                        typ, pre = "other", ("the run's refutation of a step of this statement's proof or of an intermediate "
                                             "claim; its outcome says the statement's conclusion stands: ")
                    elif why_:
                        typ, pre = "other", ("the run's refutation of a source claim, recorded under this statement, the "
                                             "run's refinement or correct form (%s): " % why_)
                # 27 Nov 2026: the exact model first (canon_model, else the run's), then the run's own words for who checked
                raw_ = " ".join((r[2] if len(r) > 2 else "").split())[:110]
                who = (canon_model(raw_) or model) + ("; the run's record: %s" % raw_ if raw_ else "") + " (run %s)" % run
                dm = re.search(r"20\d\d-\d\d-\d\d", r[1] if len(r) > 1 else "")
                scope_ = pre + "the run's own check row " + r[0][:70]
                into = "CHECKS.tsv"
                if not match[tok].startswith("E:%s:" % run):
                    # a row on another run's statement goes to staging/mech_xrun, merged after every run's entries (26 Nov
                    # 2026: in the run's own folder it failed the merge before that run's entries were back, rebuild 37),
                    # also when it names a part of that statement
                    scope_ = pre + "%s's check row %s of another run's statement%s" % (
                        run, r[0][:70], " (named by its bare id)" if tok in bare_named else
                        (" (an earlier S6 paper's label)" if tok in s6_named else ""))
                    into = "XCHECKS"
                if tok in part_of:
                    scope_ += " (a part of the statement: %s)" % part_of[tok][:60]
                out[into].append([match[tok], dm.group(0) if dm else D, who, typ, scope_,
                                  cut((r[4] if len(r) > 4 else "") or "-"), "%s:%d" % (evf, i), BY])
    if n_carried:
        print("%-34s S6 events repeated from an earlier S6 run's file, attached there only: %d" % (run, n_carried))
    if earlier:
        out["TODO.tsv"].append(["read the %d statements whose CROSSWALK row names earlier ids in other runs, and record "
                                "the same-result (or sharpens) links that hold" % earlier, "E:%s:-" % run, "reading layer",
                                "candidates only: %s, column earlier_ids" % cw_file, BY, D])
    # 27 Nov 2026: a run whose statements come in through its own index tables (intake_staging.py's staging/main_ret_<run>,
    # the dossiers and SA runs, which write no labelled TeX statement) needs no to-do to find them
    _ret = os.path.join(HERE, "staging", "main_ret_" + re.sub(r"[^a-z0-9]+", "_", run.lower()).strip("_"), "ENTRIES.tsv")
    _has_ret = os.path.exists(_ret) and sum(1 for _ in open(_ret, encoding="utf-8")) > 1
    if not out["ENTRIES.tsv"] and not _has_ret:
        out["TODO.tsv"].append(["find the statements of this run (no labelled TeX statement in its newest folder)",
                                "E:%s:-" % run, "main", "folder %s, %d tex files" % (folder, len(tex)), BY, D])
    # the areas of the run's papers (AREA_MAP.tsv, main's reading of their titles and headings, 26 Nov 2026): the first
    # rule of the run whose path pattern the statement's file matches gives its areas, added to 'questions'. A pattern is
    # searched in 'path#run_ids', so a rule can also select by the run's own ids where one file mixes topics (26 Nov 2026:
    # NEG_NIGHT's parts are ordered by how far each finding is checked, its topics by the id: NN-A, NN-C, NN-S, NN-G)
    for e in out["ENTRIES.tsv"]:
        rel_ = e[2].rpartition(":")[0].split("_unzipped/", 1)[-1] + "#" + e[4]
        a_ = next((a for rx, a in AREA_RULES.get(run, []) if rx.search(rel_)), "")
        if a_:
            have_ = [x.strip() for x in e[6].split(" ; ") if x.strip()]
            e[6] = " ; ".join(have_ + [x for x in a_.split(" ; ") if x not in have_])
        # its objects (OBJECT_MAP.tsv, objects_of above), added to 'objects'
        o_ = objects_of(e[2]) if OBJ_RULES else []
        if o_:
            have_ = [x.strip() for x in e[7].split(" ; ") if x.strip()]
            e[7] = " ; ".join(have_ + [x for x in o_ if x not in have_])
    return folder, out, len(tex), len(ev_rows)


def main():
    runs = sys.argv[1:] or [r["run"] for r in csv.DictReader(open(os.path.join(DOCS, "field_experts/INTAKE_LEDGER.tsv"),
                                                                  encoding="utf-8"), delimiter="\t") if r["kind"] == "research"]
    if not sys.argv[1:]:
        runs += [v for v in RUN_SPLIT.values() if v not in runs]  # the split-off runs (HODGE_DIVISION_A)
        runs += [v for v in EXTRA_FOLDERS if v not in runs]  # sources filed outside the roots (ALP_MACHINE_run2003)
    tot = collections.Counter()
    for run in runs:
        res = one(run)
        if res is None:
            print("%-34s no folder in the known roots" % run)
            tot["no folder"] += 1
            continue
        folder, out, ntex, nev = res
        od = os.path.join(HERE, "staging", "mech", run)
        os.makedirs(od, exist_ok=True)
        for name, head in H.items():
            with open(os.path.join(od, name), "w", encoding="utf-8", newline="\n") as f:
                f.write("\t".join(head) + "\n")
                for row in out[name]:
                    row = [WITHHELD if (h in FREE and FILTER.search(str(x))) else x for h, x in zip(head, row)]
                    f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in row) + "\n")
        xd = os.path.join(HERE, "staging", "mech_xrun", run)  # check rows on other runs' statements (above)
        if out["XCHECKS"]:
            os.makedirs(xd, exist_ok=True)
            with open(os.path.join(xd, "CHECKS.tsv"), "w", encoding="utf-8", newline="\n") as f:
                f.write("\t".join(H["CHECKS.tsv"]) + "\n")
                for row in out["XCHECKS"]:
                    row = [WITHHELD if (h in FREE and FILTER.search(str(x))) else x for h, x in zip(H["CHECKS.tsv"], row)]
                    f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in row) + "\n")
        elif os.path.isdir(xd):
            shutil.rmtree(xd)
        ne, nc = len(out["ENTRIES.tsv"]), len(out["CHECKS.tsv"]) + len(out["XCHECKS"])
        tot["runs"] += 1
        tot["entries"] += ne
        tot["checks"] += nc
        print("%-34s %4d tex %5d entries %5d of %5d event rows attached  %s" % (run, ntex, ne, nc, nev, folder.rsplit("/", 1)[-1][:60]))
    print("TOTAL", dict(tot))


if __name__ == "__main__":
    main()
