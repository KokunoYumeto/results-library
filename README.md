# Results library

The project's own results, by area: 29,161 statements produced by the project's AI research runs, in 830 chapters (one
per paper), sorted into 24 areas. Each unit shows the statement and its proof as the run wrote them, the model that
produced it and when (where the run's record names it), its place in the Stacks project where it has one, the results it
rests on, sharpens, generalizes or refutes inside the library, and the check events it has had. Results that a later
result or check refutes are marked as refuted.

176 of the statements are Grothendieck's, from his manuscripts (Montpellier archive), each with a run's precise statement
and proof (or, where his statement is false as written, a counterexample). Their pages credit him and give the cote.

Site: https://kokunoyumeto.github.io/results-library/

A script assembled the library from the project's results index. A cleanup by GPT-6 Astra (OpenAI), ChatGPT Pro mode,
goes through it area by area: a title and a short introduction per chapter, statements made to read alone with the
mathematics unchanged, duplicates merged, non-results removed, faults noted and hypotheses that a later theorem proves
removed with the theorem named. Each cleaned chapter says so at its head, and every result's check events list what
was done with it; the first returns (anabelian geometry whole; parts of algebraic geometry, zeros of L-functions,
homotopy and p-adic cohomology) are in since 3 December 2026. The chapter and result numbers are fixed as of that day:
a renamed or moved chapter keeps its number, and new chapters and results get the next ones.

The same results in the format of the Stacks project, as LaTeX chapters that build with the Stacks project's own
preamble and as PDFs, are in [`stack/`](stack/) (its README lists every chapter) and in the releases named `stack-...`
of this repository: Part I stands beside the chapters of the Stacks project, Part II holds every other result by area.
(Until 3 December 2026 that stack had a repository of its own.)

The raw index the library is built from (71,234 entries with their links, 162,615 check records, questions, objects and
to-dos, as of 30 November 2026, including known and outside results that the library leaves out) is in [`index/`](index/)
with its tables in the release `pile-20261130T1415Z`. (Until 3 December 2026 it had a repository of its own.)

No human has checked these results. Papers of interest on their own are posted on Hexagon (https://hexagonmath.org).

The text is AI-produced; to the extent that any rights exist in it, they are dedicated to the public domain under CC0 1.0
(LICENSE). MathJax 3.2.2 (assets/mathjax/, Apache License 2.0) and Pagefind 1.6.0 (pagefind/, MIT License) keep their
own licences (THIRD-PARTY.txt).
