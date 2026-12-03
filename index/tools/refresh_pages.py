"""Keep the index's places on the archive transcription current (main only, 26 Nov 2026). The second passes rewrite pages of
the text of record and retire superseded checkpoint folders while the index points at them:
1. a whole-page archive entry (statement_at text_of_record/pages/C/C_scanNNN.tex:1-N, N the page's length when it was
   entered) gets N set to the page's current length;
2. a check row whose record_at names a second-pass checkpoint folder that no longer exists is repointed to the newest
   folder of the same pass, when the same row number there holds the same event (its first cell and its date); otherwise
   it is reported and left.
Both are applied to the master tables (backed up first, to master_backups/before_refresh_pages_<UTC>) and to every staging
slice's ENTRIES.tsv and CHECKS.tsv, so that re-merges agree.
usage: python -I -B refresh_pages.py [--dry-run]
Main 329fb1e6 (Claude Opus 5.5 at effort max)."""
import datetime
import difflib
import glob
import json
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
NL, TAB = "\n", "\t"
dry = "--dry-run" in sys.argv
PAGE = re.compile(r"^(grothendieck_archive_transcription_20261110/text_of_record/pages/[^:]+\.tex):1-(\d+)$")
SPREC = re.compile(r"^(grothendieck_archive_transcription_20261110/second_pass_returns/)((SP\d+_[A-Z0-9]+_[^/]+?)_(?:checkpoint_"
                   r"\d+_|final(?:_INCOMPLETE)?_|return_)?\d{8}T\d{4}Z_unzipped)(/[^:]+):(\d+)$")
_len, _rows = {}, {}


def length(p):
    if p not in _len:
        try:
            _len[p] = len(open(os.path.join(DOCS, p), encoding="utf-8", errors="replace").read().splitlines())
        except OSError:
            _len[p] = None
    return _len[p]


def row(p, n):
    if p not in _rows:
        try:
            _rows[p] = open(os.path.join(DOCS, p), encoding="utf-8", errors="replace").read().split(NL)
        except OSError:
            _rows[p] = None
    r = _rows[p]
    return r[n - 1].split(TAB) if r and 0 < n <= len(r) else None


ROOT = os.path.join(DOCS, "grothendieck_archive_transcription_20261110", "second_pass_returns")
newest = {}
for d in os.listdir(ROOT) if os.path.isdir(ROOT) else []:
    m = re.match(r"^(SP\d+_[A-Z0-9]+_.+?)_(?:checkpoint_\d+_|final(?:_INCOMPLETE)?_|return_)?(\d{8}T\d{4}Z)_unzipped$", d)
    if m and (m.group(1) not in newest or m.group(2) > newest[m.group(1)][0]):
        newest[m.group(1)] = (m.group(2), d)
stats = {"pages": 0, "repointed": 0, "left": []}


PART = re.compile(r"^(grothendieck_archive_transcription_20261110/text_of_record/pages/[^:]+\.tex):(\d+)-(\d+)$")
TEXTS = {}  # eid -> {place: text} from TEXT.jsonl (the text a range had when it was entered)
try:
    for _ln in open(os.path.join(HERE, "TEXT.jsonl"), encoding="utf-8"):
        if _ln.strip() and "/text_of_record/pages/" in _ln:
            _j = json.loads(_ln)
            TEXTS.setdefault(_j["eid"], {})[_j["place"]] = _j["text"]
except OSError:
    pass
stats["reanchored"], stats["lost"], stats["moved"] = 0, [], []
# a range starting at line 1 is a whole page: every page opens with its \scanpage line, which no statement starts at


def norm(t):
    return " ".join(t.split())


def reanchor(eid, cell):
    """26 Nov 2026: a part of an archive page (a statement at its own lines) whose page the second pass rewrote: find the
    window of the current page most like the text the range had when entered (difflib, ratio >= 0.6) and move the range
    there; otherwise report it."""
    m = PART.match(cell.strip())
    if not m or (m.group(2) == "1" and eid not in TEXTS):
        return cell
    old = TEXTS.get(eid, {}).get(cell.strip())
    if old is None:
        return cell
    try:
        L = open(os.path.join(DOCS, m.group(1)), encoding="utf-8", errors="replace").read().split(NL)
    except OSError:
        stats["lost"].append("%s %s (page missing)" % (eid, cell))
        return cell
    a, b = int(m.group(2)), int(m.group(3))
    if b <= len(L) and norm(NL.join(L[a - 1:b])) == norm(old):
        return cell
    k = max(1, b - a + 1)
    best = (0.0, a, b)
    for w in (k - 2, k - 1, k, k + 1, k + 2):
        if w < 1:
            continue
        for s in range(0, max(1, len(L) - w + 1)):
            r = difflib.SequenceMatcher(None, norm(old), norm(NL.join(L[s:s + w])), autojunk=False).ratio()
            if r > best[0]:
                best = (r, s + 1, s + w)
    if best[0] >= 0.6:
        stats["reanchored"] += 1
        new = "%s:%d-%d" % (m.group(1), best[1], best[2])
        stats["moved"].append((eid, new, NL.join(L[best[1] - 1:best[2]])))
        return new
    stats["lost"].append("%s %s (best %.2f)" % (eid, cell, best[0]))
    return cell


def fix_page(cell, eid=""):
    m = PAGE.match(cell.strip())
    if not m:
        return reanchor(eid, cell) if eid else cell
    n = length(m.group(1))
    if n and n != int(m.group(2)):
        stats["pages"] += 1
        return "%s:1-%d" % (m.group(1), n)
    return cell


def fix_record(cell, first, date):
    out = []
    for part in cell.split(" ; "):
        m = SPREC.match(part.strip())
        if m and not os.path.isdir(os.path.join(DOCS, m.group(1) + m.group(2))):
            new = newest.get(m.group(3))
            p2 = m.group(1) + new[1] + m.group(4) if new else None
            r2 = row(p2, int(m.group(5))) if p2 else None
            if r2 and r2[0].strip() == first and date[:10] in TAB.join(r2):
                part = "%s:%s" % (p2, m.group(5))
                stats["repointed"] += 1
            else:
                stats["left"].append(part[:160])
        out.append(part)
    return " ; ".join(out)


def process(path, kind):
    lines = open(path, encoding="utf-8").read().split(NL)
    hd = lines[0].split(TAB)
    changed = False
    for i, ln in enumerate(lines[1:], 1):
        f = ln.split(TAB)
        if len(f) != len(hd):
            continue
        if kind == "ENTRIES":
            # also_at (27 Nov 2026: the corrections' archive pages): whole pages refreshed, each part on its own
            ka = hd.index("also_at")
            na = " ; ".join(fix_page(x) if PAGE.match(x.strip()) else x for x in f[ka].split(" ; ")) if f[ka] else f[ka]
            if na != f[ka]:
                f[ka] = na
                lines[i] = TAB.join(f)
                changed = True
            k = hd.index("statement_at")
            new = fix_page(f[k], f[0])
        else:
            k = hd.index("record_at")
            scope = f[hd.index("scope")]
            first = re.search(r"check row (\S+)", scope)
            new = fix_record(f[k], first.group(1) if first else "", f[hd.index("date")])
        if new != f[k]:
            f[k] = new
            lines[i] = TAB.join(f)
            changed = True
    if changed and not dry:
        open(path, "w", encoding="utf-8", newline=NL).write(NL.join(lines))
    return changed


if not dry:
    bk = os.path.join(HERE, "master_backups", "before_refresh_pages_" +
                      datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    os.makedirs(bk)
    for n in ("ENTRIES.tsv", "CHECKS.tsv"):
        shutil.copy2(os.path.join(HERE, n), bk)
files = [(os.path.join(HERE, "ENTRIES.tsv"), "ENTRIES"), (os.path.join(HERE, "CHECKS.tsv"), "CHECKS")]
files += [(p, "ENTRIES") for p in glob.glob(os.path.join(HERE, "staging", "main*", "ENTRIES.tsv"))]
files += [(p, "CHECKS") for p in glob.glob(os.path.join(HERE, "staging", "main*", "CHECKS.tsv"))]
touched = [os.path.relpath(p, HERE) for p, k in files if process(p, k)]
if stats["moved"] and not dry:  # the moved ranges' texts, so that the next refresh compares against them
    import hashlib
    seen_ = set()
    with open(os.path.join(HERE, "TEXT.jsonl"), "a", encoding="utf-8", newline=NL) as f_:
        for eid_, place_, text_ in stats["moved"]:
            if (eid_, place_) in seen_:
                continue
            seen_.add((eid_, place_))
            f_.write(json.dumps({"eid": eid_, "place": place_, "sha256": hashlib.sha256(text_.encode("utf-8")).hexdigest(),
                                 "text": text_, "merged": datetime.datetime.now(datetime.timezone.utc).strftime(
                                     "%Y%m%dT%H%M%SZ"), "from": "refresh_pages.py"}, ensure_ascii=False) + NL)
print("whole pages refreshed:", stats["pages"], "| parts re-anchored:", stats["reanchored"], "| parts not found:",
      stats["lost"][:5], "| check records repointed:", stats["repointed"], "| files:", touched, "| left:", stats["left"][:5],
      "(dry run)" if dry else "")
