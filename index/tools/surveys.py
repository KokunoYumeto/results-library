"""Build the readable views of the results index from the master tables (main, by script; nothing here is judged).

usage: python -I -B ~/Documents/results_index/surveys.py
Writes surveys/<question slug>.md (one per question: the frontier first, then every entry with its verbatim statement,
places, provenance, links, what it rests on in full with the checks of each, and its checks) and surveys/INDEX.md
(the questions with counts; the objects with the questions they occur in, those shared by several questions first).
Written by main 329fb1e6 (Claude Opus 5.5 at effort max), 25 Nov 2026.
"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "surveys")
SEP = " ; "


def read(name):
    p = os.path.join(HERE, name)
    rows = [r for r in open(p, encoding="utf-8").read().split("\n") if r.strip()] if os.path.exists(p) else []
    if not rows:
        return []
    head = rows[0].split("\t")
    return [dict(zip(head, r.split("\t"))) for r in rows[1:]]


def cells(v):
    return [x.strip() for x in (v or "").split(SEP) if x.strip()]


Q, O, E, L, C, T = (read(n) for n in ("QUESTIONS.tsv", "OBJECTS.tsv", "ENTRIES.tsv", "LINKS.tsv", "CHECKS.tsv", "TODO.tsv"))
qs = {q["qid"]: q for q in Q}
objs = {o["oid"]: o for o in O}
ents = {e["eid"]: e for e in E}
text = {}
tp = os.path.join(HERE, "TEXT.jsonl")
if os.path.exists(tp):
    for ln in open(tp, encoding="utf-8"):
        if ln.strip():
            j = json.loads(ln)
            text[j["eid"]] = j["text"]
out_links, in_links = collections.defaultdict(list), collections.defaultdict(list)
for l in L:
    out_links[l["a"]].append(l)
    in_links[l["b"]].append(l)
checks = collections.defaultdict(list)
for c in C:
    checks[c["eid"]].append(c)
todos = collections.defaultdict(list)
for t in T:
    todos[t["target"]].append(t)


def check_summary(eid):
    cs = checks.get(eid, [])
    if not cs:
        return "no check recorded"
    k = collections.Counter(c["type"] for c in cs)
    return "%d checks (%s)" % (len(cs), ", ".join("%s %d" % kv for kv in k.most_common()))


def closure(eid, kinds=("rests_on",)):
    seen, order, cycles = set(), [], []

    def go(x, path):
        for l in out_links.get(x, []):
            if l["kind"] not in kinds:
                continue
            y = l["b"]
            if y in path:
                cycles.append(" -> ".join(path + [y]))
                continue
            if y not in seen:
                seen.add(y)
                go(y, path + [y])
                order.append(y)
    go(eid, [eid])
    return order, cycles


def name(x):
    if x in objs:
        return "%s (%s)" % (objs[x]["name"], x)
    if x in qs:
        return "%s (%s)" % (qs[x]["question"][:120], x)
    if x in ents:
        return "%s [%s; %s]" % (x, ents[x]["kind"], ents[x]["provenance"].split(":")[0])
    return x


def entry_block(eid):
    e = ents[eid]
    out = ["### %s (%s)" % (eid, e["kind"]), ""]
    st = text.get(eid)
    if st:
        out += ["```tex"] + st.split("\n") + ["```", ""]
    out.append("- statement at: `%s`" % e["statement_at"])
    for col, lab in (("also_at", "also at"), ("proof_at", "proof at"), ("run_ids", "run ids")):
        if e[col]:
            out.append("- %s: %s" % (lab, "; ".join("`%s`" % x for x in cells(e[col]))))
    out.append("- provenance: %s" % e["provenance"])
    if e["objects"]:
        out.append("- objects: %s" % ", ".join(name(o) for o in cells(e["objects"])))
    for l in out_links.get(eid, []):
        out.append("- %s **%s** %s%s; written at `%s`" % (eid, l["kind"], name(l["b"]), (": " + l["map"]) if l["map"] else "",
                                                       l["written_at"]))
    for l in in_links.get(eid, []):
        out.append("- %s **%s** this%s; written at `%s`" % (name(l["a"]), l["kind"], (": " + l["map"]) if l["map"] else "",
                                                        l["written_at"]))
    chain, cyc = closure(eid, ("rests_on", "conditional_on"))
    if chain:
        out.append("- rests on, in full (%d): %s" % (len(chain), "; ".join("%s: %s" % (name(x), check_summary(x)) for x in chain)))
    if cyc:
        out.append("- CYCLES in rests_on: %s" % " | ".join(cyc))
    cs = checks.get(eid, [])
    out.append("- checks: %s" % check_summary(eid))
    for c in sorted(cs, key=lambda c: c["date"]):
        out.append("  - %s | %s | %s | scope: %s | found: %s | record: %s" % (c["date"], c["who"], c["type"], c["scope"], c["found"],
                                                                             c["record_at"]))
    for t in todos.get(eid, []):
        out.append("- to-do (%s): %s; why: %s" % (t["owner"], t["action"], t["why"]))
    return out + [""]


kids = collections.defaultdict(list)
for _q in Q:
    if _q["parent"]:
        kids[_q["parent"]].append(_q["qid"])


def below(qid):  # every question under qid in the tree
    out, stack, seen = [], list(kids.get(qid, [])), set()
    while stack:
        x = stack.pop()
        if x in seen:
            continue
        seen.add(x)
        out.append(x)
        stack += kids.get(x, [])
    return out


def area_survey(qid, about):
    """An area (Q:area-*, AREAS.md) has thousands of results: its survey counts instead of listing them (26 Nov 2026)."""
    q = qs[qid]
    out = ["# %s" % q["question"], "", "`%s`%s" % (qid, ("; parent %s" % name(q["parent"])) if q["parent"] else ""),
           "Asked at: %s" % "; ".join("`%s`" % x for x in cells(q["asked_at"])), "",
           "An area of the index (AREAS.md). Its results carry it in `questions` by AREA_MAP.tsv (the area of their "
           "paper); their statements, places and checks are in the surveys of the specific questions below and in the "
           "tables.", "", "## Sub-areas and questions (%d)" % len(kids.get(qid, [])), ""]
    sub = below(qid)
    settled = {l["b"]: l for qq in [qid] + sub for l in in_links.get(qq, []) if l["kind"] == "settles"}
    partly = {l["b"] for qq in [qid] + sub for l in in_links.get(qq, []) if l["kind"] == "partly_settles"}
    for k in sorted(kids.get(qid, []), key=lambda x: (not x.startswith("Q:area-"), x)):
        n = sum(1 for e in E if k in cells(e["questions"]))
        state = "settled" if k in settled else ("partly settled" if k in partly else "")
        out.append("- [%s](%s.md)%s: %d entries%s; %s" % (k, k[2:], " (%s)" % state if state else "", n,
                                                         ", %d questions below" % len(below(k)) if kids.get(k) else "",
                                                         qs[k]["question"][:150]))
    runs = collections.Counter(e["eid"].split(":")[1] for e in about)
    ck = collections.Counter(e["eid"].split(":")[1] for e in about if checks.get(e["eid"]))
    ind = collections.Counter(e["eid"].split(":")[1] for e in about if any(
        c["type"] in ("independent-re-proof", "computation-or-formal-certificate") for c in checks.get(e["eid"], [])))
    out += ["", "## Results tagged with this area, by run (%d)" % len(about), ""]
    for r, n in runs.most_common():
        out.append("- %s: %d entries; %d with a check row, %d with an independent re-proof or a certificate"
                   % (r, n, ck[r], ind[r]))
    out += ["", "## Questions of this area settled or partly settled (%d settled, %d partly)" % (len(settled), len(partly)),
            ""]
    for b in sorted(set(settled) | partly):
        ls = [l for l in in_links.get(b, []) if l["kind"] in ("settles", "partly_settles")]
        out.append("- %s: %s" % (name(b), "; ".join("%s by %s" % (l["kind"].replace("_", " "), name(l["a"])) for l in ls)))
    return "\n".join(out) + "\n"


def survey(qid):
    q = qs[qid]
    about = [e for e in E if qid in cells(e["questions"])]
    if qid.startswith("Q:area-"):
        return area_survey(qid, about)
    out = ["# %s" % q["question"], "", "`%s`%s" % (qid, ("; parent %s" % name(q["parent"])) if q["parent"] else "")]
    if q["objects"]:
        out.append("Objects: %s" % ", ".join(name(o) for o in cells(q["objects"])))
    out += ["Asked at: %s" % "; ".join("`%s`" % x for x in cells(q["asked_at"])), "", "## Frontier", ""]
    sett = [l for l in in_links.get(qid, []) if l["kind"] in ("settles", "partly_settles")]
    red = [l for l in out_links.get(qid, []) if l["kind"] == "reduces_to"]
    refu = [l for l in L if l["kind"] == "refutes" and (l["b"] == qid or qid in cells(ents.get(l["b"], {}).get("questions", "")))]
    cond = [(e["eid"], l) for e in about for l in out_links.get(e["eid"], []) if l["kind"] == "conditional_on"]
    for l in sett:
        out.append("- **%s** by %s: %s. Checks: %s." % (l["kind"].replace("_", " "), name(l["a"]), l["map"] or "-", check_summary(l["a"])))
        chain, _ = closure(l["a"], ("rests_on", "conditional_on"))
        for x in chain:
            out.append("  - rests on %s: %s" % (name(x), check_summary(x)))
    for l in red:
        out.append("- **reduces to** %s, via %s: %s" % (name(l["b"]), name(l["via"]), l["map"] or "-"))
    for eid, l in cond:
        out.append("- **conditional**: %s on %s: %s" % (eid, name(l["b"]), l["map"] or "-"))
    for l in refu:
        out.append("- **refuted**: %s by %s: %s" % (name(l["b"]), name(l["a"]), l["map"] or "-"))
    if not (sett or red or cond or refu):
        out.append("- nothing recorded yet")
    dep = [l for l in in_links.get(qid, []) if l["kind"] == "conditional_on"]
    if dep:
        state = ("this question is settled (by %s), so these results no longer depend on it" %
                 ", ".join(l["a"] for l in sett if l["kind"] == "settles")) if any(l["kind"] == "settles" for l in sett) \
            else "this question is not settled, so these results are conditional on it"
        out += ["", "Results conditional on this question (%d); %s:" % (len(dep), state)]
        for l in dep:
            out.append("- %s: %s. Checks: %s." % (name(l["a"]), l["map"] or "-", check_summary(l["a"])))
    subs = [x for x in Q if x["parent"] == qid]
    if subs:
        out += ["", "Sub-questions: " + "; ".join(name(x["qid"]) for x in subs)]
    out += ["", "## Entries about it (%d)" % len(about), ""]
    for e in sorted(about, key=lambda e: e["eid"]):
        out += entry_block(e["eid"])
    return "\n".join(out) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    for qid in qs:
        with open(os.path.join(OUT, qid[2:] + ".md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(survey(qid))
    occ = collections.defaultdict(set)
    for e in E:
        for o in cells(e["objects"]):
            for q in cells(e["questions"]):
                occ[o].add(q)
    lines = ["# Results index: questions and objects", "", "## Questions (%d), as a tree under the areas (AREAS.md)" % len(Q),
             ""]
    nq = collections.Counter(q for e in E for q in cells(e["questions"]))
    ncq = collections.Counter()
    for e in E:
        k = len(checks.get(e["eid"], []))
        for q in cells(e["questions"]):
            ncq[q] += k

    def tree(qid, depth):
        q = qs[qid]
        lines.append("%s- [%s](%s.md): %d entries, %d checks; %s" % ("  " * depth, qid, qid[2:], nq[qid], ncq[qid],
                                                                     q["question"][:140]))
        for k in sorted(kids.get(qid, []), key=lambda x: (not x.startswith("Q:area-"), x)):
            if depth < 30:
                tree(k, depth + 1)

    roots = [q["qid"] for q in Q if not q["parent"] or q["parent"] not in qs]
    for r in sorted(roots, key=lambda x: (not x.startswith("Q:area-"), x)):
        tree(r, 0)
    lines += ["", "## Objects, by the number of questions they occur in", ""]
    for o in sorted(objs, key=lambda o: (-len(occ[o]), o)):
        lines.append("- %s: %s" % (name(o), ", ".join(sorted(occ[o])) or "-"))
    open(os.path.join(OUT, "INDEX.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("surveys: %d questions, %d entries, %d links, %d checks, %d to-dos" % (len(Q), len(E), len(L), len(C), len(T)))


if __name__ == "__main__":
    main()
