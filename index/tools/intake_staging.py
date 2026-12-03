"""Take a research return's own index tables (its INDEX_STAGING/, written to INDEX_FORMAT.md) into a staging slice (main
only; 26 Nov 2026: the Pro runs 'already use our system', memory pro-returns-in-index-format).
usage: python -I -B intake_staging.py <RUN> [--master <folder>] [--dry-run]
1. The newest filed folder of RUN under the research-return roots (<RUN>_checkpoint_NN_<stamp>_unzipped,
   <RUN>_final_<stamp>_unzipped, ...), and every INDEX_STAGING/ in it (at its root, or in a worker's folder such as
   OBJ_H0A2-1/INDEX_STAGING).
2. Places. A run writes its own paths (workbench/papers/x.tex:6-14, PROOFS.tex:42-64): such a place is read against the
   INDEX_STAGING folder's parent, then the run folder's root, then (27 Nov 2026) the run's earlier checkpoints that the filer
   carried into _from_earlier_checkpoints/, then the packet the run was sent (a file of it is copied out of the sent ZIP into
   results_index/run_inputs/<RUN>/ when a place names it), and written as a path from Documents. Where these rules find no
   place, resolve_all() reads the other forms the dossiers and SA28_30_31 wrote (anchors, ';' lists, the packet's names,
   'cote/scan'), so a place that resolved before resolves as before. A place without a line
   range (a whole record file) gets the file's range 1-N. A place whose file is not there is left out and reported; an entry
   with no place left is not written (a to-do asks for it), and neither is a link or check row that loses its only place.
3. Ids the index already has keep what the index has: an entry its statement_at (the return's own place, when it is in
   another file, goes to also_at: a restated copy), kind, provenance and proof_at; a question its wording and parent; an
   object its name. The list cells (also_at, run_ids, questions, objects, asked_at, also_written_as) unite at the merge.
4. A new eid whose statement_at is the place of an entry the index has for the same file (overlapping lines) is that entry:
   its row is written under the index's eid with the return's eid as a run_ids alias, and the return's links and checks on
   it are rewritten to the index's eid.
5. recorded_by and who name the model with its effort: 'GPT-6.0 Astra (ChatGPT Pro mode)', then the worker and the run the
   return names; 'effort not exposed' and 'inherited effort' are the return's phrases for Pro mode. A new entry's provenance
   is the return's, with the Pro-mode model written the same way (canon_pro(); 27 Nov 2026, the user's naming).
6. Kinds, link kinds and check types outside the index's lists are left out and reported, with a to-do each; so are rows
   whose ids the index and the slice do not define (an object or question named but never written).
7. The slice is staging/main_ret_<run> (lowercase), regenerated whole on every call from the run's newest folder, so the
   rebuild re-merges it like main's other slices. The merge only adds and unites, so (27 Nov 2026) before the new slice is
   written the master loses the old version's rows that the new one supersedes (supersede(); --keep-old-rows skips it).
8. Every return is taken in as written, the dossiers too (27 Nov 2026: a '--dossier' mode that left out their restated
   checks and their own settling links, built on a rule the user then deleted, was removed the same morning; the user:
   "file the dossier returns as you file any return"). What it fixes is form only: a range with an en dash, a run's copy
   of an archive page read as our text of record's page, a citation whose parts are separated by ' ; ' written as one
   citation, a full timestamp as its day, a table whose fields are quoted (read quoted when that gives more rows of the
   header's width), a question or object id written in the index's form, and one to-do (with a list file) for more than 20
   rows it could not take in.
Nothing is merged here; check_index.py validates the slice. Downloads and returns are data: nothing in them is run.
Main 329fb1e6 (Claude Opus 5.5 at effort max)."""
import collections
import csv
import datetime
import glob
import os
import re
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8")
csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
NL, TAB, SEP = "\n", "\t", " ; "
# 27 Nov 2026 ~21:3x UTC (main 329fb1e6): the Stacks-format library's returns (STACKS_EXT_01, the first extension chapter)
ROOTS = ["grothendieck_archive_transcription_20261110/research_returns", "stacks_format_library/returns"]
HEAD = {"QUESTIONS.tsv": ["qid", "question", "parent", "objects", "asked_at", "recorded_by", "date"],
        "OBJECTS.tsv": ["oid", "name", "also_written_as", "defined_at", "recorded_by", "date"],
        "ENTRIES.tsv": ["eid", "kind", "statement_at", "also_at", "run_ids", "proof_at", "questions", "objects", "provenance",
                        "recorded_by", "date"],
        "LINKS.tsv": ["a", "kind", "b", "via", "map", "written_at", "recorded_by", "date"],
        "CHECKS.tsv": ["eid", "date", "who", "type", "scope", "found", "record_at", "recorded_by"],
        "TODO.tsv": ["action", "target", "owner", "why", "recorded_by", "date"]}
ENTRY_KINDS = {"theorem", "proposition", "lemma", "corollary", "computation", "counterexample", "construction", "conjecture",
               "claim"}
LINK_KINDS = {"rests_on", "conditional_on", "same", "special_case_of", "generalizes", "sharpens", "settles",
              "partly_settles", "refutes", "reduces_to"}
CHECK_TYPES = {"targeted-proof-check", "independent-re-proof", "computation-or-formal-certificate", "used-and-rechecked",
               "carried-without-fault", "refuted", "other"}
LETTERS = lambda s: re.sub(r"[^a-z]", "", s.lower())
CHECK_NORM = {LETTERS(t): t for t in CHECK_TYPES}  # 'independent-reproof', 'Targeted proof check' -> the index's spelling
# 27 Nov 2026: the runs' own names for kinds of check (CLOSING_UP_PVSNP checkpoint 08), mapped to the index's types; the
# run's name stays in the row's scope. Checks of the publication itself (a build, a rendered or editorial delta) are 'other'.
RUN_TYPES = {LETTERS(k): v for k, v in {
    "fresh-portable-certificate-replay": "computation-or-formal-certificate",
    "independent-finite-certificate-reconstruction": "computation-or-formal-certificate",
    "strict-statement-only-independent-reproof": "independent-re-proof",
    "full-addition-expert-reading": "targeted-proof-check",
    "whole-originating-proof-comparison": "targeted-proof-check",
    "fresh-source-only-build": "other", "independent-publication-delta-check": "other",
    "whole-final-publication-delta-reading": "other",
    "publication-delta-and-visual-check": "other", "rendered-delta-check": "other",
    # 27 Nov 2026 (DOSSIER_MOTIFS): a reading of an outside finding against its pages and paper, "mathematical proof
    # audit only to the extent expressly stated": no proof check as such; its outcome says what it found
    "outside-source-audit": "other",
    # 27 Nov 2026, CLOSING_UP_PVSNP checkpoint 14, on the rules of checkpoint 08: whole-proof comparisons, the root's
    # acceptance of a whole proof and expert readings of new mathematics are targeted proof checks; computations and
    # replays are computations; checks of the publication itself (newcomer readings, visual, build, wording, scope), a
    # literature search, an exploratory SAT run that found nothing (all UNKNOWN), a classification correction and an
    # unaccepted research record are 'other'
    "whole-independent-proof-comparison": "targeted-proof-check", "whole-mathematical-acceptance": "targeted-proof-check",
    "whole-proof-and-boundary-comparison": "targeted-proof-check",
    "whole-originating-proof-and-boundary-comparison": "targeted-proof-check",
    "whole-source-informed-proof-comparison": "targeted-proof-check",
    "complete-expert-publication-delta-reading": "targeted-proof-check",
    "full-publication-delta-expert-reading": "targeted-proof-check",
    "complete-publication-delta-expert-reading": "targeted-proof-check",
    "full-expert-publication-delta-reading": "targeted-proof-check", "whole-publication-expert-reading": "targeted-proof-check",
    "independent-reproof-with-disclosed-metadata": "independent-re-proof",
    "independent-exhaustive-computation": "computation-or-formal-certificate",
    "fresh-portable-computation-replay": "computation-or-formal-certificate",
    "finite-combinatorial-diagnostic-and-portable-replay": "computation-or-formal-certificate",
    "complete-newcomer-publication-delta-reading": "other", "complete-publication-delta-newcomer-reading": "other",
    "full-newcomer-publication-delta-reading": "other", "full-publication-delta-newcomer-reading": "other",
    "complete-publication-newcomer-reading": "other", "complete-final-publication-visual-review": "other",
    "all-final-pages-visual-review": "other", "changed-page-visual-check": "other", "complete-actual-page-visual-review": "other",
    "complete-page-visual-chain": "other", "complete-current-publication-check-chain": "other",
    "fresh-source-only-build-and-all-page-visual-check": "other", "publication-scope-delta-check": "other",
    "publication-final-wording-delta": "other", "publication-proof-restructure": "other",
    "bounded-prior-and-literature-comparison": "other", "exposure-classification-correction": "other",
    "unaccepted-extension-research-record": "other", "exploratory-sat-unknown": "other"}.items()}
LINK_NORM = {LETTERS(t): t for t in LINK_KINDS}
# 27 Nov 2026: the runs' own link kinds, mapped to the index's; the run's kind is kept at the start of the map.
# CLOSING_UP_PVSNP cp14 'refines' a question: constraints on its least counterexamples in one case, other cases open
RUN_LINKS = {LETTERS(k): v for k, v in {"refines": "partly_settles"}.items()}
PLACE = re.compile(r"^(?P<path>.+?\.[A-Za-z0-9]+)(?::(?P<a>\d+)(?:-(?P<b>\d+))?)?$")
FILTER = re.compile(r"(?i)\btang(?![a-z])")  # the 67c name filter: no table stores a text that matches it
# 30 Nov 2026: in the standard's form ('<model> at effort <e>, agent <id>'): rows whose own attribution names no agent
# (PLACE_AG's 24 area questions, attributed to the prompt's author) failed the check at rebuild 68
MAIN = "Claude Opus 5.5 at effort max, agent main 329fb1e6 (intake_staging.py)"
D = datetime.date.today().isoformat()


def newest_folder(run):
    best = None
    for rt in ROOTS:
        p = os.path.join(DOCS, rt)
        for d in os.listdir(p):
            m = re.match(r"^%s_(?:checkpoint_(\d+)_|final(?:_INCOMPLETE)?_|return_)?(\d{8}T\d{4}Z)_unzipped$" % re.escape(run), d)
            if m and os.path.isdir(os.path.join(p, d)) and (best is None or m.group(2) > best[0]):
                best = (m.group(2), rt + "/" + d, m.group(1))
    return best


ATTACHED = re.compile(r"(?:attached )?ours/([A-Z][A-Z0-9_]*[A-Z0-9])/")
FILED = re.compile(r"/([A-Z][A-Z0-9_]*?)_(?:checkpoint_\d+_|final(?:_INCOMPLETE)?_|return_)?\d{8}T\d{4}Z_unzipped/")
_run_files = {}


def run_files(run):
    """30 Nov 2026: a run's newest filed return, from Documents, and the set of its files (earlier checkpoints' leftovers
    under _from_earlier_checkpoints/ excepted)."""
    if run not in _run_files:
        nf = newest_folder(run)
        fl = set()
        if nf:
            for dp, dn, fn in os.walk(os.path.join(DOCS, nf[1])):
                dn[:] = [x for x in dn if x != "_from_earlier_checkpoints"]
                fl.update(os.path.relpath(os.path.join(dp, f), DOCS).replace("\\", "/") for f in fn)
        _run_files[run] = (nf[1] if nf else "", fl)
    return _run_files[run]


def attached_ours(cell, prev=""):
    """30 Nov 2026 (RH_THROUGH_OTHER_FIELDS cp13, 17 entries): our own results from other runs, which a run was given in
    its packet and wrote as citations of those copies ('cite: attached ours/BEYOND_DIRICHLET/STATEMENTS.tsv:133; current
    stronger form in research/cubic_joint_content_fragment.tex:89-116', '... .tex:189-204 ; 226-238', a proof 'cite: same,
    ... at 1493-1517'). The check takes 'cite:' only for known or outside results, so each piece is placed in the cited
    run's newest filed return, where the mechanical index places that run's statements (rule 4 then finds the index's
    entry): the path at the return's root or in its workbench/, else the one file whose path ends so (in the previous
    piece's folder, else the only one nearest the root); a file named without 'ours/RUN/' is the same run's, a bare range
    the previous file's; a range is checked as resolve() checks one. prev: the place a bare range refers to first (an
    entry's statement, for its proof). Gives (places found, pieces not found)."""
    found, miss = [], []
    last = prev.rpartition(":")[0] if prev else ""
    mr = FILED.search(last)
    run = mr.group(1) if mr else ""
    for piece in re.split(r"\s*;\s*", re.sub(r"^\s*cite:\s*", "", cell.strip())):
        if not piece.strip():
            continue
        path, rng = "", None
        m = ATTACHED.search(piece)
        if m:
            run = m.group(1)
            mp = re.match(r"(\S+?)(?::(\d+)(?:-(\d+))?)?(?=[\s,;)]|$)", piece[m.end():])
            if mp:
                path, rng = mp.group(1), ((mp.group(2), mp.group(3)) if mp.group(2) else None)
        else:
            mp = re.search(r"([\w./-]+\.(?:tex|md|tsv|json|txt|csv|py))(?::(\d+)(?:-(\d+))?)?", piece)
            if mp:
                path, rng = mp.group(1), ((mp.group(2), mp.group(3)) if mp.group(2) else None)
            else:
                mb = re.search(r"(?:^|[\s,])(\d+)(?:-(\d+))?\s*$", piece)
                if mb:
                    rng = (mb.group(1), mb.group(2))
        if not path and not (rng and last):
            miss.append(piece)
            continue
        rel = "" if path else last
        if path:
            top, fl = run_files(run) if run else ("", set())
            for c in (top + "/" + path, top + "/workbench/" + path) if top else ():
                if c in fl:
                    rel = c
                    break
            if not rel and top:
                ends = [f for f in fl if f.endswith("/" + path)]
                near = [f for f in ends if last and f.rpartition("/")[0] == last.rpartition("/")[0]]
                low = [f for f in ends if ends and f.count("/") == min(x.count("/") for x in ends)]
                rel = near[0] if len(near) == 1 else (low[0] if len(low) == 1 else "")
            if not rel:
                miss.append(piece)
                continue
        n = nlines(rel)
        if n is None:
            miss.append(piece)
            continue
        if rng:
            ab = fit(rel, int(rng[0]), int(rng[1] or rng[0]))
            if not ab:
                miss.append(piece)
                continue
            found.append("%s:%d-%d" % (rel, ab[0], ab[1]))
        else:
            found.append("%s:1-%d" % (rel, max(n, 1)))
        last = rel
    return found, miss


def read(path):
    if not os.path.exists(path):
        return None, []
    with open(path, encoding="utf-8", errors="replace") as f:
        rows = [r for r in csv.reader(f, delimiter=TAB, quoting=csv.QUOTE_NONE) if any(c.strip() for c in r)]
    if rows and any(len(r) != len(rows[0]) for r in rows[1:]):
        # 27 Nov 2026: a return may quote a field that holds a newline or a tab (DOSSIER_PURSUING_STACKS' CHECKS.tsv: 5185
        # lines read unquoted, 886 of them not of the header's width; 4655 rows read quoted, all of its width): the quoted
        # reading is taken when it gives more rows of the header's width
        with open(path, encoding="utf-8", errors="replace", newline="") as f:
            q = [r for r in csv.reader(f, delimiter=TAB) if any(c.strip() for c in r)]
        if q and sum(len(r) == len(q[0]) for r in q[1:]) > sum(len(r) == len(rows[0]) for r in rows[1:]):
            rows = q
    return (rows[0], rows[1:]) if rows else (None, [])


def text_lines(text):
    """30 Nov 2026: a text's lines as the index numbers them: split at LF only, as check_index.py counts them, a line's
    closing CR (CRLF) dropped; the text read with newline='' (universal newlines would turn a bare CR into a line break).
    str.splitlines also breaks at a bare CR, a form feed, a line or paragraph separator and the like, which shifts every
    later line: CRISTAUX_FINISH cp23 had two files whose TeX rm command was written with a carriage return, and their
    whole-file ranges ran past the check's last line (262 for its 261)."""
    L = text.split("\n")
    if L[-1] == "":
        L.pop()
    return [x[:-1] if x.endswith("\r") else x for x in L]


_n, _nsplit, _ncheck = {}, {}, {}


def nlines(rel):
    if rel not in _n:
        try:
            t = open(os.path.join(DOCS, rel), encoding="utf-8", errors="replace", newline="").read()  # no translation
            _n[rel], _nsplit[rel], _ncheck[rel] = len(text_lines(t)), len(t.splitlines()), t.count("\n") + 1
        except OSError:
            _n[rel] = _nsplit[rel] = _ncheck[rel] = None
    return _n[rel]


def fit(rel, a, b):
    """30 Nov 2026: a range a-b of an existing file that runs past its last line, as the index takes it, or None: ending
    on the check's last line (check_index.py counts newlines + 1, so for a file ending in a newline the empty line after
    it: DOSSIER_EGA_SGA's whole files '1-2455' of 2,454 lines), it ends on the file's last line; '1-N' with N the lines
    as str.splitlines counts them (CRISTAUX_FINISH cp23, see text_lines) is the whole file."""
    n = max(nlines(rel) or 0, 1)
    if 1 <= a <= b <= n:
        return a, b
    if 1 <= a <= n and b == _ncheck.get(rel):
        return a, n
    if a == 1 and b == _nsplit.get(rel):
        return 1, n
    return None


_pmaps = None


def mapped_place(x):
    """30 Nov 2026: a place the rules here do not find, looked up in the places maps the intake agent writes
    (pro_intake_*/places_maps/*_PLACES_MAP.tsv: eid, column, place, resolved_from_Documents, rule; fork 1.5's rules 1-5 for
    the write-up volumes: a ledger place under Documents, ../base/returns/<RUN>/ through the volume's MANIFEST origin,
    ../base/RESULTS_LEDGER_20261128/, latex_sources/<PACK>/, and members of the volume ZIP). Only a resolution that is a
    file under Documents is used (an index place is a file's lines; a member of a ZIP, 'x.zip!m', is not one); the place's
    own line range is kept, the whole file where it had none, and a range beyond the file is not used."""
    global _pmaps
    if _pmaps is None:
        _pmaps = {}
        for f in sorted(glob.glob(os.path.join(DOCS, "pro_intake_*", "places_maps", "*_PLACES_MAP.tsv"))):
            with open(f, encoding="utf-8", newline="") as fh:
                for r in csv.DictReader(fh, delimiter="\t"):
                    p, res = (r.get("place") or "").strip().replace("\\", "/"), (r.get("resolved_from_Documents") or "").strip()
                    if p and res:
                        _pmaps.setdefault(p, res.replace("\\", "/"))
    xs = x.strip().replace("\\", "/")
    res = _pmaps.get(xs)
    if not res:
        # the same rules for any table and checkpoint the maps do not list: rule 3 (the results ledger shipped in the
        # volume ZIPs) and the text of record's pages shipped as his_text/<cote>/<page>.tex
        p = re.sub(r":\d+(?:-\d+)?$", "", xs)
        m3 = re.match(r"^(?:\.\./)?base/RESULTS_LEDGER_20261128/(.+)$", p)
        m5 = re.match(r"^(?:\.\./)?(?:base/)?(?:source/)?his_text/(\d+[A-Za-z0-9-]*/[^/]+\.tex)$", p)
        if m3:
            res = "pro_prompt_builds/HOPF_MINORS_20261128/RESULTS_LEDGER_20261128/" + m3.group(1)
        elif m5:
            res = TOR + "/" + m5.group(1)
    if not res or "!" in res or res.startswith(("C:/", "c:/")) or not os.path.isfile(os.path.join(DOCS, res)):
        return None
    n = nlines(res)
    if not n:
        return None
    m = re.search(r":(\d+)(?:-(\d+))?$", x.strip())
    if m:
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        return "%s:%d-%d" % (res, a, b) if 1 <= a <= b <= n else None
    return "%s:1-%d" % (res, n)


DASH = re.compile("(?<=[0-9])[ ]*[" + chr(0x2013) + chr(0x2014) + "][ ]*(?=[0-9])")
TEXTCOPY = re.compile(r"^DOSSIER_[A-Za-z0-9_]+_texts/([^/]+)/([^/:]+[.]tex)(?::.*)?$")
TOR = "grothendieck_archive_transcription_20261110/text_of_record/pages"
# 27 Nov 2026: forms of the dossiers and of SA28_30_31 that the rules of resolve() do not read; resolve_all() tries them only
# where resolve() finds no place, so a place that resolved before resolves as before
LEAD = re.compile(r"^(?:supplied:?\s+|(?:\.\./)?input/|source/)")  # the run's names for the packet it was given
PAGECOPY = re.compile(r"^[A-Za-z0-9_]+_texts(?:_of_record)?/([^/]+)/(\1_scan[0-9]+[.]tex)(?::.*)?$")  # a packet's page copy
COTEPAGE = re.compile(r"^([0-9]{1,3}(?:-[0-9]+)?)/([0-9]{1,3})(?::([0-9]+)(?:-([0-9]+))?)?$")  # our 'cote/scan[:lines]'
ANCHOR = re.compile(r"^(?P<path>[^#\s]+?\.[A-Za-z0-9]+)(?:#|:(?=[A-Za-z]))(?P<anchor>[^\s#]+)$")  # x.json#ID, x.tsv:event-1
SECTION = re.compile(r"^(?P<path>\S+?\.(?:md|tex|txt))\s+(?P<anchor>§\s?\S+)$")  # 'audit/algebra_and_groupoids.md §A1'
LINELIST = re.compile(r"^(?P<path>\S+?\.[A-Za-z0-9]+):(?P<list>[0-9]+(?:-[0-9]+)?(?:,[0-9]+(?:-[0-9]+)?)+)$")  # x.tex:3,40
PATHTOK = re.compile(r"(?:\.\./)?[A-Za-z0-9_.+-]+(?:/[A-Za-z0-9_.+-]+)+\.[A-Za-z0-9]+"
                     r"(?::[0-9]+(?:-[0-9]+)?(?:,[0-9]+(?:-[0-9]+)?)*|#[^\s;,()]+)?")
SAME = re.compile(r"(?i)^same source(?:\s*[:,]\s*([0-9]+)(?:-([0-9]+))?)?")  # 'Same source:356-362': the file before it
PACKETS = {}  # a base (path from Documents) -> (the sent packet's ZIP, its members): files the run was given
# 27 Nov 2026: the index's forms of a question and an object id, as check_index.py has them (dots allowed: Q:kweon-q7.7)
IDFORM = {"Q:": re.compile(r"^Q:[a-z0-9][a-z0-9.\-]*$"), "O:": re.compile(r"^O:[a-z0-9][a-z0-9.\-]*$")}
RUNFILES = []  # the run's text files (its folder and its earlier checkpoints), for an anchor its named file lacks


def ensure_member(base, path):
    """27 Nov 2026: a file the run was given, named by its path in the packet, copied out of the sent packet's ZIP (our own
    build, TO_SEND/.../SENT) into results_index/run_inputs/<RUN>/ the first time a place names it."""
    zp, members = PACKETS[base]
    m = os.path.normpath(path).replace("\\", "/")
    if m not in members or m.startswith(("../", "/")) or ":" in m:
        return
    dst = os.path.join(DOCS, base, m)
    if os.path.exists(dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with zipfile.ZipFile(os.path.join(DOCS, zp)) as z, z.open(m) as src, open(dst + ".part", "wb") as f:
        shutil.copyfileobj(src, f)
    os.replace(dst + ".part", dst)
    _n.pop(base + "/" + m, None)


def resolve(p, bases):
    """A return's place as a place from Documents: (place, '') or ('', why). The rules of 26-27 Nov 2026."""
    if p.startswith(("cite: ", "read:")):
        return p, ""
    p = DASH.sub("-", p)  # 27 Nov 2026: ranges written with an en or em dash (DOSSIER_PURSUING_STACKS)
    mt = TEXTCOPY.match(p)
    if mt:  # 27 Nov 2026: a dossier's copy of an archive page it was given is our text of record's page (the whole page:
        # the second pass may have changed its lines since the dossier's packet was made)
        rel = "%s/%s/%s" % (TOR, mt.group(1), mt.group(2))
        n = nlines(rel)
        if n is not None:
            return "%s:1-%d" % (rel, max(n, 1)), ""
    m = PLACE.match(p)
    if not m:
        return "", "not a place"
    path = m.group("path")
    for b in bases + [""]:  # the run's own path first; a path from Documents last
        sub = path
        if b in PACKETS:
            if "/" not in path:  # 27 Nov 2026: a file of the packet named without its folder (DOSSIER_DE_RHAM)
                c = [x for x in PACKETS[b][1] if x.rsplit("/", 1)[-1] == path]
                sub = c[0] if len(c) == 1 else path
            ensure_member(b, sub)
        rel = os.path.normpath(os.path.join(b, sub)).replace("\\", "/") if b else sub
        n = nlines(rel)
        if n is not None:
            if not m.group("a"):
                return "%s:1-%d" % (rel, max(n, 1)), ""
            a, b_ = int(m.group("a")), int(m.group("b") or m.group("a"))
            if not 1 <= a <= b_ <= max(n, 1):
                if rel.startswith(TOR + "/"):  # 27 Nov 2026: a page of the text of record whose lines the second pass
                    return "%s:1-%d" % (rel, max(n, 1)), ""  # changed after the run read it: the whole page
                ab = fit(rel, a, b_)  # 30 Nov 2026: the check's last line, or the whole file as splitlines counts it
                if not ab:
                    return "", "range outside the file (%d lines)" % n
                a, b_ = ab
            return "%s:%d-%d" % (rel, a, b_), ""
    return "", "file not found"


_lines = {}


def file_lines(rel):
    if rel not in _lines:
        try:
            _lines[rel] = text_lines(open(os.path.join(DOCS, rel), encoding="utf-8", errors="replace", newline="").read())
        except OSError:
            _lines[rel] = []
    return _lines[rel]


_anchors = {}


def anchor_lines(rel, anchor):
    """27 Nov 2026: the lines a place 'file#ID' names, as (first, last) ranges: the TSV rows whose first cell is ID (else any
    cell), the JSON object whose id or key is ID (indented JSON: from its opening to its closing line), the BibTeX entry ID,
    the Markdown or TeX section whose heading names ID (to the next heading of its level or above); [] if none."""
    L = file_lines(rel)
    ext = rel.rsplit(".", 1)[-1].lower()

    def runs(idx):
        out = []
        for i in sorted(set(idx)):
            if out and i == out[-1][1] + 1:
                out[-1][1] = i
            else:
                out.append([i, i])
        return [tuple(x) for x in out]
    if ext in ("tsv", "csv"):
        if rel not in _anchors:
            first, anyc = {}, {}
            for i, x in enumerate(L):
                cells = [c.strip().strip('"') for c in x.split("\t" if ext == "tsv" else ",")]
                if cells:
                    first.setdefault(cells[0], []).append(i + 1)
                for c in set(cells):
                    anyc.setdefault(c, []).append(i + 1)
            _anchors[rel] = (first, anyc)
        first, anyc = _anchors[rel]
        hit = first.get(anchor) or anyc.get(anchor) or []
        me = re.match(r"^(?:[A-Za-z0-9]+-)?event-([0-9]+)$", anchor)
        if not hit and me and int(me.group(1)) + 1 <= len(L):  # 'CHECK_EVENTS.tsv:root-event-1': its N-th event row
            hit = [int(me.group(1)) + 1]
        return runs(hit)
    if ext == "bib":
        for i, x in enumerate(L):
            if re.match(r"\s*@\w+\s*\{\s*%s\s*(,|$)" % re.escape(anchor), x):
                j = i + 1
                while j < len(L) and not L[j].lstrip().startswith("@"):
                    j += 1
                while j > i + 1 and not L[j - 1].strip():
                    j -= 1
                return [(i + 1, j)]
        return []
    if ext in ("json", "jsonl"):
        if rel not in _anchors:
            ids, keys, anyq = {}, {}, {}
            for i, x in enumerate(L):
                for mm in re.finditer(r'"(?:[A-Za-z_]*id|key)"\s*:\s*"([^"]+)"', x):
                    ids.setdefault(mm.group(1), i)
                mm = re.match(r'^\s*"([^"]+)"\s*:\s*[{\[]\s*$', x)
                if mm:
                    keys.setdefault(mm.group(1), i)
                for mm in re.finditer(r'"([^"]+)"', x):
                    anyq.setdefault(mm.group(1), i)
            _anchors[rel] = (ids, keys, anyq)
        ids, keys, anyq = _anchors[rel]
        i = ids.get(anchor, keys.get(anchor, anyq.get(anchor)))
        if i is None:
            return []
        if ext == "jsonl" or len(L) == 1 or (L[i].lstrip().startswith("{") and L[i].rstrip().rstrip(",").endswith("}")):
            return [(i + 1, i + 1)]
        ind = lambda s: len(s) - len(s.lstrip())
        s = i
        if not (anchor in keys and keys[anchor] == i and anchor not in ids):
            while s > 0 and not (L[s].rstrip().endswith(("{", "[")) and ind(L[s]) < ind(L[i])):
                s -= 1
        close = "}" if L[s].rstrip().endswith("{") else "]"
        e = s + 1
        while e < len(L) and not (L[e].lstrip().startswith(close) and ind(L[e]) == ind(L[s])):
            e += 1
        return [(s + 1, min(e + 1, len(L)))]
    lab = anchor.lstrip("§").strip()
    pat = re.compile(r"(^|[\s§(#{])%s($|[\s.:,)}])" % re.escape(lab))
    TEXLEV = {"part": 0, "chapter": 0, "section": 1, "subsection": 2, "subsubsection": 3, "paragraph": 4}

    def level(x):
        h = re.match(r"^(#+)\s", x)
        if h:
            return len(h.group(1))
        h = re.match(r"^\\(part|chapter|section|subsection|subsubsection|paragraph)\*?[\[{]", x)
        return TEXLEV[h.group(1)] if h else None
    for i, x in enumerate(L):
        lv = level(x)
        if lv is not None and pat.search(x):
            j = i + 1
            while j < len(L) and not (level(L[j]) is not None and level(L[j]) <= lv):
                j += 1
            return [(i + 1, j)]
    hit = [i + 1 for i, x in enumerate(L) if ("§" + lab) in x]
    return runs(hit[:1])


def resolve_all(p, bases, prev="", depth=0):
    """A return's place: ([places from Documents], [(piece, why), ...] for what is not found). resolve() first; where it
    finds nothing (27 Nov 2026): several places joined by ';' or line lists 'x.tex:3,40'; the packet's names ('supplied: ',
    '../input/', 'input/', 'source/'); a trailing remark in parentheses; 'Same source:a-b' (the file of the place before
    it); our 'cote/scan[:lines]'; any packet's copy of an archive page (the text of record's page, whole); 'file#ID',
    'file:event-id' and 'file §section' (anchor_lines()); a place inside the run's words ('finite witnesses: parts/x.json')."""
    r, why = resolve(p, bases)
    if r:
        return [r], []
    if depth > 3:
        return [], [(p, why)]
    if ";" in p:
        p2 = re.sub(r"\s*\([^()]*;[^()]*\)", "", p).strip()  # a remark in parentheses that holds ';' goes first
        if ";" not in p2:
            return resolve_all(p2, bases, prev, depth + 1) if p2 else ([], [(p, why)])
        out, fails, last = [], [], prev
        for x in (y.strip() for y in p2.split(";")):
            if x:
                rs, fs = resolve_all(x, bases, last, depth + 1)
                out, fails = out + rs, fails + fs
                last = rs[-1] if rs else last
        return out, fails
    q = DASH.sub("-", p)
    # 27 Nov 2026: a place in another run's research-return folder that the filer has since retired (OBJ_H037 names
    # MOONSHINE_AFTER_ALPOGE checkpoint 01): the same file where the filer carried that folder (<NEW>/_from_earlier_checkpoints/)
    mr = re.match(r"^(grothendieck_archive_transcription_20261110/research_returns/)([^/]+_unzipped)(/.+)$", q)
    if mr and not os.path.isdir(os.path.join(DOCS, mr.group(1) + mr.group(2))):
        rr = os.path.join(DOCS, mr.group(1))
        for pat in ("*/_from_earlier_checkpoints/", "*/_from_earlier_checkpoints/*/_from_earlier_checkpoints/"):
            hits = glob.glob(os.path.join(rr, pat + mr.group(2)))
            if hits:
                q2 = os.path.relpath(hits[0], DOCS).replace("\\", "/") + mr.group(3)
                r2, _ = resolve(q2, [""])
                if r2:
                    return [r2], []
    while LEAD.match(q):
        q = LEAD.sub("", q, count=1)
    q = re.sub(r"\s+\([^()]*\)$", "", q).strip()
    ms = SAME.match(q)
    if ms and prev:
        if ms.group(1):
            r2, w2 = resolve("%s:%s-%s" % (prev.rpartition(":")[0], ms.group(1), ms.group(2) or ms.group(1)), [""])
            return ([r2], []) if r2 else ([], [(p, w2)])
        return [prev], []
    mr = re.match(r"^([0-9]+)(?:-([0-9]+))?$", q)
    if mr and prev and not prev.startswith(("cite:", "read:")):  # a bare range: the file of the place before it
        r2, w2 = resolve("%s:%s-%s" % (prev.rpartition(":")[0], mr.group(1), mr.group(2) or mr.group(1)), [""])
        return ([r2], []) if r2 else ([], [(p, w2)])
    mc = COTEPAGE.match(q)
    if mc:
        rel = "%s/%s/%s_scan%03d.tex" % (TOR, mc.group(1), mc.group(1), int(mc.group(2)))
        n = nlines(rel)
        if n is not None:
            a, b = mc.group(3), mc.group(4) or mc.group(3)
            if a and 1 <= int(a) <= int(b) <= n:
                return ["%s:%s-%s" % (rel, a, b)], []
            return ["%s:1-%d" % (rel, max(n, 1))], []
    mp = PAGECOPY.match(q)
    if mp:
        rel = "%s/%s/%s" % (TOR, mp.group(1), mp.group(2))
        n = nlines(rel)
        if n is not None:
            return ["%s:1-%d" % (rel, max(n, 1))], []
    ml = LINELIST.match(q)
    if ml:
        out, fails = [], []
        for part in ml.group("list").split(","):
            rs, fs = resolve_all("%s:%s" % (ml.group("path"), part), bases, prev, depth + 1)
            out, fails = out + rs, fails + fs
        return out, fails
    ma = ANCHOR.match(q) or SECTION.match(q)
    if ma:
        path, anc = ma.group("path"), ma.group("anchor")
        files = []
        for b in bases + [""]:  # the named file at each base (a worker's and the root's CHECK_EVENTS.tsv), in order
            r1, _ = resolve(path, [b] if b else [])
            if r1 and r1.rpartition(":")[0] not in files:
                files.append(r1.rpartition(":")[0])
        if not files:
            rs, fs = resolve_all(path, bases, prev, depth + 1)
            files = [rs[0].rpartition(":")[0]] if rs else []
        if not files:
            return [], [(p, "file not found")]
        for rel in files:
            ab = anchor_lines(rel, anc)
            if ab:
                return ["%s:%d-%d" % (rel, a, b) for a, b in ab], []
        # not there: the run's other files of that kind that have it as an id (SA28_30_31_problems.json#TEMP-MP-SA31-1 is
        # in work/sa31/problems.json), those whose name ends as the named one's first
        tail = path.rsplit("/", 1)[-1].split("_")[-1]
        cands = sorted((f for f in RUNFILES if f.endswith("." + path.rsplit(".", 1)[-1]) and f not in files),
                       key=lambda f: (not f.rsplit("/", 1)[-1].endswith(tail), f))
        for rel in cands:
            ab = anchor_lines(rel, anc)
            if ab and (rel not in _anchors or anc in _anchors[rel][0]):  # there as an id (JSON) or a first cell (TSV)
                return ["%s:%d-%d" % (rel, a, b) for a, b in ab], []
        return [], [(p, "anchor not found in " + files[0])]
    if q != p:
        rs, fs = resolve_all(q, bases, prev, depth + 1)
        if rs:
            return rs, fs
    toks = [t for t in PATHTOK.findall(q) if t != q]
    if toks:
        out, fails = [], []
        for t in toks:
            rs, fs = resolve_all(t, bases, prev, depth + 1)
            out, fails = out + rs, fails + fs
        if out:
            return out, fails
    return [], [(p, why)]


IDTOK = re.compile(r"^(?:E:\S+|[A-Za-z][A-Za-z0-9]*(?:[-.][A-Za-z0-9]+)+)$")  # an entry's id where a place would be


def places(cell, bases, lost, what, prev="", ids_ok=False):
    """The places of a cell. prev: the place a 'Same source' or a bare range before any other refers to (an entry's
    statement). ids_ok (an entry's also_at and proof_at, 27 Nov 2026): a piece that is no place but an entry's id
    (E:RUN:D14-2107, or the run's own D14-2015) is kept as '@@id' and replaced by that entry's statement once all are read."""
    out = []
    for c in cell.split(SEP):
        c = c.strip().replace("\\", "/")
        if not c:
            continue
        rs, fails = resolve_all(c, bases, out[-1] if out else prev)
        out += rs
        for x, why in fails:
            mp = mapped_place(x)
            if mp:
                out.append(mp)
                continue
            if ids_ok and IDTOK.match(x.strip()) and not re.search(r"[.](tex|md|json|tsv|py|txt|pdf)$", x.strip()):
                out.append("@@" + x.strip())
            else:
                lost.append("%s: %s: %s" % (what, why, x[:160]))
    return SEP.join(dict.fromkeys(out))


def unq(s):
    """27 Nov 2026: a cell written as a CSV field ('"known: P. Alexandroff, Diskrete R{\\""a}ume (1937)"') in a table that
    reads whole unquoted (DOSSIER_STRATIFIED_FORMS_TEACHING): its text."""
    t = s.strip()
    if len(t) >= 2 and t[0] == t[-1] == '"' and '"' not in t[1:-1].replace('""', ''):
        return t[1:-1].replace('""', '"')
    return s


def page_copy(orig, st_at):
    """27 Nov 2026: st_at is a whole page of the text of record that the run did not write as that page (its copy of the
    page, our 'cote/scan' form, or lines the second pass has changed since): not the statement's own lines, so rule 4 (the
    same statement under the index's eid) does not apply to it."""
    f, _, r = st_at.rpartition(":")
    if not f.startswith(TOR + "/") or r != "1-%d" % max(nlines(f) or 0, 1):
        return False
    return DASH.sub("-", orig.strip().replace("\\", "/")) not in (f, st_at)


def packet_of(run):
    """27 Nov 2026: the ZIP of the packet the run was sent (TO_SEND/PRO/1_Archive_research_by_topic/*/SENT/<NN>_..._<RUN>_...)."""
    root = os.path.join(DOCS, "TO_SEND", "PRO", "1_Archive_research_by_topic")
    # 30 Nov 2026: and the write-up volumes' packets (TO_SEND/PRO/11_Full_writeup/Send/<NN>_<RUN>/<RUN>.zip; fork 1.5's
    # rule 5: a place that is a member of the volume ZIP), so that such a member is copied out like a packet's file
    wroot = os.path.join(DOCS, "TO_SEND", "PRO", "11_Full_writeup")
    dirs = [os.path.join(root, sub, "SENT") for sub in ("2_dossiers", "1_research", "3_closing_up")]
    dirs += [os.path.join(wroot, s) for s in ("Send", "SENT", "Cent")]
    for sd in dirs:
        if not os.path.isdir(sd):
            continue
        for d in sorted(os.listdir(sd)):
            if re.search(r"(^|_)%s(_|$)" % re.escape(run), d) and os.path.isdir(os.path.join(sd, d)):
                zs = sorted(f for f in os.listdir(os.path.join(sd, d)) if f.lower().endswith(".zip"))
                if zs:
                    return os.path.relpath(os.path.join(sd, d, zs[0]), DOCS).replace("\\", "/")
    return None


def earlier_roots(folder, run):
    """27 Nov 2026: the folders the filer carried a run's earlier checkpoints into (<NEW>/_from_earlier_checkpoints/<OLD>/,
    with the run's folder inside <OLD> when its ZIP had one), newest first: a lean checkpoint does not copy what an earlier
    checkpoint holds, and a run's places may name it."""
    out = []
    e = os.path.join(DOCS, folder, "_from_earlier_checkpoints")
    if os.path.isdir(e):
        for d in sorted(os.listdir(e), reverse=True):
            rel = folder + "/_from_earlier_checkpoints/" + d
            if not os.path.isdir(os.path.join(DOCS, rel)):
                continue
            out.append(rel)
            if os.path.isdir(os.path.join(DOCS, rel, run)):
                out.append(rel + "/" + run)
            out += earlier_roots(rel, run)
    return out


# 27 Nov 2026 (the exact name of the Pro-mode model is GPT-6.0 Astra, ChatGPT Pro mode; 27 Nov ~13:2x UTC:
# "6.0 is meaningful" now that GPT-6.2 Astra at max exists): the returns' own ways of naming that model ('GPT-6 Astra Pro at
# effort not exposed', '... at inherited effort', '..., inherited effort not exposed', 'GPT-6 Astra (OpenAI, ChatGPT Pro
# mode)', 'GPT-6 Astra (OpenAI)', and this tool's earlier 'GPT-6.0 Astra, ChatGPT Pro mode' and '(ChatGPT Pro mode; effort
# set by the mode)', a bare 'GPT-6 Astra'), each written 'GPT-6.0 Astra (ChatGPT Pro mode)'. 'effort not exposed', 'inherited
# (reasoning) effort' and 'effort not separately exposed' are the returns' phrases for Pro mode, whose effort the mode sets;
# they go with the name. Every return this tool takes in is a Pro run; a text naming Codex or a reasoning effort by its value
# (max, ultra, ...) is left as it is, and 'GPT-6.2 Astra' never matches.
PRO_MARK = (r"(?:\s+Pro\b(?:\s+mode\b)?(?:\s*\(\s*OpenAI\s*\))?"
            r"|\s*\(\s*(?:OpenAI\s*,\s*)?ChatGPT\s+Pro(?:\s+mode)?(?:\s*;\s*effort\s+set\s+by\s+the\s+mode)?\s*\)"
            r"|\s*\(\s*OpenAI\s*\)"
            r"|\s*,\s*ChatGPT\s+Pro(?:\s+mode)?\b)")
PRO_EFFORT = (r"(?:\s*(?:,|;|\bat\b)\s*(?:inherited\s+(?:reasoning\s+)?effort(?:\s+not\s+(?:separately\s+)?exposed)?"
              r"|(?:reasoning\s+)?effort\s+not\s+(?:separately\s+)?exposed|effort\s+set\s+by\s+the\s+mode"
              r"|effort\s+inherited(?:\s*/\s*not\s+(?:separately\s+)?exposed)?))")
PRO_NAME = re.compile(r"(?i)GPT-?\s?6(?:\.0)?\s+Astra(?![\w.-])(?:%s%s?|%s)?" % (PRO_MARK, PRO_EFFORT, PRO_EFFORT))
PRO_CANON = "GPT-6.0 Astra (ChatGPT Pro mode)"
NOT_PRO = re.compile(r"(?i)codex|reasoning\s+effort\s+(?:max|ultra|xhigh|high|medium|low)\b|\bat\s+max\b")


def canon_pro(text):
    """Every way a return names GPT-6.0 Astra in ChatGPT Pro mode, written 'GPT-6.0 Astra (ChatGPT Pro mode)' (27 Nov 2026);
    a ', ChatGPT Pro mode' left elsewhere in the text then repeats the name's own words and goes."""
    if not text or NOT_PRO.search(text):
        return text
    t = PRO_NAME.sub(PRO_CANON, text)
    if PRO_CANON in t:
        t = re.sub(r"(?i)\s*,\s*ChatGPT\s+Pro\s+mode\b", "", t)
    return t


def model_name(who, worker_default, run, cp):
    """'GPT-6 Astra Pro, effort not exposed, root worker' -> the model with its effort, then the worker and the run."""
    w = canon_pro(who.strip())
    if PRO_CANON in w or (re.search(r"(?i)astra", w) and re.search(r"(?i)\bpro\b", w)):
        model = PRO_CANON
    elif re.search(r"(?i)claude|opus|fable|sonnet", w):
        return w
    else:
        model = w.split(",")[0].split(";")[0].strip() or "the run's model"
    worker = ""
    m = re.search(r"(/root[^\s,;()]*|root worker|worker [^\s,;()]+)", w)
    if m:
        worker = m.group(1)
    worker = worker or worker_default
    return "%s, agent %s, run %s%s" % (model, worker, run, (" checkpoint %s" % cp) if cp else "")


def overlap(p, q):
    """Two places in the same file whose line ranges overlap."""
    a, b = p.rpartition(":"), q.rpartition(":")
    if a[0] != b[0] or not a[0]:
        return False
    try:
        x0, x1 = (int(v) for v in (a[2].split("-") + a[2].split("-"))[:2])
        y0, y1 = (int(v) for v in (b[2].split("-") + b[2].split("-"))[:2])
    except ValueError:
        return False
    return x0 <= y1 and y0 <= x1


def supersede(od, out, master):
    """27 Nov 2026: the merge only adds rows and unites list cells, so the rows of a slice's previous version that the newer
    checkpoint no longer has stay in the master. CLOSING_UP_PVSNP cp02 -> cp08 left 205 check rows of the same events at
    the record file's newer range, 130 links whose recorded_by had changed, and 4 to-dos. Before the new slice is written,
    the master loses:
    - a link of the old slice that the new one states between the same ends with the same kind, in another wording;
    - a check of the old slice whose entry, date and type the new one has at another record place;
    - every to-do of the old slice that the new one no longer lists.
    Entries, questions and objects stay: an id, once in the index, stays. The master tables are backed up first, and the
    rows taken out are listed in the slice folder (SUPERSEDED.tsv). Never during a rebuild; --keep-old-rows skips it."""
    def rows(p):
        if not os.path.exists(p):
            return []
        return [x.split(TAB) for x in open(p, encoding="utf-8").read().split(NL)[1:] if x.strip()]

    def flat(r):
        return TAB.join(str(c).replace(TAB, " ").replace(NL, " ") for c in r)
    old = {k: rows(os.path.join(od, k)) for k in ("LINKS.tsv", "CHECKS.tsv", "TODO.tsv")}
    if not any(old.values()):
        return {}
    nl, nlk = {flat(r) for r in out["LINKS.tsv"]}, {(r[0], r[1], r[2]) for r in out["LINKS.tsv"]}
    nck, ncs = {(r[0], r[6]) for r in out["CHECKS.tsv"]}, {(r[0], r[1], r[3]) for r in out["CHECKS.tsv"]}
    nt = {r[0] for r in out["TODO.tsv"]}
    drop = {"LINKS.tsv": {TAB.join(f) for f in old["LINKS.tsv"] if TAB.join(f) not in nl and (f[0], f[1], f[2]) in nlk},
            "CHECKS.tsv": {TAB.join(f) for f in old["CHECKS.tsv"] if (f[0], f[6]) not in nck and (f[0], f[1], f[3]) in ncs},
            "TODO.tsv": {TAB.join(f) for f in old["TODO.tsv"] if f[0] not in nt}}
    if not any(drop.values()):
        return {}
    bk = os.path.join(HERE, "master_backups", "before_supersede_%s_%s" % (os.path.basename(od), datetime.datetime.now(
        datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")))
    os.makedirs(bk, exist_ok=True)
    done = {}
    with open(os.path.join(od, "SUPERSEDED.tsv"), "a", encoding="utf-8", newline=NL) as log:
        for k, d in drop.items():
            if not d:
                continue
            p = os.path.join(master, k)
            shutil.copy2(p, bk)
            L = open(p, encoding="utf-8").read().split(NL)
            keep = [x for x in L if x not in d]
            open(p, "w", encoding="utf-8", newline="").write(NL.join(keep))
            done[k] = len(L) - len(keep)
            for x in sorted(d):
                log.write(TAB.join([D, k, x.replace(TAB, " | ")]) + NL)
    return done


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    run = args[0]
    dry = "--dry-run" in sys.argv
    mi = sys.argv.index("--master") if "--master" in sys.argv else -1
    master = os.path.join(HERE, sys.argv[mi + 1]) if mi >= 0 else HERE
    nf = newest_folder(run)
    if not nf:
        sys.exit("no filed folder of %s under %s" % (run, ROOTS))
    stamp, folder, cp = nf
    stagings = []
    for dp, dn, fn in os.walk(os.path.join(DOCS, folder)):
        dn[:] = [d for d in dn if d not in ("_from_earlier_checkpoints",)]
        if os.path.basename(dp) == "INDEX_STAGING" and "ENTRIES.tsv" in fn:
            stagings.append(os.path.relpath(dp, DOCS).replace("\\", "/"))
    if not stagings:
        sys.exit("%s has no INDEX_STAGING/ with an ENTRIES.tsv" % folder)
    # 30 Nov 2026 (fork 1.5, the intake agent): a write-up volume (VOL_*) keeps one INDEX_STAGING, at its run root, by
    # design; the others in its folder are its workers' copies (records/paper_02_staging/, workbench/work/PENDING_*/v0-draft/),
    # every entry of which the root one also holds, and their places are written from the copy's folder (VOL_III_C_PICARD
    # checkpoint 10: six folders, 366 places unfound from the copies alone). For VOL_* runs only the root one is read.
    # 30 Nov 2026: --root-only applies the same to any run, when the intake agent has found the other folders to be copies
    # (its hand-off of 30 Nov 00:56 UTC: 'Read only the root INDEX_STAGING named here', for research runs too)
    if run.startswith("VOL_") or "--root-only" in sys.argv:
        roots = [s for s in stagings if re.search(r"/%s/INDEX_STAGING$|_unzipped/INDEX_STAGING$" % re.escape(run), s)]
        if roots:
            stagings = roots[:1]
    # the index as it is: the master (or a backup) and every other staging folder
    have = {k: {} for k in ("ENTRIES.tsv", "QUESTIONS.tsv", "OBJECTS.tsv")}
    by_file = {}
    for name in have:
        h, rows = read(os.path.join(master, name))
        for r in rows:
            d = dict(zip(h, r))
            have[name][r[0]] = d
            if name == "ENTRIES.tsv" and not d["statement_at"].startswith("cite:"):
                by_file.setdefault(d["statement_at"].rpartition(":")[0], []).append(d)
    sdir = os.path.join(HERE, "staging")
    slice_name = "main_ret_" + re.sub(r"[^a-z0-9]+", "_", run.lower()).strip("_")
    # 30 Nov 2026 (rebuild 68: VOL_III_D_SCHEMES gave Stacks lemmas its packet's local copies of the Stacks source as
    # places, where STACKS_PLACE_AG's slice cites them: the same eid at two places is a merge conflict). The placement
    # run's slice is the canonical definition of an E:stacks: entry not yet in the master: another run's row for that
    # eid takes its place and kind, as for an entry already in the master
    if run != "STACKS_PLACE_AG":
        h_, rows_ = read(os.path.join(sdir, "main_ret_stacks_place_ag", "ENTRIES.tsv"))
        for r_ in rows_:
            d_ = dict(zip(h_, r_))
            if d_.get("eid", "").startswith("E:stacks:") and d_["eid"] not in have["ENTRIES.tsv"]:
                have["ENTRIES.tsv"][d_["eid"]] = d_
    other_ids = set()
    for s in os.listdir(sdir):
        if s == slice_name:
            continue
        for name in ("ENTRIES.tsv", "QUESTIONS.tsv", "OBJECTS.tsv"):
            h, rows = read(os.path.join(sdir, s, name))
            other_ids.update(r[0] for r in rows if r)
    out = {k: [] for k in HEAD}
    lost, left, renamed = [], [], {}
    BY = lambda who, worker: model_name(who, worker, run, cp) + "; taken in by " + MAIN
    parts = []
    ers = earlier_roots(folder, run)
    for dp, dn, fn in os.walk(os.path.join(DOCS, folder)):
        RUNFILES.extend(os.path.relpath(os.path.join(dp, f), DOCS).replace("\\", "/") for f in sorted(fn)
                        if f.rsplit(".", 1)[-1].lower() in ("json", "jsonl", "tsv", "csv", "bib", "md", "tex", "txt"))
    pk = packet_of(run)
    pbase = None
    if pk:
        pbase = "results_index/run_inputs/" + re.sub(r"[^A-Za-z0-9_.-]+", "_", run)
        with zipfile.ZipFile(os.path.join(DOCS, pk)) as z:
            PACKETS[pbase] = (pk, {n for n in z.namelist() if not n.endswith("/")})
    # 27 Nov 2026: the first-round runs a dossier builds on (its packet's <RUN>_previous/<SA..>/ folders) had packets of
    # their own (stage_a_20261118/<SA>_*/<SA>_texts.zip, _notes.zip); a place the dossier copied from their items names a
    # file of those (DOSSIER_DE_RHAM: MPL_138_001-045_transcription.tex, given to SA09): bases after the run's own packet
    prev_bases = []
    if pbase:
        codes = sorted({re.match(r"^(SA[0-9]+)", m.split("/")[1]).group(1) for m in PACKETS[pbase][1]
                        if re.match(r"^[^/]+_previous/SA[0-9]+[^/]*/", m)})
        for code in codes:
            for zf in sorted(glob.glob(os.path.join(DOCS, "grothendieck_archive_transcription_20261110", "stage_a_20261118",
                                                    code + "_*", "*.zip"))):
                if zf.endswith("_PROMPT.zip"):
                    continue
                b = pbase + "/_first_round/" + os.path.splitext(os.path.basename(zf))[0]
                with zipfile.ZipFile(zf) as z:
                    PACKETS[b] = (os.path.relpath(zf, DOCS).replace("\\", "/"), {n for n in z.namelist() if not n.endswith("/")})
                prev_bases.append(b)
    for st in stagings:
        base_here = st.rpartition("/")[0]  # the INDEX_STAGING folder's parent
        bases = [base_here] + ([folder] if base_here != folder else [])
        wsub = base_here[len(folder):].strip("/")
        # 27 Nov 2026: then the run's earlier checkpoints (the worker's folder in them first), then the packet it was sent
        bases += [e + "/" + wsub for e in ers if wsub and os.path.isdir(os.path.join(DOCS, e, wsub))] + ers
        bases += ([pbase] if pbase else []) + prev_bases
        worker = base_here[len(folder):].strip("/") or "/root"
        tabs = {}
        for name, head in HEAD.items():
            h, rows = read(os.path.join(DOCS, st, name))
            if h is None:
                continue
            if h != head:
                left.append("%s/%s: header %s is not the index's" % (st, name, h))
                continue
            tabs[name] = [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in rows]
        parts.append((st, bases, worker, tabs))
    # 27 Nov 2026: a question or object id outside the index's form (Q:DOSSIER_PURSUING_STACKS:MP-D13-001,
    # Q:lochak-schneps-q1.1) is written in it, lowercase with every other run of characters as '-', in every cell that names
    # it; an id so written that another question or object already has is not used (the row is left out, as before)
    # an id list joined by ';' with no spaces (O:fundamental-groups;O:topoi, SA28_30_31) is the index's list
    for _, _, _, t in parts:
        for name, cols in (("ENTRIES.tsv", ("questions", "objects")), ("QUESTIONS.tsv", ("objects",))):
            for d in t.get(name, []):
                for k in cols:
                    toks = [x.strip() for x in re.split(r"\s*;\s*", d[k]) if x.strip()]
                    if ";" in d[k] and toks and all(re.match(r"^[QOE]:\S+$", x) for x in toks):
                        d[k] = SEP.join(toks)
    idren = {}
    for name, col, pre, text in (("QUESTIONS.tsv", "qid", "Q:", "question"), ("OBJECTS.tsv", "oid", "O:", "name")):
        form = IDFORM[pre]
        mine = {}  # the slice's own ids of the form, with their text
        for _, _, _, t in parts:
            for d in t.get(name, []):
                mine.setdefault(d[col].strip(), d[text].strip())
        taken = set(have[name]) | other_ids | set(mine)
        for _, _, _, t in parts:
            for d in t.get(name, []):
                x = d[col].strip()
                if x.startswith(pre) and not form.match(x) and x not in idren and x not in have[name] and x not in other_ids:
                    y = pre + re.sub(r"[^a-z0-9.-]+", "-", x[2:].lower()).strip("-.")
                    m = have[name].get(y)  # the same row taken in before under that id (a regenerated slice) is no clash
                    # the same question when one wording extends the other (the root restates a worker's question and
                    # adds its direction: '... the lost cone data' / '... the lost cone data - Use enhanced derived ...')
                    ext = lambda a, b: len(min(a, b, key=len)) >= 20 and (a.startswith(b) or b.startswith(a))
                    # and the run's own two forms of one problem id in one slice (Q:DOSSIER_PURSUING_STACKS:MP-SA24-01 and
                    # Q:dossier-pursuing-stacks-mp-sa24-01) are one question, whatever their wordings: the first's is kept
                    same = (m is not None and y not in other_ids and ext(m[text].strip(), d[text].strip())) or (
                        y in mine and y not in other_ids and (m is None or ext(m[text].strip(), d[text].strip())))
                    if form.match(y) and (y not in taken or same) and y not in idren.values():
                        idren[x] = y  # the same question twice (the root's and a worker's id): one row, cells united
    if idren:
        for _, _, _, t in parts:
            for rows in t.values():
                for d in rows:
                    for k, v in d.items():
                        if v and any(x.strip() in idren for x in v.split(SEP)):
                            d[k] = SEP.join(idren.get(x.strip(), x) for x in v.split(SEP))
    for st, bases, worker, tabs in parts:
        # objects and questions first: the ids the entries may name
        for d in tabs.get("OBJECTS.tsv", []):
            if not IDFORM["O:"].match(d["oid"]) and d["oid"] not in have["OBJECTS.tsv"]:
                left.append("OBJECTS %s: bad oid" % d["oid"])
                continue
            m = have["OBJECTS.tsv"].get(d["oid"])
            aw = d["also_written_as"]
            if m and d["name"].strip() and d["name"].strip() != m["name"].strip():  # 27 Nov 2026: the run's own wording of an
                aw = SEP.join(dict.fromkeys(x for x in aw.split(SEP) + [d["name"].strip()] if x.strip()))  # object kept
            out["OBJECTS.tsv"].append([d["oid"], m["name"] if m else d["name"], aw,
                                       (m["defined_at"] if m else places(d["defined_at"], bases, lost, "OBJECTS " + d["oid"])
                                        if PLACE.match(d["defined_at"].strip() or "x") else d["defined_at"]),
                                       BY(d["recorded_by"], worker), d["date"] or D])
        for d in tabs.get("QUESTIONS.tsv", []):
            if not IDFORM["Q:"].match(d["qid"]) and d["qid"] not in have["QUESTIONS.tsv"]:
                left.append("QUESTIONS %s: bad qid" % d["qid"])
                continue
            m = have["QUESTIONS.tsv"].get(d["qid"])
            # 27 Nov 2026 (STACKS_EXT_01): an asked_at cell written as a citation ('cite: ...') is not a place. For a
            # question the index has, it is dropped (the index's places stay); for a new one it is left out, with a to-do
            cells_q = [c.strip() for c in d["asked_at"].split(SEP.strip()) if c.strip()]
            cites_q = [c for c in cells_q if c.startswith("cite:")]
            if cites_q and not m:
                left.append("QUESTIONS %s: asked_at given as a citation, not a place: %s" % (d["qid"], " | ".join(cites_q)))
            asked = places(SEP.join(c for c in cells_q if not c.startswith("cite:")), bases, lost, "QUESTIONS " + d["qid"])
            out["QUESTIONS.tsv"].append([d["qid"], m["question"] if m else d["question"],
                                         (m["parent"] if m and m["parent"].strip() else d["parent"]), d["objects"], asked,
                                         BY(d["recorded_by"], worker), d["date"] or D])
        for d in tabs.get("ENTRIES.tsv", []):
            eid = d["eid"].strip()
            d["kind"] = d["kind"].strip().lower()
            if d["kind"] not in ENTRY_KINDS:
                left.append("ENTRIES %s: kind %r" % (eid, d["kind"]))
                continue
            for k in ("statement_at", "provenance"):  # 27 Nov 2026: a cell quoted as a CSV field in a table read unquoted
                d[k] = unq(d[k])
            if d["statement_at"].strip().startswith("cite:") and ATTACHED.search(d["statement_at"]):
                # 30 Nov 2026: our own result from another run, cited from the copy this run was given (attached_ours);
                # its also_at and proof_at, written so too, are placed the same way
                got, miss = attached_ours(d["statement_at"])
                lost.extend("ENTRIES %s: not in the cited run's return: %s" % (eid, x[:160]) for x in miss)
                if got:
                    d["statement_at"] = SEP.join(got)
                    for k in ("also_at", "proof_at"):
                        if d[k].strip().startswith("cite:"):
                            g2, m2 = attached_ours(d[k], prev=got[0])
                            d[k] = SEP.join(g2)
                            lost.extend("ENTRIES %s %s: not in the cited run's return: %s" % (eid, k, x[:160]) for x in m2)
            if d["statement_at"].strip().startswith("cite: "):
                # 27 Nov 2026: a reference entry written 'cite: author ; title ; year ; locator' (the dossiers) is one
                # citation: its parts joined by commas (statement_at takes one place); its provenance as the run wrote it
                d["statement_at"] = "cite: " + re.sub(" *;( *;)* +", ", ", d["statement_at"].strip()[6:])
            if d["statement_at"].strip().startswith(("cite: ", "read:")):
                sts = [d["statement_at"].strip()]  # 27 Nov 2026: a citation keeps its backslashes (R{\"a}ume), not '/'
            else:
                sts = [x for x in places(d["statement_at"], bases, lost, "ENTRIES " + eid).split(SEP) if x]
            st_at = sts[0] if sts else ""
            also = places(d["also_at"], bases, lost, "ENTRIES %s also_at" % eid, prev=st_at, ids_ok=True)
            if len(sts) > 1:  # 27 Nov 2026: a statement written at several places ('a.tex;b.tex'): the first; the others copies
                also = SEP.join(dict.fromkeys(sts[1:] + [x for x in also.split(SEP) if x]))
            # 27 Nov 2026: a proof_at piece that says there is no proof ('Definition or illustrative example', 'no separate
            # proof claimed'; DOSSIER_STRATIFIED_FORMS_TEACHING) is the run's empty proof_at, not a lost place
            d["proof_at"] = SEP.join(x for x in d["proof_at"].split(SEP) if not re.match(
                r"(?i)^\s*(no (separate )?proof|definition|illustrative example|not proved|none\b)", x))
            proof = places(d["proof_at"], bases, lost, "ENTRIES %s proof_at" % eid, prev=st_at, ids_ok=True)
            m = have["ENTRIES.tsv"].get(eid)
            if not m and st_at and not st_at.startswith("cite:") and not page_copy(d["statement_at"], st_at):
                twins = [x for x in by_file.get(st_at.rpartition(":")[0], []) if overlap(x["statement_at"], st_at)]
                if len(twins) == 1:  # rule 4: the same statement under the index's eid
                    renamed[eid] = twins[0]["eid"]
                    m = twins[0]
            if m:
                key = m["eid"]
                extra = [x for x in [st_at] + also.split(SEP)
                         if x and x != m["statement_at"] and x.rpartition(":")[0] != m["statement_at"].rpartition(":")[0]]
                runids = SEP.join(x for x in [d["run_ids"]] + ([eid.split(":", 1)[1]] if key != eid else []) if x)
                out["ENTRIES.tsv"].append([key, m["kind"], m["statement_at"], SEP.join(dict.fromkeys(extra)), runids,
                                           m["proof_at"], d["questions"], d["objects"], m["provenance"],
                                           BY(d["recorded_by"], worker), d["date"] or D])
                continue
            if not st_at:
                left.append("ENTRIES %s: no place left" % eid)
                continue
            prov = canon_pro(d["provenance"].strip())  # 27 Nov 2026: the Pro-mode model under its exact name
            if not re.match(r"^(ours|known|outside): \S", prov):
                prov = "ours: %s (%s)" % (run, PRO_CANON)
            elif prov.startswith("ours:") and not re.search(
                    r"(?i)gpt|claude|opus|fable|sonnet|haiku|gemini|astra|codex|\bsol\b|deep think", prov):
                # 27 Nov 2026: the run's own 'ours: dossier record of ...' names no model; the README requires it
                prov += " (%s: %s)" % (run, PRO_CANON)
            if prov.startswith("ours:") and eid.startswith("E:stacks:") and st_at.startswith("cite:"):
                # 30 Nov 2026: a Stacks Project result cited by its tag is known, whatever the run wrote (STACKS_PLACE_AG
                # cp22: 5 of 1,077 such rows said 'ours: STACKS_PLACE_AG', which rebuild 68's check refused)
                prov = "known: The Stacks Project (the run wrote %s)" % prov
            if prov.startswith("ours:") and st_at.startswith("cite:"):
                # 30 Nov 2026: a result of ours whose statement is still a citation has no place the check takes (it takes
                # 'cite:' only for known or outside results): left out, with its reason, rather than stopping the rebuild
                left.append("ENTRIES %s: a result of ours written as a citation, no place found: %s" % (eid, st_at[:120]))
                continue
            out["ENTRIES.tsv"].append([eid, d["kind"], st_at, also, d["run_ids"], proof, d["questions"], d["objects"],
                                       prov, BY(d["recorded_by"], worker), d["date"] or D])
    # a bare id in a check or link row (the run's statement id H0A2.1.107, or RUN:ID) names the entry whose run_ids carry it
    alias, amb = {}, set()
    for r in out["ENTRIES.tsv"]:
        for x in r[4].split(SEP):
            x = x.strip()
            for k in {x, x.split(":", 1)[1] if x.startswith(run + ":") else x}:
                if k and alias.get(k, r[0]) != r[0]:
                    amb.add(k)
                alias.setdefault(k, r[0])

    def ren(x):
        x = x.strip()
        x = renamed.get(x, x)
        if x.startswith(("E:", "Q:", "O:")) or x in amb:
            return x
        return alias.get(x, x)
    # 27 Nov 2026: an entry's id where an entry's also_at or proof_at would have a place ('@@id', places()) is that entry's
    # statement, now that every entry is read
    st_of = {k: v["statement_at"] for k, v in have["ENTRIES.tsv"].items()}
    st_of.update({r[0]: r[2] for r in out["ENTRIES.tsv"]})
    for r in out["ENTRIES.tsv"]:
        for c, col in ((3, "also_at"), (5, "proof_at")):
            if "@@" not in r[c]:
                continue
            keep = []
            for x in r[c].split(SEP):
                if not x.startswith("@@"):
                    keep.append(x)
                    continue
                t = x[2:]
                own = "E:%s:%s" % (run, t)
                e = ren(t) if t.startswith("E:") else (alias.get(t) if t not in amb else None) or (own if own in st_of else "")
                p = st_of.get(renamed.get(e, e), "")
                if p.startswith(("cite:", "read:")):
                    lost.append("ENTRIES %s %s: names entry %s, whose statement is a citation, not a place" % (r[0], col, e))
                elif p:
                    keep.append(p) if p != r[2] else None
                else:
                    lost.append("ENTRIES %s %s: not a place, nor an entry of the run or the index: %s" % (r[0], col, t[:160]))
            r[c] = SEP.join(dict.fromkeys(x for x in keep if x))
    for st, bases, worker, tabs in parts:
        # 27 Nov 2026: a link cell that names several entries ('E:X:a ; E:X:b', CLOSING_UP_PVSNP cp08) is one link to each
        _links = []
        for d in tabs.get("LINKS.tsv", []):
            ends = [x.strip() for x in d["b"].split(SEP) if x.strip()] if SEP in d["b"] else [d["b"]]
            _links += [dict(d, b=x) for x in ends]
        for d in _links:
            if LETTERS(d["kind"]) not in LINK_NORM and LETTERS(d["kind"]) in RUN_LINKS:
                d["map"] = "(the run's kind: %s) %s" % (d["kind"].strip(), d["map"].strip())
                d["kind"] = RUN_LINKS[LETTERS(d["kind"])]
            d["kind"] = LINK_NORM.get(LETTERS(d["kind"]), d["kind"].strip())
            if d["kind"] not in LINK_KINDS:
                left.append("LINKS %s %s %s: kind" % (d["a"], d["kind"], d["b"]))
                continue
            if SEP in d["via"]:  # 27 Nov 2026: several ids in via (the index takes one): named in the map instead
                d["map"] = (d["map"].strip() + " | " if d["map"].strip() else "") + "jointly via " + d["via"].strip()
                d["via"] = ""
            if d["via"].strip() and not d["via"].strip().startswith(("E:", "Q:", "O:")):  # words in the via column: the map
                d["map"] = (d["map"].strip() + " | " if d["map"].strip() else "") + d["via"].strip()
                d["via"] = ""
            w = d["written_at"].strip()
            if w.startswith("cite:"):  # 30 Nov 2026 (ARCHIVE_SA_REMAINDERS): a link read from a cited source is 'read:' it
                w = "read: " + w[5:].strip()
            w = w if w.startswith("read:") else (places(w, bases, lost, "LINKS %s %s" % (d["a"], d["b"])).split(SEP)[0])
            if not w:
                w = "read: the run's own link table (%s), its place not found" % st
            out["LINKS.tsv"].append([ren(d["a"]), d["kind"], ren(d["b"]), ren(d["via"]) if d["via"] else "", d["map"], w,
                                     BY(d["recorded_by"], worker), d["date"] or D])
        for d in tabs.get("CHECKS.tsv", []):
            own = d["type"].strip()
            d["type"] = CHECK_NORM.get(LETTERS(own), RUN_TYPES.get(LETTERS(own), own))
            if d["type"] != own and LETTERS(own) in RUN_TYPES:  # a run's own name for its check: kept in the scope
                d["scope"] = "(the run's type: %s) %s" % (own, d.get("scope", "").strip())
            if d["type"] not in CHECK_TYPES:
                left.append("CHECKS %s: type %r" % (d["eid"], d["type"]))
                continue
            rec = places(d["record_at"], bases, lost, "CHECKS " + d["eid"])
            if not rec:
                left.append("CHECKS %s: no record place left" % d["eid"])
                continue
            if re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T", d["date"].strip()):  # 27 Nov 2026: a full timestamp: its day
                d["date"] = d["date"].strip()[:10]
            out["CHECKS.tsv"].append([ren(d["eid"]), d["date"], model_name(d["who"], worker, run, cp), d["type"],
                                      d["scope"] or "(scope not given)", d["found"] or "(not stated)", rec,
                                      BY(d["recorded_by"], worker)])
        for d in tabs.get("TODO.tsv", []):
            owner = d["owner"].strip()
            if not owner or re.search(r"(?i)astra|gpt|effort|worker", owner):  # a model named as owner: the run acts
                owner = run
            out["TODO.tsv"].append([d["action"], ren(d["target"]), owner, d["why"], BY(d["recorded_by"], worker),
                                    d["date"] or D])
    # ids the rows name that nobody defines: those rows are left out (reported)
    defined = set(have["ENTRIES.tsv"]) | set(have["QUESTIONS.tsv"]) | set(have["OBJECTS.tsv"]) | other_ids
    defined |= {r[0] for k in ("ENTRIES.tsv", "QUESTIONS.tsv", "OBJECTS.tsv") for r in out[k]}
    for k, cols in (("ENTRIES.tsv", (6, 7)), ("QUESTIONS.tsv", (3,))):
        for r in out[k]:
            for c in cols:
                keep = [x for x in r[c].split(SEP) if x.strip() and x.strip() in defined]
                gone = [x for x in r[c].split(SEP) if x.strip() and x.strip() not in defined]
                if gone:
                    left.append("%s %s: %s not defined anywhere (dropped from the cell)" % (k, r[0], ", ".join(gone)))
                r[c] = SEP.join(keep)
    for k, cols in (("LINKS.tsv", (0, 2)), ("CHECKS.tsv", (0,))):
        kept = []
        for r in out[k]:
            bad = [r[c] for c in cols if r[c] not in defined] + ([r[3]] if k == "LINKS.tsv" and r[3] and r[3] not in defined else [])
            if bad:
                left.append("%s %s: %s not defined anywhere (row left out)" % (k, r[0], ", ".join(bad)))
            else:
                kept.append(r)
        out[k] = kept
    # one row per id (a worker's table and the root's may both carry it): the first, with the list cells united
    for k, lists in (("ENTRIES.tsv", (3, 4, 6, 7)), ("QUESTIONS.tsv", (3, 4)), ("OBJECTS.tsv", (2,))):
        seen = {}
        for r in out[k]:
            if r[0] in seen:
                if k == "ENTRIES.tsv" and r[2] and r[2] != seen[r[0]][2] and not r[2].startswith(("cite:", "read:")):
                    r[3] = SEP.join(x for x in [r[2]] + r[3].split(SEP) if x.strip())  # 27 Nov 2026: the other row's
                    # statement place is a copy of the statement, not dropped
                for c in lists:
                    seen[r[0]][c] = SEP.join(dict.fromkeys(x for x in seen[r[0]][c].split(SEP) + r[c].split(SEP) if x.strip()))
            else:
                seen[r[0]] = r
        out[k] = list(seen.values())
    # a run's root INDEX_STAGING may repeat its workers' rows (26 Nov 2026: CLOSING_UP_PVSNP's root table carries every
    # check row of workbench/records/*/INDEX_STAGING again): one row per event and per link, the first (the root's)
    for k, key in (("CHECKS.tsv", lambda r: (r[0], r[6], r[1], r[3], r[4], r[5])), ("LINKS.tsv", lambda r: (r[0], r[1], r[2], r[5], r[4])),
                   ("TODO.tsv", lambda r: (r[0], r[1]))):
        seen_, kept_ = set(), []
        for r in out[k]:
            if key(r) not in seen_:
                seen_.add(key(r))
                kept_.append(r)
        out[k] = kept_
    # 30 Nov 2026 (rebuild 68): a run's timestamp or annotated date where the standard wants the day ('2026-11-30
    # 00:15:36 UTC', '2026-11-29; recorded 23:52:14 UTC': FRANKL_BY_ZEROS cp05) is taken as the day; a PDF place, with a
    # line range that means nothing in a PDF ('main.pdf:1-10768', GIUGA_AGOH cp05) or with none (VOL_III_D cp13's library
    # PDFs), is the whole file as the index measures files (its newlines plus one), which is what the run named
    def whole_pdf(m):
        p = m.group(1)
        try:
            n = open(os.path.join(DOCS, p), "rb").read().count(b"\n") + 1
        except OSError:
            return m.group(0)
        return "%s:1-%d" % (p, n)
    for k in out:
        for r in out[k]:
            for i, col in enumerate(HEAD[k]):
                c = r[i] if i < len(r) else ""
                if col == "date" and re.match(r"^\d{4}-\d{2}-\d{2}\D", c or ""):
                    r[i] = c[:10]
                elif col.endswith("_at") and c and ".pdf" in c.lower():
                    r[i] = SEP.join(re.sub(r"^(.+?\.pdf)(?::\d+(?:-\d+)?)?$", whole_pdf, x.strip(), flags=re.I)
                                    for x in c.split(SEP))
    for k in out:  # the 67c rule: no free text that matches the name filter
        for r in out[k]:
            for i, c in enumerate(r):
                if FILTER.search(c) and HEAD[k][i] not in ("eid", "qid", "oid", "a", "b", "via", "statement_at", "also_at",
                                                            "proof_at", "asked_at", "written_at", "record_at"):
                    r[i] = "(text withheld: it matches the 67c name filter)"
    if len(left + lost) <= 20:
        for x in left + lost:
            out["TODO.tsv"].append(["read and enter by hand: " + x[:300], "", "main",
                                    "the return's own index row could not be taken in as written (intake_staging.py)",
                                    "intake_staging.py, run by " + MAIN + ", agent main", D])
    else:  # 27 Nov 2026: one to-do for many (a dossier lost thousands of second places), the list in the slice folder
        kinds = collections.Counter(x.split(": ")[1] if x.count(": ") >= 2 else "other" for x in left + lost)
        out["TODO.tsv"].append(["read and enter by hand the %d rows or places of %s's own index tables that the intake could "
                                "not take in as written (%s; the list: staging/%s/LEFT_AND_LOST.txt)" % (
                                    len(left + lost), run, "; ".join("%s %d" % kv for kv in kinds.most_common(5)),
                                    slice_name), "", "main",
                                "the return's own index rows could not be taken in as written (intake_staging.py)",
                                "intake_staging.py, run by " + MAIN + ", agent main", D])
    print("%s: %s (%s); staging folders: %s" % (run, folder, "checkpoint " + cp if cp else stamp, ", ".join(stagings)))
    print("rows:", {k: len(v) for k, v in out.items()}, "| renamed to the index's eid:", len(renamed),
          "| ids written in the index's form:", len(idren), "| places not found:", len(lost), "| rows left out:", len(left),
          "| packet:", pk or "none")
    for x in (lost + left)[:12]:
        print("  ", x[:200])
    for a, b in sorted(renamed.items())[:60]:
        print("   renamed", a, "->", b)
    if dry:
        return
    od = os.path.join(sdir, slice_name)
    os.makedirs(od, exist_ok=True)
    if "--keep-old-rows" not in sys.argv:
        gone = supersede(od, out, master)
        if gone:
            print("superseded rows of the slice's previous version taken out of the master:", gone)
    for k, head in HEAD.items():
        with open(os.path.join(od, k), "w", encoding="utf-8", newline=NL) as f:
            f.write(TAB.join(head) + NL)
            for r in out[k]:
                f.write(TAB.join(str(c).replace(TAB, " ").replace(NL, " ") for c in r) + NL)
    if len(left + lost) > 20:
        with open(os.path.join(od, "LEFT_AND_LOST.txt"), "w", encoding="utf-8", newline=NL) as f:
            f.write(NL.join(left + lost) + NL)
    elif os.path.exists(os.path.join(od, "LEFT_AND_LOST.txt")):  # 27 Nov 2026: an earlier version's list is not this one's
        os.remove(os.path.join(od, "LEFT_AND_LOST.txt"))
    with open(os.path.join(od, "README.md"), "w", encoding="utf-8", newline=NL) as f:
        f.write("Generated by `python -I -B intake_staging.py %s` from %s (%s): the run's own index tables, taken in by %s. "
                "Regenerate after a newer checkpoint of the run is filed.\n" % (run, ", ".join(stagings), D, MAIN))
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "check_index.py"), od, "--quiet"], capture_output=True,
                       text=True, encoding="utf-8")
    print(r.stdout.strip()[-1500:])


if __name__ == "__main__":
    main()
