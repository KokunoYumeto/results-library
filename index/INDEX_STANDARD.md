# The results index: the standard (25 Nov 2026)

Maintained by main (session 329fb1e6, Claude Opus 5.5 at effort max). Agents write into `staging/<agent id>/`; main
checks and merges into the tables here.

## What it is for

Every result of our mathematical work, organized by the mathematics. Scope: the research runs, our own notes and
papers, and the outside results we rely on. For any question or object, anyone should be able to see:
- what we have proved, and where;
- how each result was checked;
- what each result rests on, and what it implies;
- where it touches other fields;
- where the frontier is.

"Anyone" means main after a compaction, an agent, a referee or a reader.

## The six tables

All tables are tab-separated, UTF-8, with the header row exactly as given.

**QUESTIONS.tsv** — `qid  question  parent  objects  asked_at  recorded_by  date`
- A question our work bears on, stated precisely in the field's standard terms: a conjecture, a problem, or a main
  question of a run.
- `parent` is a broader question, if any.
- `asked_at` is a place where our work states it.

**OBJECTS.tsv** — `oid  name  also_written_as  defined_at  recorded_by  date`
- A mathematical object, with one canonical name.
- `also_written_as` lists every notation or name it appears under in our sources, separated by ` ; `. Example: the
  curve with CM by Z[i] is also `j = 1728`, the square lattice, and `Z[i]`.
- `defined_at` is a place, or a standard reference.

**ENTRIES.tsv** — `eid  kind  statement_at  also_at  run_ids  proof_at  questions  objects  provenance  recorded_by  date`
- One result.
- `kind`: one of theorem, proposition, lemma, corollary, computation, counterexample, construction, conjecture, claim.
- `statement_at` is the place of the statement, newest version. `also_at` lists the other places where the same
  statement occurs: older checkpoints, successors, papers, intakes.
  - For a known or outside result whose text is not on disk, write `cite: <exact citation with its locator>`, for
    example `cite: Saias-Weingartner 2009, main theorem, pp. 335-336`. Add a TODO to place the text once a copy exists.
- `run_ids` are the ids under which ledgers and check-event files know this result, always qualified by the run
  (LM7_PUSH:E.65 ; INTAKE_PILE Q02 thm:main ; ...). A bare id is ambiguous: "Q02" names two different things in our
  files.
- `questions` and `objects` are the qids and oids the result is about.
- `provenance` is one of:
  - `ours: <run or note> (<model> at effort <e>)`;
  - `known: <exact citation>`;
  - `outside: <exact citation>`, for a recent result we rely on (Alpoge, Hu, Cureton-Thorner, ...).

**LINKS.tsv** — `a  kind  b  via  map  written_at  recorded_by  date`

The kinds:
- `rests_on`: a's proof uses b.
- `conditional_on`: a is proved assuming b, where b is a question or an outside result.
- `same`: a and b state the same result. `map` gives the identification and what it is up to.
- `special_case_of` and `generalizes`.
- `sharpens`: a proves b's statement in a stronger form, such as explicit constants, fewer exceptions or weaker
  hypotheses. `map` says how.
- `settles` and `partly_settles`: entry a answers question b, or part of it; `map` says which part.
- `refutes`: entry a refutes entry or question b.
- `reduces_to`: question a reduces to question b, and `via` is the entry that proves the reduction. This is how a
  run's "current gate" is recorded.

`written_at` is the place where a source states the link. If you established the link yourself by reading, write
`read: <what you compared>` instead; the link is then your claim.

**CHECKS.tsv** — `eid  date  who  type  scope  found  record_at  recorded_by`
- Every check of the entry that has a record: one row per reading (one checker, one date, one type).
  - `record_at` is the place of the record: the rows of a check-event file (`.../CHECK_EVENTS.tsv:36-41`), or the
    lines of a check report.
  - `found` says only what the record says.
- `type` is one of the rubric's seven: targeted-proof-check, independent-re-proof,
  computation-or-formal-certificate, used-and-rechecked, carried-without-fault, refuted, other.
- A mention of a result is never a check.

**TODO.tsv** — `action  target  owner  why  recorded_by  date`
- What remains to be done: a statement whose place you could not find, a link to verify, a check nobody has made.

## A worked example

`staging/main/` holds main's own records for the T1 paper and OpenAI's Singer manuscript: one question, four
objects, five entries, seven links, seven checks and three to-dos. `surveys/singer-conjecture.md` shows what the
tables turn into. Copy its form.

## Formats

- **Places:** a path relative to `~/Documents`, a colon, then a line range, for example
  `longue_marche_pro_pilot_20261104/answers/X/paper.tex:120-134`.
  - Use the newest version of the source.
  - Files outside Documents are reached with `../`; for example, fork 2's moonshine atlas is
    `../pequalnp_work/moonshine/MOONSHINE_ATLAS.md:904-912`.
  - When a run writes its own crosswalk or link table (a run's `CROSSWALK.tsv`), a link it states has that table's
    row as its `written_at`.
- **Ids:**
  - `Q:` and `O:` followed by a lowercase slug with hyphens (`Q:section-conjecture-finite-fields`, `O:gt-hat-0`).
  - `E:<RUN>:<the run's own id>` when the result has a run id. The same id across a run's checkpoints and successors
    is the same entry. Otherwise use `E:<source slug>:<label>`.
  - Before inventing an id, reuse an existing one: check the tables here and the other agents' staging.
- **recorded_by:** `<model> at effort <e>, agent <id>`.
- **date:** `YYYY-MM-DD`.
- Lists inside a cell are separated by ` ; `.

## Rules

- **Never write a statement's text.** Give its place; the merge copies the text and its sha256 from the source.
- **No status labels** (proved, open, known, new). Status is computed from the links and the checks.
- **What to enter:**
  - every theorem-level result;
  - every counterexample and refutation;
  - every reduction of a main question;
  - every result that another run, note or paper uses.

  Enter a lemma only when another source uses it.
- **The priority is what crosses a source:** results used across runs, outside inputs, the hypotheses results are
  conditional on, and the same result occurring in different places.
- **Same-result links only after reading both statements,** with the map and what it is up to.
- **Your own words go only in `map`, `scope`, `found` and `why`.** Never a quote of the user. Mathematics only.
- **Work from what is already written:** your intakes, notes and staged records, and the runs' ledgers and
  CHECK_EVENTS files. Open a return only to find a place.
- **Before working on anything named,** run `python -I -B ~/Documents/claude_tools/lookup.py NAME`.
- **Check your staging folder until it passes:**
  `python -I -B ~/Documents/results_index/check_index.py staging/<agent id>`. Then report to main.
- **Tag every entry you write** (26 Nov 2026), so that it can be found by subject:
  - `questions`: the area of its paper from `AREAS.md` (a `Q:area-*` qid), and every more specific question it settles,
    reduces or bears on, existing qids first;
  - `objects`: every object of `OBJECT_MAP.tsv` (or OBJECTS.tsv) it is about, by oid;
  - a new object gets its OBJECTS row with every notation it is written in (`also_written_as`), so that a search finds
    it however a source writes it; a new question gets an area (or a question under one) as `parent`.
  The index also tags by itself at each rebuild (the area of the paper's folder, objects by their TeX patterns), but a
  return that tags its own entries places them more precisely, and a new object exists only once it is written down.

## The mechanical layer (25 Nov 2026)

`mech_index.py` and `attach_intake_checks.py` fill the tables by exact syntax only. Nothing in that layer is judged.
For each research run (193 of 215 located; see the task note for the rest) the layer holds:
- **Statements:** every statement that appears in one of the run's papers, with its exact place. "In a paper" means
  the main files with `\documentclass` and their `\input` tree; draft folders are skipped, and so are folders of
  material given to a run (`sources/`, `literature/`, `references/`, `primary_sources/`, ...: 26 Nov 2026, HECKE_DIV's
  copy of Severn's paper in `work/primary_sources/` had given HECKE_DIV 26 entries of Severn's statements).
  - The id comes from the `\label`, from the `{ID}` or `[ID ...]` argument of a statement environment, or from the
    run's CROSSWALK staging id (a `staging_id` or `statement_id` column beside `paper_statement`). The ids of the other
    crosswalk layouts (`permanent_tag`, `permanent_local_tag`; `paper_label`) go into `run_ids` as aliases and never
    rename an entry: an eid, once in the index, stays (26 Nov 2026, after rebuild 25 renamed 273 entries).
  - A heading that opens with the run's id is a statement too: `\subsection{AM-DO-001. Title}`, `ID (Proved; ...)`,
    `\section{ALP-LIFT-54 --- title}` (an id with a `-` part and a digit; where an id heads a summary subsection and the
    full section, the higher-level heading is its place),
    and after a statement word `\paragraph{Finding CM01 (...)}`, `Theorem UJ4`, `Finding F-SM-19` (an id with a `-` or
    `.` part, or capitals then digits). Its place runs to the next heading of the same or a higher level; a
    paragraph-level one ends before the next heading of any level or its `\begin{proof}`, whichever is first. A `\label`
    on the heading itself does not hide it; a heading whose id labels a statement environment is that environment.
  - A label used for different statements in different files is kept apart as `LABEL@file`. Such an entry keeps its
    eid across folders: the statement in the file with the same path inside the run folder takes the earlier key
    (26 Nov 2026: SPLIT_ZERO_AFTER_FGJM `thm:main@main`, paper 1's theorem, had become paper 4's copy in a snapshot
    folder). Snapshot folders of earlier checkpoints (`checkpointNN_<suffix>`) are copies and are not read. The path
    is compared without the run's own checkpoint folder (`POLISH_CRISTAUX_checkpoint_50/`), and of two earlier entries
    at one such path the newest folder's key wins (26 Nov 2026: checkpoint 50 had given 24 statements second eids; the
    pairs are linked `same` in `staging/main_pc_twins`).
  - Files outside the paper's `\input` tree that state a run's results are named in `EXTRA_TEX` (ZETA_NEXT:
    `noncm/findings.tex`, NG01-NG07).
  - A run that finishes one paper per checkpoint is read paper by paper, each from the newest folder holding its main
    file (`MULTI_PAPER`; S6_SERIES_PUBLISH: Papers I, IV, V at checkpoint 34, II at 52, III at 116). Each entry's
    provenance names its own checkpoint.
  - **An entry once in the index stays.** One that a run's newest folder no longer yields (a statement withdrawn,
    relabelled or moved, a heading now read as a section holding statements) is carried over at its old place while
    that file exists, and a to-do asks to read what became of it; a link between it and a current entry of the run
    (`same`, `sharpens`, ...) closes the to-do, as does a check row whose scope begins `withdrawn in a newer folder`
    (a reading that found it no longer stated); a heading of the newest folder now read as a section needs none, and an
    entry read from a folder the rules now treat as a copy is not carried.
  - `rebuild_master.py` reports the eids that left the index and those whose statement text changed (a different
    beginning, similarity under 0.6) in `master_backups/before_<label>/EID_CHANGES.tsv`; either counts as a problem. (26 Nov 2026: rebuild 27 lost 17 entries of FERMAT_SECTIONS, GT_AFTER_H17 and
    SPLIT_ZERO_AFTER_FGJM with their newer returns; they were restored).
  - `recorded_by` names the script.
- **Checks:** the run's own CHECK_EVENTS rows, and the intakes' CHECK_EVENTS rows, attached only where the row's id,
  or a statement id in the row's `permanent_tags` column, equals one of the entry's `run_ids`. Rows whose ids do not
  match exactly are left out. Every `;`- or `,`-separated part of the id cell without a space counts; a label
  qualified by its paper (`paper12:thm:main`) names the one statement of a label kept apart whose file lies in that
  paper's folder. An id `OTHER_RUN:ID` names that run's statement (a run rechecking another's: MAS_ARTIN on GRH_NIGHT
  MT-M18). An id that extends a statement's id by `.`, `-` or `:` and a part name (`A05.Step4`, `ALP-LIFT-06:numerics`,
  `AM-R-110-SOURCE-34`) checks a part of that statement; the scope names the part (not when the rest begins with
  another id, as in `A1-B1-B2`). The Pro intake runs (`INTAKE_*`) are not read as runs: their own rows attach through
  attach_intake_checks.py.
- **Registers `STATEMENTS.tsv`** (26 Nov 2026; FERMAT_SECTIONS, GT_AFTER_H17, NIGHT_AFTER_ALPOGE, HODGE_FINISH,
  CONNES_AFTER_RH, ...): a row's id (tag, permanent tag, local id) becomes a `run_ids` alias of the statement its
  locator names (`file#label` or `file:label`), so the check rows that name the tag attach; its `depends_on` ids that
  resolve likewise give `rests_on` links (map: "its register row lists X under depends_on").
- **Crosswalks with earlier ids** (POLISH_CRISTAUX: `paper`, `paper_statement`, `earlier_ids`,
  `resolved_register_ids`): an earlier id that the run's own check rows use becomes an alias of the paper label's
  statement (in the row's paper folder when the label is kept apart): POLISH_CRISTAUX 247 -> 2,236 check rows. The Pro intakes filed with the research returns (`INTAKE_A`: five anabelian and section
  registers) count as intakes; of their rows only their own are read, not the copies of earlier events they carry.
- **Run questions** (`staging/main_run_questions`): the open rows of the runs' QUESTIONS.tsv. A run's newer folder
  rewords its rows and closes some; the slice writes each entered question's newest wording to `REFRESH.tsv`, and
  `python -I -B refresh_run_questions.py` puts it in the master (backup first) before the slice is merged again, and
  lists the questions the run now marks answered, whose answering entries are then linked by reading.
  - Answered rows (26 Nov 2026, decision of main 329fb1e6, Claude Opus 5.5 at effort max): the 54 runs' QUESTIONS.tsv
    hold 5,453 rows marked proved or refuted beside 2,841 open ones; they are mostly the runs' item registers in question
    form (AN_GRH 836, ALP_CONNES 669), and 68 name their answering statements. They are not entered wholesale: the
    statements themselves are entries, with their checks. An answered question is entered when it is a published or
    archive question (Ben-Bassat's least monoid order; Lochak-Schneps 2006 Question 1.2) or a main question of a run or
    prompt (DELTA23's Q2-main), with the statement that answers it linked `settles` by reading.

- **Proofs and what they cite** (26 Nov 2026): a statement's proof is the proof environment, or the
  `\paragraph{Proof.}` paragraph, that follows it after blank lines, comments and labels only; for a heading whose
  section holds its proof, the first proof inside its place; or a proof elsewhere whose optional argument `\ref`s it.
  Its place is `proof_at`. Each `\ref`, `\cref`, `\Cref`, `\autoref` or `\nameref` in that proof to another statement
  of the run gives a link `rests_on` (map: "its proof cites \ref{label}"; written_at: the proof). A proof that names
  its inputs in words ("by NG01") gives none; reading adds those. The S6 series also declares each statement's inputs
  in its `\StatementRecord{label}{status}{tag}{inputs}`: every `\SeriesRef` there gives a `rests_on` link too.
  A statement in a `cited` environment quotes an outside result: its provenance is `known:`.

- **Check rows on other runs' statements** (26 Nov 2026): a row named `OTHER_RUN:ID`, or a bare id that exactly one
  other run carries (a hyphenated id with a letter and a digit, not the run's own id nor its own id prefix), attaches to
  that run's statement when the checking run's own files name that run (TeX's `RUN\_NAME` counts). The name test is
  needed: CONNES_AFTER_RH's own EX-01..07 would otherwise attach to VPVNP_HINGE's EX-01, BEYOND_DIRICHLET's own CA-002 to
  CONNES_AFTER_RH's. Such rows go to `staging/mech_xrun/<RUN>`, merged after every run's own folder, also when they name a
  part of the statement.
- **Registers in any layout** (26 Nov 2026): a row of any of the run's TSV registers (not its check-event files) with a
  cell that is exactly an id its check rows use, and whose other cells name exactly one of its statements (its label;
  `file.tex#label`, `file.tex:label`, `file.tex (label)`, `folder: label`; a label kept apart only with its file or
  folder; not under a header naming dependencies, inputs or earlier versions), makes the id that statement's alias. An
  id that rows give to two statements is left out.
- **Main's aliases** (26 Nov 2026): the run ids main's slices give the extractor's entries (`staging/main*/ENTRIES.tsv`)
  attach the run's own check rows too; the extractor's own ids win.
- **S6 check events counted once** (26 Nov 2026): the S6 runs' check-event files are cumulative (S6_SERIES_GRIND's
  repeats 6,501 events of S6_10_PAPERS's; S6_SERIES_PUBLISH's repeats all 7,197 of GRIND's). An event (statement id, date,
  type, outcome start) is attached only at the first S6 run whose file records it: to that run's statement, or, for a
  label of an earlier paper, to the S6 run that carries the label (the one main's S6-label slice made the `same` target
  when several do). Later copies are skipped; the same-links carry the check to the later versions. Before this rule
  about 11,000 S6 check rows were copies of events already counted.
- **Areas** (26 Nov 2026): `AREA_MAP.tsv` (written by `make_area_map.py`: run, a path pattern inside the run folder, the
  areas, what was read) gives every entry the area of its paper in `questions`; within a run the first matching rule
  wins. It is main's reading of the papers' titles and headings, applied by path, so a new checkpoint is tagged without a
  new reading. The areas are the roots of the question tree: `AREAS.md`, merged by `staging/main_areas`, which also gives
  every root question an area parent (by its run, by the statements its source row names, by its cote, or by reading)
  and tags main's own entries.
- **Objects** (26 Nov 2026): `OBJECT_MAP.tsv` (written by `make_object_map.py`: oid, name, notations, a TeX pattern, a
  standard reference) gives each entry the objects whose pattern matches the first 2,500 characters of its statement,
  TeX comments and the sentences that begin "No new" or say "not newly" removed (long statements, whole sections as in
  ALP_MACHINE, end with remarks and references that name objects in passing or in the negative). A text the 67c name
  filter matches is not read for objects. `staging/main_objects` adds the new objects to OBJECTS.tsv and tags main's own
  entries (a cited result by its citation). The patterns were tested on the statement texts with samples read; they are
  conservative, so an object named only in a run's private notation is not tagged.

These entries carry no objects and no links beyond the proof citations and register depends_on; reading adds them. When
you read a run, extend its entries rather than duplicate them: same eid, same place, and the merge unites the cells. Then:
- add the run's register-id map (for example the ledger ids beside the TeX labels) to `run_ids`, so that more check
  rows attach;
- add the questions, objects and links.

A slice's script is rerun against `--master <the backup made before its first merge that added rows>` (a rebuild also
merges slice folders that have no tables yet, which logs an empty first merge). A row that extends an extractor entry
(an alias in `run_ids`, a question or object on it) is written every time: a rebuild regenerates the extractor's row and
the slice's re-merge is what unites the cells again.

## When a run's newer checkpoint is filed (26 Nov 2026)

A newer checkpoint retires the older folder of the same run (`claude_tools/returns/file_named_returns.py`, through
`supersede_carry.py`: the files only the old one had go to `<new>/_from_earlier_checkpoints/<old>/`). Main's rows keep
their places across rebuilds, so a place in a retired folder names a file that is gone, and the extractor's new places
for the same eids conflict with main's at the old ones: rebuild 51 restored the master for that reason (MOONSHINE_AFTER_ALPOGE
checkpoint 01 -> 05; 22 statements had moved, 167 errors). Since then:
- the filer keeps an older research-return folder that the master names, and prints the command below;
- `rebuild_master.py` stops before anything if a return folder the master or a main slice names is gone;
- `python -I -B repoint_retired.py <old folder> <new folder> [--old-copy <dir>] [--map <json>] --apply` moves every such
  place, each move verified against the old text: from the old folder while it exists (it then retires it), or from a
  preserved copy (the archive repository's clone `github_backup_20261113/grothendieck-montpellier-archive/raw/
  research_returns/<old>` keeps the papers and registers), or from TEXT.jsonl for statements. Statements go to the
  extractor's new place when it holds the old text, else to the old text found again; TSV rows to the same row, the row with
  the same first cell, or the parts n.x of a renumbered question; a hand-read map covers what the copy lacks. What is not in
  the new folder is carried into `_from_earlier_checkpoints/` with `CARRIED_BY_REPOINT.tsv`. The moves are kept in
  `repoints/<old>.json`; a slice script that names the old folder is edited so that it regenerates the same rows (the
  MOONSHINE slices name checkpoint 05 and regenerate identically).

## Labels that are already index ids (26 Nov 2026)

A run that follows the index format may label its TeX statements with index ids (CLOSING_UP_PVSNP:
`\label{E:CLOSING_UP_PVSNP:square-quad-defect}`, and `\label{E:COUNTING_VARIETIES:CV-THM-MAIN}` for an earlier run's
statement it restates). The extractor takes the run's own id as the eid as written, and makes no entry of this run for
another run's id: that is the earlier statement restated, and its place goes into that entry's `also_at` through the
run's own index tables (below) or by reading (a to-do says so when the run has none). Rebuild 52 had made 123 doubled ids
`E:CLOSING_UP_PVSNP:E:...` of them; rebuild 53 removed them (`--allow-leaving`).

## A return's own index tables (26 Nov 2026)

Pro runs return `INDEX_STAGING/` in this format (memory pro-returns-in-index-format). `python -I -B intake_staging.py
<RUN> [--dry-run]` takes the newest filed folder's tables into `staging/main_ret_<run>`, after a rebuild has the run's
extractor entries in the master: the run's own relative places become paths from Documents (a place without lines takes the
whole file); an id the index has keeps its place and wording (the return's other place goes to `also_at`); a new eid at the
place of an index entry becomes that entry, with the return's id as an alias; bare ids in check and link rows resolve
through the return's `run_ids`; check types and link kinds are normalized to the lists above; the model is named with its
effort. What cannot be taken in as written becomes a to-do for main. The slice is regenerated whole after a newer
checkpoint of the run is filed.

The stager's rules of 30 Nov 2026 (rebuild 69): `--root-only` reads only the run's root INDEX_STAGING (the rule for
VOL_* runs, for any run whose other INDEX_STAGING folders the intake agent has found to be copies); lines are counted
at LF only, the file read without newline translation, as `check_index.py` counts them; a range that ends on the
check's last line (the empty line after a final newline) ends on the file's last line, and `1-N` with N the lines as
`str.splitlines` counts them is the whole file; a link written at `cite: ...` is `read: ...`; our own result that a run
was given in its packet and cites as `cite: attached ours/<RUN>/<path>:<range>` is placed in that run's newest filed
return (its root or `workbench/`); an `ours:` entry still written as a citation is left out, with its reason.

## The write-up series' crosswalks (30 Nov 2026)

The write-up prompts reframed on 29 Nov (TO_SEND/PRO/11_Full_writeup, 03-15: Hexagon papers of the new results)
deliver no INDEX_STAGING. Each run's `CROSSWALK.tsv` has one row per statement its papers print: `paper, paper_label,
ledger_ids, check, stacks, credit`. The paper statements are entries of the mechanical layer (`E:<RUN>:<label>`).
`staging/main_writeup_crosswalks/make_slice.py`, run after each rebuild and before the next, adds for every run whose
newest filed folder has such a crosswalk:
- `rests_on` from the paper statement to each ledger result it consolidates (a restatement, not an identity: the
  consolidated statement may correct, combine or sharpen), written at the crosswalk row, the map naming the paper, the
  label and the credit;
- its declared relation to the Stacks project (`same`, `special_case_of`, `generalizes`) to the index's entry for the
  tag, made as `E:stacks:tag-<TAG>` (kind and number from the Stacks reader's tags) when the index has none;
- its check events from the run's `CHECK_EVENTS.tsv`, for the statement and for the ledger result each event is
  recorded under, unless the index already has that record for that entry;
- a to-do for a label without one mechanical entry, a ledger id or check id not found, a tag the reader does not know.

## Where our results stand against the Stacks project (30 Nov 2026)

`PLACEMENT_STATUS.tsv` is a table derived from the STACKS_PLACE_AG run, not merged: one row per result in the run's
scope (8,085 entries of the index at checkpoint 22), written by `make_placement_status.py` from the newest filed
checkpoint (rerun after each). The placements the run found are already links of the index (its own staging tables,
merged since rebuild 68); a link cannot say that a result has no home in the Stacks project, that its comparison is
open, or where it belongs, and this table says it. Columns: `eid`; `placement`, the run's verdict for the result's
group against the pinned Stacks project and the supplied AI-integrated edition: `same`, `generalizes` or
`special_case_of` a Stacks result (`stacks_tags`, `target_labels`), `none` (searched, with neighbours and dependencies,
and not there: a result to be put in Stacks format), `unresolved` (compared, no verdict), or empty (not compared yet);
`state`, the run's row state (`matched`, `bucketed`, `grouped-awaiting-comparison`, `refuted`); `group_id`; the
result's subject home in the Stacks project (`home_part`, `home_chapter`, `home_title`) or an `outside_reference`;
`in_index` (whether the eid is an entry); `as_of` (the checkpoint) and `source` (its folder). The run checks statements,
not proofs: a placement is not a check of the result.

## What main builds from the tables (by script)

`surveys/<qid>.md`, one per question, in this order:
1. The frontier: the entries that settle or partly settle the question, the reductions to smaller questions, the
   conditional results with their open conditions, and the refutations.
2. Every entry about the question, with its verbatim statement, places, checks and links.

An area (`Q:area-*`) has thousands of entries, so its survey counts instead: its sub-areas and questions with their
entries and state, its results by run (with how many have a check row and an independent re-proof or certificate), and
the questions settled or partly settled under it. `surveys/INDEX.md` shows the questions as a tree under the areas.

A question's parent: the merge gives a known question with no parent the slice's parent; a different parent is a conflict
and the master's stays (26 Nov 2026).

## Tests the index must pass

Each answer must give its sources:
- How does RH relate to moonshine?
- Where does 1728 occur across our fields?
- How did lambency show up in a complex structure on S6?
- What are all the checks of the OpenAI Singer manuscript?
- How does Alpoge's theorem enter the HODGE_EFFECTIVE forcing criterion?
- Which parts of Hu's Theorem 1.2 are checked?
- What is the current theorem about GT-hat_0 and its subgroups?
- What is settled about basic localizers?
- What became unconditional with Alpoge's theorem?
- What is established about complex structures on S^6?
