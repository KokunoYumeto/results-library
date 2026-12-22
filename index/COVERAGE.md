# What the results index covers (26 Nov 2026, 23:1x UTC; updated 27 Nov 00:1x UTC; the row on Michel Hua's work rewritten 17 and 22 Dec 2026)

Main 329fb1e6 (Claude Opus 5.5 at effort max). Counted from the master tables: the places of every entry, check, link
and question, by the top-level folder of Documents they are in. Only 24 top-level folders hold a place. This file lists
the bodies of our mathematics, with what the index has of each. Each body that is not covered has a to-do in TODO.tsv,
owner main.

## In the index

| Body | Places | How it came in |
|---|---|---|
| The research runs on the archive, the second passes and the intakes (`grothendieck_archive_transcription_20261110`) | 83,409 | extractor (mech_index.py), reading slices |
| The S6 runs and the S6 papers (`s6_pro_prompts_20261112_work`) | 31,793 | extractor; main_s6_labels; main_s6_src (each source statement linked to its paper version and to its prompt item) |
| La Longue Marche runs (`longue_marche_pro_pilot_20261104`) | 11,566 | extractor, reading slices |
| Les Dérivateurs runs (`derivateurs_companion_20261109`) | 6,622 | extractor |
| The results register of 18 Nov (`results_register`), the field experts' intakes (`field_experts`), the intake piles (`reports_2026112*`) | about 8,100 | attach_intake_checks.py, reading slices |
| The October 2026 Pro answers Q01-Q41 and their referee reports (`pro_batch_20261022_open_questions`, `pro_batch_20261023_lesson_questions`) | 1,240 | main_oct_pro (26 Nov) |
| The returns' own index tables (CLOSING_UP_PVSNP, OBJ_H0A2-1; from 27 Nov 06:0x UTC the round-2 dossiers EGA_SGA, PICARD_ABELIAN, COMBINATORIAL_1, COMBINATORIAL_2, PURSUING_STACKS, CRISTAUX_DESCENTES and STRATIFIED_FORMS_TEACHING (finals), DE_RHAM and MOTIFS (checkpoint 01), SA20, SA28_30_31, SA32 (checkpoint 01), OBJ_H037) | (in the research returns; the files the runs were given, where a place names them, in `results_index/run_inputs/`) | intake_staging.py, every return as written; its staging/main_ret_<run>/LEFT_AND_LOST.txt lists what it could not place |
| The lesson tasks of 8 Nov (`pro_batch_20261108_lessons`: L01, L02) | 91 statements, their referee checks | main_lessons_1108 (26 Nov) |
| The records twelve expert agents staged on 25 Nov in the results graph (`results_graph/staging/`) | 444 checks, 53 links, 16 entries, aliases on 268 | main_rg_staging (26 Nov); 282 checks and 59 relations that name no entry are a to-do |
| The S6 workbench's survey of 12 Nov (`s6_workbench_repo_20261112/survey_20261112/FINDINGS.md`) | 32 findings as questions, 16 entries, 438 links from the S6 runs | main_s6_workbench (26 Nov) |
| Our corrections of Grothendieck's text: his slips and errors, our refinements of his statements, and the places still open between his slip and our misreading, from the sweeps' correction tables (`results_register/horizontal/sweep2`, `sweep3`, sorted by `STATE/CORRECTIONS_LEDGER.tsv`) | 427 entries under Q:ag-disagreements, 105 checks on the scan | main_ag_corrections (27 Nov); the 322 not read on the scan are a to-do (UNSEEN.txt) |
| The published finding on the envelope of Les Dérivateurs V (`derivateurs_publish_20261111/repo/FINDINGS/`) | 5 entries, 7 checks, 8 links | main_der_findings (26 Nov) |
| FINMON_CP2 checkpoints 55-64, continuation supplements and deltas on checkpoint 27 (their acceptance files) | 252 results accepted after cp27, 263 peer checks, 315 links (27 Nov 06:20 UTC); paper places in cp64's paper | main_finmon55 (27 Nov, every delta the filer carried into cp64); the extractor keeps reading cp27; 8 acceptance files it cannot place are a to-do |
| The deposited copies of our Hexagon notes (`mathematics_workbenches`, 17 notes; the entries themselves came from the upload folders) | tags and STATEMENTS rows on 151 entries, 120 check events | main_wb_checks (27 Nov); 25 statements unmatched: a to-do |
| Outside: Michel Hua's work | cited from the Hexagon publications, by document and page, wherever a result uses it; a point that is in none of them stands with our own proof (his request of 20 Dec 2026: nothing attributed by name) | — |
| The S6 workbench snapshot of 12 Nov (`s6_workbench_repo_20261112/codex_workspace/canonical_S6_snapshot`: workbench.tex with its 44 research files, the preprints and drafts, the evidence documents) | 752 statements from 168 TeX files, 349 rests_on links from their proofs; 42 S6 run statements linked same to their workbench versions | extractor run S6_WORKBENCH (27 Nov); main_s6_workbench_same; 114 more pairs named after workbench labels with other texts are a to-do |
| Codex's runs (filed 27 Nov: BORDER_RANK cp31, GCT_FLIP, GCT_SEPARATIONS cp14, PLETHYSM_FORMULAS, NONSTANDARD_BASES, SIGNED_COUNTS_AND_WINDING final of 23 Nov as _A and cp08 of 25 Nov) | 247, 151, 95, 43, 26, 144 and 13 entries (rebuild 59) | extractor (mech_index.py) |
| The user's split-zero corpus as SPLIT_ZERO_AFTER_FGJM's packet carried it (`results_index/run_inputs/SPLIT_ZERO_AFTER_FGJM/ours/split_zero_corpus`: papers 01-16, assembled on 21 Nov for prompt 54 from `Papors/Chatnotes`) | 609 statements (146 without a label), 328 links; SPLIT_ZERO_AFTER_FGJM's intake of its statements (aliases and 200 check rows, 7 refutations) and 159 links to the run's papers read by main | extractor run SPLIT_ZERO_CORPUS (27 Nov 12:10 UTC, rebuild 60); staging/main_split_zero_register, main_split_zero_read, main_split_zero_cw_read |
| The user's RH workbench (`Papors/Chatnotes/Zeta-Function-Foundation/tex`: main.tex of 13 Sep 2026, its 61 satellites and 3 proofs; Codex, GPT-6.0 Astra at reasoning effort max with ultra enabled from 5 Sep, GPT-5.6 Sol before) | 222 statements, 82 links; SPLIT_ZERO_AFTER_FGJM's re-checks of 29 of them | extractor run ZETA_WORKBENCH (27 Nov, rebuild 60; every TeX file read: main.tex inputs 43 of the 61 satellites). What RH (proved) means for its counterexample routes: `reports_20261120/split_zero/TRANSLATION_SPLIT_ZERO_20261121.md` section 13 |
| The works the round-2 dossiers cite (`reports_20261126/dossiers_round2/REFERENCES_STATUS_20261127.tsv`, fork 2's fetch, status of 13:45 UTC; copies in `arxiv_latex/library/dossier_refs_20261127/`; for the works we hold as our own LaTeX, `OWN_LATEX_FOR_ROWS_20261127.tsv`) | 1,573 reference entries with their copy on disk; for 249 cited works we hold, our own edition only (`arxiv_latex/library/own_editions_20261127/`: EGA, FGA, SGA 1-7, Tohoku, Deligne, Serre, Illusie; the user: never the fetched copy); 1,869 check events on the citations, 93 to-dos | main_refs_20261127 (27 Nov, last ~16:3x UTC): the 382 works cited only in the dossiers' bibliographies are entries of their own (`E:REFERENCE:<key>`, 486 such entries in all), 20 more rows matched by title; 4 rows name no reference entry (UNMATCHED.tsv): a to-do; fork 2's OCR texts of the 36 scans without a text layer are places, with their title checks; five rows of the own-edition map are wrong (not SGA 3) and keep their fetched copies |
| The POLISH runs' registers and check events on their source statements: POLISH_TOPOLOGY_PERIODS (RESEARCH_SA07, 09, 10, 11, 20, 21, 22, 22_run2), POLISH_ALGEBRAIC_GEOMETRY (RESEARCH_SA05, 06, 12, 14_SA19, 17, 23; its 96 root results, whose proofs are markdown records), POLISH_CRISTAUX (RESEARCH_SA15, and its own papers 1-21 by their paper-qualified labels) | 1,026 + 1,441 + 553 register ids as aliases of those statements; 1,649 + 311 + 1,858 check rows; 96 root results entered at their register rows | main_polish_topology_register (27 Nov 14:47 UTC), main_polish_ag_register (14:55), main_polish_cristaux_register (15:4x); unresolved ids (UNRESOLVED.tsv in each: 212, 118, 237) are to-dos; POLISH_CRISTAUX's 164 register rows naming SA15's remarks are left by design (the index enters no remarks) |

## Partly in

| Body | What is in | What is not |
|---|---|---|
| `pro_intake_2026111*` | 130 places | the rest of the intakes of 13-19 Nov |
| The Gemini Z1 series (the user's idea formalized by Gemini 2.5 Deep Think, Nov 2025: `Papors/Eigen shizzle/DT/Gemini does science/Z1/`; the PDFs in SPLIT_ZERO_AFTER_FGJM's packet as `ours/gemini_z1/`) | the seven papers that have TeX (2, 3, 5, 7, 10 and extensions 4, 11), as run GEMINI_Z1 since rebuild 63 (27 Nov): 333 statements, credited to Gemini 2.5 Deep Think (Gemini app, Deep Think mode); 16 statements as SPLIT_ZERO_AFTER_FGJM's register rows state them; the run's check events refute 15 Z1 propositions, and its corrections stand as the run's entries and paper statements; 6 'generalizes' links from SPLIT_ZERO_AFTER_FGJM's statement to the Z1 statements it contains (main_z1_links_20261127) | the 17 papers that exist only as PDFs (1, 4, 6, 8, 9, 11, 12 and extensions 1, 2, 3, 5-10, x1) and our split-zero notes of 21 Nov: a to-do; 72 GEMINI_Z1 labels name different statements in different files (kept apart as LABEL@file): a to-do |
| Our split-zero notes of 21 Nov (`reports_20261120/split_zero/`: translation, extraction, consults) | 14 statements as SPLIT_ZERO_AFTER_FGJM's register rows state them; the run refutes three of the notes' claims (a consult's Proposition 4, the even-sign and phase-character readings) | the notes' own statements; a to-do |
| `claude_math_notes` (12 notes) | the 60 labelled inferences and conjectures of NOTES_20261115 and NOTES_20261117 (main_claude_notes) | RUNG3_CUBIC, LM4_SUCCESSOR_FINAL_NOTE and the research maps |
| `TO_SEND`, `knowledge`, `task_notes` | a few places used as records | (records, not results) |
| `derivateurs_notes_out_20261115` (2,351 files, 490 TeX) | our answers to the 107 points the editors raise (EDITORS_INSIGHTS_AND_OUR_ANSWERS_20261115.md: main_der_editors, 104 linked, 3 open) | the rest of the notes pile; 12 headings of the answers file not parsed |

## Not in the index

| Body | Size | What it is |
|---|---|---|
| `s6_workbench_repo_20261112` beyond its snapshot | the course CG-S6 (eleven lessons), the consolidation of 30 Sep (CLAIM_LEDGER.md), pro_returns 24, reviews 26 | the snapshot is in (above, S6_WORKBENCH, 27 Nov); the course and the consolidation are a to-do |
| `pro_batch_20261024_math_map` | M01, M02 | M01: the theorem graph of the course library and its open proofs; M02: the survey of theorem maps (the index's design used M02) |
| `pro_batch_20261025_followups` | F01-F27 prompts; 6 referee reports | the referees' gaps and restatements of Q23-Q39 and M01's open obligations; the answers are not on disk |
| `pro_batch_20261003` | 26 tasks | sources and proofs for lessons (ANSWER.json each) |
| `potential_results_20261114` | LESSON_FINDINGS 1,515 rows, REPO_RESULTS 13,294 rows, course_results_ledger 88, generalizations_ledger 518 | a results ledger of 14 Nov over the courses' lessons and repositories (with RESULTS_SCHEMA_v1) |
| the course library | 6,149 results, 14 courses, 31,796 dependency references (M01's input of 24 Oct) | the Open Mathematics Courses: mostly known mathematics in our words, with new results from the Pro answers. The user's decision of 26 Nov: later, when the courses' own index is planned (to-do). |
| `research_maps_20261112`, `_20261113`, `_20261114` | 35 files | Claude's maps: Connes-Consani and class field theory, PRETOT and 3D modularity, the moonshine dictionary, the Dedekind consult for LM8 |
| `recent_results_20261110`, `_20261114` | inventories | outside results (OpenAI's mathematics inventory, a scoreboard): candidates for outside entries |


Not counted as our mathematics: the editions and translations (EGA, SGA, openmaths, Noether, Deligne's manuscripts,
Gordan, Enriques), the site and pilot work (mathematics-commons-*), backups and disk work, JT's repositories.
