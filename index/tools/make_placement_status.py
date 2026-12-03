"""W3e for our own results (main 329fb1e6, Claude Opus 5.5 at effort max, 30 Nov 2026; task_notes/STEP12_COVERAGE_MAP_20261130.md,
design point 2): where each of our algebraic-geometry results stands against the Stacks project, as the STACKS_PLACE_AG
run has placed it, carried by the index as a derived table keyed by eid. The placements the run found are already
links of the index (same / generalizes / special_case_of a Stacks tag, merged with the run's own staging tables at
rebuilds 68-70); a link cannot say that a result has no Stacks home (new), that its comparison is unresolved, or which
Stacks part and chapter it belongs to. This table says it, for every result in the run's scope, as of the checkpoint
named in each row.

Reads (the newest checkpoint of the run in stacks_format_library/returns/, or the one given): ROW_STATE.tsv (each
result's state and group), BUCKETS.tsv (its subject home), PLACEMENT.tsv (per group: the relation to the pinned Stacks
project and the supplied AI-integrated edition, the target tag); and the index's ENTRIES.tsv (whether the eid is an
entry). Writes PLACEMENT_STATUS.tsv here (one row per result), and prints the counts.
Rerun after a newer checkpoint of STACKS_PLACE_AG is filed:
    python -I -B results_index/make_placement_status.py [RETURN_FOLDER]"""
import collections
import csv
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
csv.field_size_limit(10**8)
D = Path("~/Documents")
HERE = D / "results_index"
RET = D / "stacks_format_library/returns"


def newest_return():
    best = None
    for p in RET.glob("STACKS_PLACE_AG_*_unzipped"):
        m = re.search(r"(checkpoint_(\d+)|final)", p.name)
        if not m or not (p / "ROW_STATE.tsv").exists():
            continue
        rank = 10**6 if m.group(1) == "final" else int(m.group(2))
        if best is None or rank > best[0]:
            best = (rank, p)
    return best[1] if best else None


def rows(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


src = Path(sys.argv[1]) if len(sys.argv) > 1 else newest_return()
if src is None:
    sys.exit("no STACKS_PLACE_AG return with ROW_STATE.tsv")
m = re.search(r"STACKS_PLACE_AG_(checkpoint_\d+|final)_(\d{8}T\d{4}Z)", src.name)
as_of = f"STACKS_PLACE_AG {m.group(1).replace('_', ' ')} ({m.group(2)})" if m else f"STACKS_PLACE_AG ({src.name})"
state = rows(src / "ROW_STATE.tsv")
bucket = {r["eid"]: r for r in rows(src / "BUCKETS.tsv")}
place = collections.defaultdict(list)
for r in rows(src / "PLACEMENT.tsv"):
    place[r["group_id"]].append(r)
with open(HERE / "ENTRIES.tsv", encoding="utf-8", newline="") as f:
    in_index = {r["eid"] for r in csv.DictReader(f, delimiter="\t")}

COLS = ["eid", "placement", "stacks_tags", "target_labels", "state", "group_id", "home_part", "home_chapter",
        "home_title", "outside_reference", "in_index", "as_of", "source"]
out = []
c_place, c_state, missing = collections.Counter(), collections.Counter(), 0
for r in state:
    eid = r["eid"]
    ps = place.get(r.get("group_id") or "", [])
    rel = sorted({p["relation"] for p in ps if p.get("relation")})
    # a group placed more than once (several comparisons recorded) keeps each relation; no placement row yet: blank
    placement = ";".join(rel)
    b = bucket.get(eid, {})
    ok = eid in in_index
    missing += not ok
    out.append({"eid": eid, "placement": placement,
                "stacks_tags": ";".join(dict.fromkeys(p["target_tag"] for p in ps if p.get("target_tag"))),
                "target_labels": ";".join(dict.fromkeys(p["target_label"] for p in ps if p.get("target_label"))),
                "state": r.get("state", ""), "group_id": r.get("group_id", ""),
                "home_part": b.get("stacks_part", ""), "home_chapter": b.get("stacks_chapter", ""),
                "home_title": b.get("chapter_title", ""), "outside_reference": b.get("outside_reference", ""),
                "in_index": "yes" if ok else "no", "as_of": as_of,
                "source": str(src.relative_to(D)).replace("\\", "/")})
    c_place[placement or "(not compared yet)"] += 1
    c_state[r.get("state", "")] += 1
tmp = HERE / "PLACEMENT_STATUS.tsv.tmp"
with open(tmp, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(out)
tmp.replace(HERE / "PLACEMENT_STATUS.tsv")
print(f"PLACEMENT_STATUS.tsv: {len(out)} results, as of {as_of}; {missing} eids not entries of the index")
print("placement:", dict(c_place.most_common()))
print("state:", dict(c_state.most_common()))
