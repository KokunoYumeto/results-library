# The results stack

This folder of the [results library](https://github.com/KokunoYumeto/results-library) holds every result of this project's AI research runs, written in the format of the [Stacks project](https://stacks.math.columbia.edu):
**24,315 results in 92 chapters, 26,295 pages** in the single-chapter PDFs. It is assembled by script from the project's
[results library](https://kokunoyumeto.github.io/results-library/), where every result also has its own web page, and it is
rebuilt as new results come in.

- **Part I, beside the Stacks project** (`additions/`): 5,536 results in 67 chapters, 6,261 pages. Each chapter stands beside the
  chapter of the Stacks project that the project's sorting run placed its results with; the same chapters are in the
  [AI-integrated Stacks edition](https://github.com/KokunoYumeto/unofficial-stacks-project-ai-drafts/blob/main/extensions/ADDITIONS.md).
- **Part II, by area** (`areas/`): 18,779 results in 25 chapters, 20,034 pages: every other result, one chapter per area of the
  library (number theory and the Riemann hypothesis, complex structures on the six-sphere, complexity, algebra, motives,
  topology and the rest), one section per source paper.

Each chapter is one LaTeX file in the Stacks project's conventions; it builds with the Stacks project's own preamble, with
no package added (put it in a checkout of the Stacks project and run pdflatex). Beside it: its bibliography, `RECORDS.jsonl`
(each result's producing model, credit, checks and relation to the Stacks project), `NOTATION.tsv` (notation the assembling
script supplied where a paper left it undefined) and, in Part I, `HOMES.tsv`. The PDFs in the release
[stack-2026-12-03](https://github.com/KokunoYumeto/results-library/releases/tag/stack-2026-12-03) are built from the same files, with long lines and wide
displays fitted to the page in the build only.

Statements and proofs come from the research runs, with each paper's notation written out. The results library's cleanup
by GPT-6 Astra (OpenAI), ChatGPT Pro mode, goes through it area by area; where it has gone through a paper's chapter, the
stack uses its title, its introduction (whose result numbers are the results library's) and its self-contained
statements, merges duplicates and leaves out what is not a result. A statement whose proof was not located in the run's
text is given as a statement and says so. Statements of Grothendieck from his manuscripts (Montpellier archive) are
credited to him with their cote, with the runs' precise statement and proof. Results interesting on their own are also
posted as papers on [Hexagon](https://hexagonmath.org).

AI-written; not checked by human experts; not part of the Stacks project. The text is dedicated to the public domain under
CC0 1.0 (the repository's LICENSE). Assembled by Claude Opus 5.5 (Anthropic) at effort max. Until 3 December 2026 the stack had a
repository of its own (results-stack); it was folded in here so that the library's web pages, LaTeX and PDFs are in one place.

## Part I: beside the Stacks project

| Chapter | Results | Pages | PDF | Source |
|---|---:|---:|---|---|
| Additions to Simplicial Methods | 1,410 | 1,751 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/simplicial-additions.pdf) | [simplicial-additions/](additions/simplicial-additions/) |
| Additions to Crystalline Cohomology | 787 | 767 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/crystalline-additions.pdf) | [crystalline-additions/](additions/crystalline-additions/) |
| Additions to Fundamental Groups of Schemes | 708 | 751 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/pione-additions.pdf) | [pione-additions/](additions/pione-additions/) |
| Additions to Étale Cohomology | 274 | 284 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/etale-cohomology-additions.pdf) | [etale-cohomology-additions/](additions/etale-cohomology-additions/) |
| Additions to Moduli Stacks | 257 | 383 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/moduli-additions.pdf) | [moduli-additions/](additions/moduli-additions/) |
| Additions to Commutative Algebra | 217 | 181 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/algebra-additions.pdf) | [algebra-additions/](additions/algebra-additions/) |
| Additions to Weil Cohomology Theories | 177 | 239 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/weil-additions.pdf) | [weil-additions/](additions/weil-additions/) |
| Additions to Homological Algebra | 161 | 190 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/homology-additions.pdf) | [homology-additions/](additions/homology-additions/) |
| Additions to Chow Homology | 148 | 151 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/chow-additions.pdf) | [chow-additions/](additions/chow-additions/) |
| Additions to Categories | 141 | 124 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/categories-additions.pdf) | [categories-additions/](additions/categories-additions/) |
| Additions to Differential Graded Algebra | 103 | 209 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/dga-additions.pdf) | [dga-additions/](additions/dga-additions/) |
| Additions to More on Groupoid Schemes | 101 | 96 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/more-groupoids-additions.pdf) | [more-groupoids-additions/](additions/more-groupoids-additions/) |
| Additions to Algebraic and Formal Geometry | 91 | 88 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/algebraization-additions.pdf) | [algebraization-additions/](additions/algebraization-additions/) |
| Additions to Varieties | 90 | 105 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/varieties-additions.pdf) | [varieties-additions/](additions/varieties-additions/) |
| Additions to Cohomology of Schemes | 79 | 78 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/coherent-additions.pdf) | [coherent-additions/](additions/coherent-additions/) |
| Additions to Algebraic Curves | 55 | 56 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/curves-additions.pdf) | [curves-additions/](additions/curves-additions/) |
| Additions to Topology | 51 | 37 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/topology-additions.pdf) | [topology-additions/](additions/topology-additions/) |
| Additions to Derived Categories of Varieties | 50 | 59 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/equiv-additions.pdf) | [equiv-additions/](additions/equiv-additions/) |
| Additions to Resolution of Surfaces | 41 | 63 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/resolve-additions.pdf) | [resolve-additions/](additions/resolve-additions/) |
| Additions to de Rham Cohomology | 39 | 52 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/derham-additions.pdf) | [derham-additions/](additions/derham-additions/) |
| Additions to Discriminants and Differents | 38 | 41 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/discriminant-additions.pdf) | [discriminant-additions/](additions/discriminant-additions/) |
| Additions to Groupoid Schemes | 38 | 26 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/groupoids-additions.pdf) | [groupoids-additions/](additions/groupoids-additions/) |
| Additions to More on Algebra | 35 | 33 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/more-algebra-additions.pdf) | [more-algebra-additions/](additions/more-algebra-additions/) |
| Additions to Picard Schemes of Curves | 35 | 33 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/pic-additions.pdf) | [pic-additions/](additions/pic-additions/) |
| Additions to Descent | 34 | 34 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/descent-additions.pdf) | [descent-additions/](additions/descent-additions/) |
| Additions to Fields | 33 | 35 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/fields-additions.pdf) | [fields-additions/](additions/fields-additions/) |
| Additions to Derived Categories | 31 | 55 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/derived-additions.pdf) | [derived-additions/](additions/derived-additions/) |
| Additions to Deformation Problems | 24 | 35 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/examples-defos-additions.pdf) | [examples-defos-additions/](additions/examples-defos-additions/) |
| Additions to Divided Power Algebra | 23 | 21 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/dpa-additions.pdf) | [dpa-additions/](additions/dpa-additions/) |
| Additions to Criteria for Representability | 22 | 20 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/criteria-additions.pdf) | [criteria-additions/](additions/criteria-additions/) |
| Additions to Intersection Theory | 20 | 20 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/intersection-additions.pdf) | [intersection-additions/](additions/intersection-additions/) |
| Additions to Moduli of Curves | 20 | 19 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/moduli-curves-additions.pdf) | [moduli-curves-additions/](additions/moduli-curves-additions/) |
| Additions to Divisors | 19 | 16 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/divisors-additions.pdf) | [divisors-additions/](additions/divisors-additions/) |
| Additions to Relative Cycles | 18 | 15 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/relative-cycles-additions.pdf) | [relative-cycles-additions/](additions/relative-cycles-additions/) |
| Additions to Sheaves on Algebraic Stacks | 12 | 27 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/stacks-sheaves-additions.pdf) | [stacks-sheaves-additions/](additions/stacks-sheaves-additions/) |
| Additions to The Trace Formula | 12 | 10 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/trace-additions.pdf) | [trace-additions/](additions/trace-additions/) |
| Additions to More on Morphisms | 11 | 12 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/more-morphisms-additions.pdf) | [more-morphisms-additions/](additions/more-morphisms-additions/) |
| Additions to Quotients of Groupoids | 10 | 9 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/groupoids-quotients-additions.pdf) | [groupoids-quotients-additions/](additions/groupoids-quotients-additions/) |
| Additions to Morphisms of Schemes | 10 | 8 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/morphisms-additions.pdf) | [morphisms-additions/](additions/morphisms-additions/) |
| Additions to Brauer Groups | 9 | 12 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/brauer-additions.pdf) | [brauer-additions/](additions/brauer-additions/) |
| Additions to Deformation Theory | 9 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/defos-additions.pdf) | [defos-additions/](additions/defos-additions/) |
| Additions to Dualizing Complexes | 9 | 11 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/dualizing-additions.pdf) | [dualizing-additions/](additions/dualizing-additions/) |
| Additions to Functors and Morphisms | 9 | 8 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/functors-additions.pdf) | [functors-additions/](additions/functors-additions/) |
| Additions to Stacks | 8 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/stacks-additions.pdf) | [stacks-additions/](additions/stacks-additions/) |
| Additions to More on Flatness | 7 | 6 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/flat-additions.pdf) | [flat-additions/](additions/flat-additions/) |
| Additions to Local Cohomology | 7 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/local-cohomology-additions.pdf) | [local-cohomology-additions/](additions/local-cohomology-additions/) |
| Additions to Cohomology of Sheaves | 5 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/cohomology-additions.pdf) | [cohomology-additions/](additions/cohomology-additions/) |
| Additions to Derived Categories of Schemes | 5 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/perfect-additions.pdf) | [perfect-additions/](additions/perfect-additions/) |
| Additions to Sheaves on Spaces | 5 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/sheaves-additions.pdf) | [sheaves-additions/](additions/sheaves-additions/) |
| Additions to More on Morphisms of Spaces | 5 | 10 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/spaces-more-morphisms-additions.pdf) | [spaces-more-morphisms-additions/](additions/spaces-more-morphisms-additions/) |
| Additions to Duality for Schemes | 4 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/duality-additions.pdf) | [duality-additions/](additions/duality-additions/) |
| Additions to Sites and Sheaves | 4 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/sites-additions.pdf) | [sites-additions/](additions/sites-additions/) |
| Additions to The Cotangent Complex | 3 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/cotangent-additions.pdf) | [cotangent-additions/](additions/cotangent-additions/) |
| Additions to Étale Morphisms of Schemes | 3 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/etale-additions.pdf) | [etale-additions/](additions/etale-additions/) |
| Additions to Semistable Reduction | 3 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/models-additions.pdf) | [models-additions/](additions/models-additions/) |
| Additions to Constructions of Schemes | 2 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/constructions-additions.pdf) | [constructions-additions/](additions/constructions-additions/) |
| Additions to Limits of Schemes | 2 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/limits-additions.pdf) | [limits-additions/](additions/limits-additions/) |
| Additions to More Étale Cohomology | 2 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/more-etale-additions.pdf) | [more-etale-additions/](additions/more-etale-additions/) |
| Additions to Properties of Schemes | 2 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/properties-additions.pdf) | [properties-additions/](additions/properties-additions/) |
| Additions to Examples of Stacks | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/examples-stacks-additions.pdf) | [examples-stacks-additions/](additions/examples-stacks-additions/) |
| Additions to Quot and Hilbert Spaces | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/quot-additions.pdf) | [quot-additions/](additions/quot-additions/) |
| Additions to Cohomology on Sites | 1 | 1 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/sites-cohomology-additions.pdf) | [sites-cohomology-additions/](additions/sites-cohomology-additions/) |
| Additions to Smoothing Ring Maps | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/smoothing-additions.pdf) | [smoothing-additions/](additions/smoothing-additions/) |
| Additions to Cohomology of Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/spaces-cohomology-additions.pdf) | [spaces-cohomology-additions/](additions/spaces-cohomology-additions/) |
| Additions to Divisors on Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/spaces-divisors-additions.pdf) | [spaces-divisors-additions/](additions/spaces-divisors-additions/) |
| Additions to Groupoids in Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/spaces-groupoids-additions.pdf) | [spaces-groupoids-additions/](additions/spaces-groupoids-additions/) |
| Additions to Derived Categories of Spaces | 1 | 1 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/spaces-perfect-additions.pdf) | [spaces-perfect-additions/](additions/spaces-perfect-additions/) |

## Part II: by area

| Chapter | Results | Pages | PDF | Source |
|---|---:|---:|---|---|
| Complex structures on $S^6$ | 2,652 | 5,144 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-s6.pdf) | [results-s6/](areas/results-s6/) |
| Algebra | 1,790 | 1,507 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-algebra.pdf) | [results-algebra/](areas/results-algebra/) |
| Motives, periods and transcendence | 1,712 | 1,508 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-motives-periods.pdf) | [results-motives-periods/](areas/results-motives-periods/) |
| Zeros of zeta and L-functions | 1,298 | 1,361 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-zeros-l-functions.pdf) | [results-zeros-l-functions/](areas/results-zeros-l-functions/) |
| results-padic-crystalline | 1,235 | 1,105 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-padic-crystalline.pdf) | [results-padic-crystalline/](areas/results-padic-crystalline/) |
| Homotopy theory and category theory | 1,223 | 1,368 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-homotopy-categories.pdf) | [results-homotopy-categories/](areas/results-homotopy-categories/) |
| Algebraic complexity | 1,148 | 882 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-algebraic-complexity.pdf) | [results-algebraic-complexity/](areas/results-algebraic-complexity/) |
| Spectral and trace-formula approaches to RH | 1,129 | 1,122 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-spectral-rh.pdf) | [results-spectral-rh/](areas/results-spectral-rh/) |
| Not yet sorted | 1,029 | 542 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-unsorted.pdf) | [results-unsorted/](areas/results-unsorted/) |
| Hodge theory and algebraic cycles | 897 | 892 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-hodge-cycles.pdf) | [results-hodge-cycles/](areas/results-hodge-cycles/) |
| results-anabelian | 821 | 790 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-anabelian.pdf) | [results-anabelian/](areas/results-anabelian/) |
| Arithmetic of number fields and CM | 627 | 1,053 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-arithmetic-cm.pdf) | [results-arithmetic-cm/](areas/results-arithmetic-cm/) |
| Geometric complexity theory | 611 | 637 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-gct.pdf) | [results-gct/](areas/results-gct/) |
| results-picard-fundamental-groups | 570 | 464 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-picard-fundamental-groups.pdf) | [results-picard-fundamental-groups/](areas/results-picard-fundamental-groups/) |
| Boolean and computational complexity | 470 | 455 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-boolean-complexity.pdf) | [results-boolean-complexity/](areas/results-boolean-complexity/) |
| results-fermat-selmer | 379 | 326 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-fermat-selmer.pdf) | [results-fermat-selmer/](areas/results-fermat-selmer/) |
| Algebraic geometry | 291 | 217 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-algebraic-geometry.pdf) | [results-algebraic-geometry/](areas/results-algebraic-geometry/) |
| Manifolds and tame topology | 271 | 142 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-manifolds.pdf) | [results-manifolds/](areas/results-manifolds/) |
| results-k-theory-iwasawa | 215 | 222 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-k-theory-iwasawa.pdf) | [results-k-theory-iwasawa/](areas/results-k-theory-iwasawa/) |
| results-algorithms-number-theory | 148 | 132 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-algorithms-number-theory.pdf) | [results-algorithms-number-theory/](areas/results-algorithms-number-theory/) |
| Modular forms, moonshine and theta series | 77 | 42 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-modular-moonshine.pdf) | [results-modular-moonshine/](areas/results-modular-moonshine/) |
| results-counting-heights | 75 | 66 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-counting-heights.pdf) | [results-counting-heights/](areas/results-counting-heights/) |
| Number theory | 67 | 44 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-number-theory.pdf) | [results-number-theory/](areas/results-number-theory/) |
| Topology and geometry | 41 | 11 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-topology.pdf) | [results-topology/](areas/results-topology/) |
| Complexity theory | 3 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-03/results-complexity.pdf) | [results-complexity/](areas/results-complexity/) |
