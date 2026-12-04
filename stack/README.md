# The results stack

This folder of the [results library](https://github.com/KokunoYumeto/results-library) holds every result of this project's AI research runs, written in the format of the [Stacks project](https://stacks.math.columbia.edu):
**23,688 results in 92 chapters, 28,727 pages** in the single-chapter PDFs. It is assembled by script from the project's
[results library](https://kokunoyumeto.github.io/results-library/), where every result also has its own web page, and it is
rebuilt as new results come in.

- **Part I, beside the Stacks project** (`additions/`): 5,440 results in 67 chapters, 6,800 pages. Each chapter stands beside the
  chapter of the Stacks project that the project's sorting run placed its results with; the same chapters are in the
  [AI-integrated Stacks edition](https://github.com/KokunoYumeto/unofficial-stacks-project-ai-drafts/blob/main/extensions/ADDITIONS.md).
- **Part II, by area** (`areas/`): 18,248 results in 25 chapters, 21,927 pages: every other result, one chapter per area of the
  library (number theory and the Riemann hypothesis, complex structures on the six-sphere, complexity, algebra, motives,
  topology and the rest), one section per source paper.

Each chapter is one LaTeX file in the Stacks project's conventions; it builds with the Stacks project's own preamble, with
no package added (put it in a checkout of the Stacks project and run pdflatex). Beside it: its bibliography, `RECORDS.jsonl`
(each result's producing model, credit, checks and relation to the Stacks project), `NOTATION.tsv` (notation the assembling
script supplied where a paper left it undefined) and, in Part I, `HOMES.tsv`. The PDFs in the release
[stack-2026-12-04-4](https://github.com/KokunoYumeto/results-library/releases/tag/stack-2026-12-04-4) are built from the same files, with long lines and wide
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
| Additions to Simplicial Methods | 1,408 | 1,843 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/simplicial-additions.pdf) | [simplicial-additions/](additions/simplicial-additions/) |
| Additions to Crystalline Cohomology | 758 | 850 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/crystalline-additions.pdf) | [crystalline-additions/](additions/crystalline-additions/) |
| Additions to Fundamental Groups of Schemes | 701 | 807 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/pione-additions.pdf) | [pione-additions/](additions/pione-additions/) |
| Additions to Moduli Stacks | 257 | 455 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/moduli-additions.pdf) | [moduli-additions/](additions/moduli-additions/) |
| Additions to Étale Cohomology | 255 | 273 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/etale-cohomology-additions.pdf) | [etale-cohomology-additions/](additions/etale-cohomology-additions/) |
| Additions to Commutative Algebra | 214 | 214 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/algebra-additions.pdf) | [algebra-additions/](additions/algebra-additions/) |
| Additions to Weil Cohomology Theories | 169 | 252 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/weil-additions.pdf) | [weil-additions/](additions/weil-additions/) |
| Additions to Homological Algebra | 158 | 208 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/homology-additions.pdf) | [homology-additions/](additions/homology-additions/) |
| Additions to Categories | 140 | 149 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/categories-additions.pdf) | [categories-additions/](additions/categories-additions/) |
| Additions to Chow Homology | 139 | 164 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/chow-additions.pdf) | [chow-additions/](additions/chow-additions/) |
| Additions to Differential Graded Algebra | 103 | 209 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/dga-additions.pdf) | [dga-additions/](additions/dga-additions/) |
| Additions to More on Groupoid Schemes | 101 | 106 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/more-groupoids-additions.pdf) | [more-groupoids-additions/](additions/more-groupoids-additions/) |
| Additions to Varieties | 90 | 122 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/varieties-additions.pdf) | [varieties-additions/](additions/varieties-additions/) |
| Additions to Algebraic and Formal Geometry | 88 | 93 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/algebraization-additions.pdf) | [algebraization-additions/](additions/algebraization-additions/) |
| Additions to Cohomology of Schemes | 79 | 94 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/coherent-additions.pdf) | [coherent-additions/](additions/coherent-additions/) |
| Additions to Algebraic Curves | 55 | 67 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/curves-additions.pdf) | [curves-additions/](additions/curves-additions/) |
| Additions to Topology | 52 | 42 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/topology-additions.pdf) | [topology-additions/](additions/topology-additions/) |
| Additions to Derived Categories of Varieties | 50 | 58 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/equiv-additions.pdf) | [equiv-additions/](additions/equiv-additions/) |
| Additions to Resolution of Surfaces | 40 | 66 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/resolve-additions.pdf) | [resolve-additions/](additions/resolve-additions/) |
| Additions to Discriminants and Differents | 38 | 46 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/discriminant-additions.pdf) | [discriminant-additions/](additions/discriminant-additions/) |
| Additions to de Rham Cohomology | 37 | 55 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/derham-additions.pdf) | [derham-additions/](additions/derham-additions/) |
| Additions to Groupoid Schemes | 36 | 30 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/groupoids-additions.pdf) | [groupoids-additions/](additions/groupoids-additions/) |
| Additions to Picard Schemes of Curves | 35 | 38 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/pic-additions.pdf) | [pic-additions/](additions/pic-additions/) |
| Additions to Descent | 34 | 38 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/descent-additions.pdf) | [descent-additions/](additions/descent-additions/) |
| Additions to Fields | 33 | 38 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/fields-additions.pdf) | [fields-additions/](additions/fields-additions/) |
| Additions to Derived Categories | 31 | 60 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/derived-additions.pdf) | [derived-additions/](additions/derived-additions/) |
| Additions to More on Algebra | 28 | 34 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/more-algebra-additions.pdf) | [more-algebra-additions/](additions/more-algebra-additions/) |
| Additions to Deformation Problems | 24 | 37 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/examples-defos-additions.pdf) | [examples-defos-additions/](additions/examples-defos-additions/) |
| Additions to Divided Power Algebra | 23 | 24 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/dpa-additions.pdf) | [dpa-additions/](additions/dpa-additions/) |
| Additions to Criteria for Representability | 22 | 22 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/criteria-additions.pdf) | [criteria-additions/](additions/criteria-additions/) |
| Additions to Intersection Theory | 20 | 23 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/intersection-additions.pdf) | [intersection-additions/](additions/intersection-additions/) |
| Additions to Moduli of Curves | 20 | 20 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/moduli-curves-additions.pdf) | [moduli-curves-additions/](additions/moduli-curves-additions/) |
| Additions to Divisors | 19 | 19 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/divisors-additions.pdf) | [divisors-additions/](additions/divisors-additions/) |
| Additions to Relative Cycles | 18 | 16 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/relative-cycles-additions.pdf) | [relative-cycles-additions/](additions/relative-cycles-additions/) |
| Additions to Sheaves on Algebraic Stacks | 12 | 31 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/stacks-sheaves-additions.pdf) | [stacks-sheaves-additions/](additions/stacks-sheaves-additions/) |
| Additions to The Trace Formula | 12 | 13 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/trace-additions.pdf) | [trace-additions/](additions/trace-additions/) |
| Additions to More on Morphisms | 11 | 13 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/more-morphisms-additions.pdf) | [more-morphisms-additions/](additions/more-morphisms-additions/) |
| Additions to Quotients of Groupoids | 10 | 9 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/groupoids-quotients-additions.pdf) | [groupoids-quotients-additions/](additions/groupoids-quotients-additions/) |
| Additions to Morphisms of Schemes | 10 | 11 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/morphisms-additions.pdf) | [morphisms-additions/](additions/morphisms-additions/) |
| Additions to Brauer Groups | 9 | 14 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/brauer-additions.pdf) | [brauer-additions/](additions/brauer-additions/) |
| Additions to Deformation Theory | 9 | 8 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/defos-additions.pdf) | [defos-additions/](additions/defos-additions/) |
| Additions to Dualizing Complexes | 9 | 12 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/dualizing-additions.pdf) | [dualizing-additions/](additions/dualizing-additions/) |
| Additions to Functors and Morphisms | 8 | 11 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/functors-additions.pdf) | [functors-additions/](additions/functors-additions/) |
| Additions to Stacks | 8 | 9 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/stacks-additions.pdf) | [stacks-additions/](additions/stacks-additions/) |
| Additions to More on Flatness | 7 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/flat-additions.pdf) | [flat-additions/](additions/flat-additions/) |
| Additions to Local Cohomology | 7 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/local-cohomology-additions.pdf) | [local-cohomology-additions/](additions/local-cohomology-additions/) |
| Additions to Cohomology of Sheaves | 5 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/cohomology-additions.pdf) | [cohomology-additions/](additions/cohomology-additions/) |
| Additions to Derived Categories of Schemes | 5 | 9 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/perfect-additions.pdf) | [perfect-additions/](additions/perfect-additions/) |
| Additions to Sheaves on Spaces | 5 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/sheaves-additions.pdf) | [sheaves-additions/](additions/sheaves-additions/) |
| Additions to More on Morphisms of Spaces | 5 | 10 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/spaces-more-morphisms-additions.pdf) | [spaces-more-morphisms-additions/](additions/spaces-more-morphisms-additions/) |
| Additions to Duality for Schemes | 4 | 5 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/duality-additions.pdf) | [duality-additions/](additions/duality-additions/) |
| Additions to Sites and Sheaves | 4 | 6 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/sites-additions.pdf) | [sites-additions/](additions/sites-additions/) |
| Additions to The Cotangent Complex | 3 | 5 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/cotangent-additions.pdf) | [cotangent-additions/](additions/cotangent-additions/) |
| Additions to Étale Morphisms of Schemes | 3 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/etale-additions.pdf) | [etale-additions/](additions/etale-additions/) |
| Additions to Semistable Reduction | 3 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/models-additions.pdf) | [models-additions/](additions/models-additions/) |
| Additions to Constructions of Schemes | 2 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/constructions-additions.pdf) | [constructions-additions/](additions/constructions-additions/) |
| Additions to Limits of Schemes | 2 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/limits-additions.pdf) | [limits-additions/](additions/limits-additions/) |
| Additions to More Étale Cohomology | 2 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/more-etale-additions.pdf) | [more-etale-additions/](additions/more-etale-additions/) |
| Additions to Properties of Schemes | 2 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/properties-additions.pdf) | [properties-additions/](additions/properties-additions/) |
| Additions to Examples of Stacks | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/examples-stacks-additions.pdf) | [examples-stacks-additions/](additions/examples-stacks-additions/) |
| Additions to Quot and Hilbert Spaces | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/quot-additions.pdf) | [quot-additions/](additions/quot-additions/) |
| Additions to Cohomology on Sites | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/sites-cohomology-additions.pdf) | [sites-cohomology-additions/](additions/sites-cohomology-additions/) |
| Additions to Smoothing Ring Maps | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/smoothing-additions.pdf) | [smoothing-additions/](additions/smoothing-additions/) |
| Additions to Cohomology of Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/spaces-cohomology-additions.pdf) | [spaces-cohomology-additions/](additions/spaces-cohomology-additions/) |
| Additions to Divisors on Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/spaces-divisors-additions.pdf) | [spaces-divisors-additions/](additions/spaces-divisors-additions/) |
| Additions to Groupoids in Algebraic Spaces | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/spaces-groupoids-additions.pdf) | [spaces-groupoids-additions/](additions/spaces-groupoids-additions/) |
| Additions to Derived Categories of Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/spaces-perfect-additions.pdf) | [spaces-perfect-additions/](additions/spaces-perfect-additions/) |

## Part II: by area

| Chapter | Results | Pages | PDF | Source |
|---|---:|---:|---|---|
| Complex structures on $S^6$ | 2,061 | 4,400 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-s6.pdf) | [results-s6/](areas/results-s6/) |
| Spectral and trace-formula approaches to RH | 1,728 | 2,100 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-spectral-rh.pdf) | [results-spectral-rh/](areas/results-spectral-rh/) |
| Algebra | 1,551 | 1,239 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-algebra.pdf) | [results-algebra/](areas/results-algebra/) |
| Hodge theory and algebraic cycles | 1,183 | 1,463 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-hodge-cycles.pdf) | [results-hodge-cycles/](areas/results-hodge-cycles/) |
| results-anabelian | 1,179 | 1,095 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-anabelian.pdf) | [results-anabelian/](areas/results-anabelian/) |
| Zeros of zeta and L-functions | 1,160 | 1,500 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-zeros-l-functions.pdf) | [results-zeros-l-functions/](areas/results-zeros-l-functions/) |
| results-padic-crystalline | 1,131 | 1,344 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-padic-crystalline.pdf) | [results-padic-crystalline/](areas/results-padic-crystalline/) |
| Homotopy theory and category theory | 916 | 1,250 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-homotopy-categories.pdf) | [results-homotopy-categories/](areas/results-homotopy-categories/) |
| Algebraic complexity | 765 | 835 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-algebraic-complexity.pdf) | [results-algebraic-complexity/](areas/results-algebraic-complexity/) |
| Motives, periods and transcendence | 762 | 693 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-motives-periods.pdf) | [results-motives-periods/](areas/results-motives-periods/) |
| results-fermat-selmer | 740 | 695 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-fermat-selmer.pdf) | [results-fermat-selmer/](areas/results-fermat-selmer/) |
| Arithmetic of number fields and CM | 701 | 1,192 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-arithmetic-cm.pdf) | [results-arithmetic-cm/](areas/results-arithmetic-cm/) |
| Geometric complexity theory | 649 | 754 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-gct.pdf) | [results-gct/](areas/results-gct/) |
| results-picard-fundamental-groups | 540 | 474 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-picard-fundamental-groups.pdf) | [results-picard-fundamental-groups/](areas/results-picard-fundamental-groups/) |
| Not yet sorted | 530 | 177 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-unsorted.pdf) | [results-unsorted/](areas/results-unsorted/) |
| Boolean and computational complexity | 491 | 685 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-boolean-complexity.pdf) | [results-boolean-complexity/](areas/results-boolean-complexity/) |
| Topology and geometry | 478 | 509 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-topology.pdf) | [results-topology/](areas/results-topology/) |
| Algebraic geometry | 421 | 348 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-algebraic-geometry.pdf) | [results-algebraic-geometry/](areas/results-algebraic-geometry/) |
| results-k-theory-iwasawa | 377 | 403 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-k-theory-iwasawa.pdf) | [results-k-theory-iwasawa/](areas/results-k-theory-iwasawa/) |
| Manifolds and tame topology | 291 | 205 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-manifolds.pdf) | [results-manifolds/](areas/results-manifolds/) |
| Modular forms, moonshine and theta series | 235 | 225 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-modular-moonshine.pdf) | [results-modular-moonshine/](areas/results-modular-moonshine/) |
| results-algorithms-number-theory | 146 | 150 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-algorithms-number-theory.pdf) | [results-algorithms-number-theory/](areas/results-algorithms-number-theory/) |
| Number theory | 137 | 109 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-number-theory.pdf) | [results-number-theory/](areas/results-number-theory/) |
| results-counting-heights | 73 | 79 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-counting-heights.pdf) | [results-counting-heights/](areas/results-counting-heights/) |
| Complexity theory | 3 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-4/results-complexity.pdf) | [results-complexity/](areas/results-complexity/) |
