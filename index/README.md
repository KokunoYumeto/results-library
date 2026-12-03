# Raw results index

This folder of the [results library](https://github.com/KokunoYumeto/results-library) holds the raw index that the library is built from (until 3 December 2026 it had a repository of its own, raw-results-index).

A raw, tagged pile of results. Most of it has not been processed into anything refined or publishable, and some of it
not at all. There may be things in here that are interesting but that no one has really checked. It is put here in case
somebody wants to dig through it for things we missed, or for things that are interesting regardless.

It is dumped here for the sake of public access to information. Otherwise it would stay on one machine, and whatever
knowledge is in it would be wasted, on the off chance that anybody has the compute time, the inclination or the
masochistic tendencies required to sort through it instead of just reading papers. For finished results, read the
papers: ours are on Hexagon (https://hexagonmath.org).

## What it is

The index of an AI-produced research programme: the results stated by its research runs (ChatGPT Pro, Codex, Claude and
other models), by its notes and papers, and the outside results they rely on. Each result is an entry, tagged by the
questions and objects it is about and by area, with what it rests on, what it implies, and every check of it that has a
record. Most entries were filled in mechanically from the runs' own files, by exact syntax. Nothing in that layer was
judged, and an entry being here says nothing about whether it is true.

This snapshot (30 Nov 2026, 14:15 UTC):
- 71,234 entries: 43,935 claims, 9,371 propositions, 8,314 theorems, 5,890 lemmas, 2,764 corollaries, 394 conjectures,
  222 counterexamples, 221 computations and 123 constructions. 49,335 are results of our runs and notes, 20,113 are
  known results and 1,786 are outside results we rely on;
- 45,874 links, 162,615 check records, 5,546 questions, 467 objects and 4,013 open to-dos;
- 50,382 statement texts.

2,482 of the theorems from our runs have no recorded check at all. That is one place to start digging.

## Getting the tables

The tables are the assets of the newest release (https://github.com/KokunoYumeto/results-library/releases/tag/pile-20261130T1415Z),
gzipped, with their SHA-256 sums in `SHA256SUMS`:

    gh release download pile-20261130T1415Z --repo KokunoYumeto/results-library
    curl -LO https://github.com/KokunoYumeto/results-library/releases/download/pile-20261130T1415Z/ENTRIES.tsv.gz

The tables are tab-separated UTF-8 with a header row. Cells contain no tabs and are not quoted. A list inside a cell is
separated by ` ; `.

| File | One row is |
|---|---|
| `ENTRIES.tsv` | a result: eid, kind, statement_at, also_at, run_ids, proof_at, questions, objects, provenance, recorded_by, date |
| `TEXT.jsonl` | the statement text of an entry, one JSON object per line: eid, place, sha256, text |
| `LINKS.tsv` | a link from a to b: a, kind, b, via, map, written_at, recorded_by, date. The kinds: rests_on, conditional_on, same, special_case_of, generalizes, sharpens, settles, partly_settles, refutes, reduces_to |
| `CHECKS.tsv` | one recorded check of an entry: eid, date, who, type, scope, found, record_at, recorded_by |
| `QUESTIONS.tsv` | a question (a conjecture, a problem, a run's main question), with its parent |
| `OBJECTS.tsv` | a mathematical object, with every notation it is written in |
| `TODO.tsv` | what remains to be done: a place not found, a link to verify, a check nobody has made |
| `RUN_MODELS.tsv` | the model and effort of each run |
| `AREA_MAP.tsv`, `OBJECT_MAP.tsv`, `PARTITION.tsv` | how entries are assigned to areas and objects |
| `PLACEMENT_STATUS.tsv` | where results stand against the Stacks project |
| `MERGE_LOG.tsv`, `CONFLICTS.tsv`, `RETIRED_TODOS.tsv` | the index's own bookkeeping |

`INDEX_STANDARD.md` is the standard the tables follow, written for the agents that fill them. `AREAS.md` lists the
areas, and `COVERAGE.md` says which bodies of work the index covers. `tools/` holds the scripts that build the index.
They expect our machine's folders, so they are there to be read, not run.

A place (statement_at, proof_at, written_at, record_at) is a path on our machine, relative to the project folder, with
a line range; `~` stands for the home folder. The files themselves are not here, so read a place as the name of where a
statement sits. The statement texts are in `TEXT.jsonl`.

## Querying it

    # how many entries of each kind
    zcat ENTRIES.tsv.gz | awk -F'\t' 'NR>1{print $2}' | sort | uniq -c | sort -rn

    # every counterexample, with where it comes from
    zcat ENTRIES.tsv.gz | awk -F'\t' '$2=="counterexample"{print $1"\t"$9}'

    # what an entry rests on, and what rests on it
    zcat LINKS.tsv.gz | awk -F'\t' '$1=="E:T1:thm:A" || $3=="E:T1:thm:A"{print $1"\t"$2"\t"$3}'

    # the recorded checks of an entry
    zcat CHECKS.tsv.gz | awk -F'\t' '$1=="E:T1:thm:A"'

    # the entries about an object (its oid is in OBJECTS.tsv)
    zcat ENTRIES.tsv.gz | awk -F'\t' '$8 ~ /O:l2-betti-numbers/'

    # theorems of our runs with no recorded check
    awk -F'\t' 'NR==FNR{if(FNR>1)c[$1]=1;next} FNR>1 && !($1 in c) && $2=="theorem" && $9 ~ /^ours/' \
        <(zcat CHECKS.tsv.gz) <(zcat ENTRIES.tsv.gz)

In Python, the statements that mention a word:

    import gzip, json, re
    for line in gzip.open("TEXT.jsonl.gz", "rt", encoding="utf-8"):
        d = json.loads(line)
        if d["text"] and re.search(r"moonshine", d["text"], re.I):
            print(d["eid"], d["place"])

## What is left out

- The statement texts of known and outside results, which are other authors' words. Their entries, citations and
  places are here.
- Texts from private notes, and texts that quote conversations. Their entries are here.
- Copies of other people's works that the runs were given; the agents' raw staging tables, which are merged into these
  tables; and the per-question surveys, which print every statement text.
- The rows about one work that is kept out of the project.

## Licence

CC0 1.0 Universal (`LICENSE`). The tables, texts and tools are AI-produced. Entries cite other authors' works; those
works are not here.

## How it is made

The results index is rebuilt on our machine as new results come in, and backed up privately after each rebuild. A
public snapshot is made from that backup by leaving out what is listed above, and every file is scanned for personal
data and quotations before it is published. Each snapshot is a release; `SNAPSHOT.json` gives the counts of the newest
one. This snapshot was made public by Claude Opus 5.5 at effort max. Each entry names the model and effort that
produced or recorded it, in its provenance and recorded_by.
