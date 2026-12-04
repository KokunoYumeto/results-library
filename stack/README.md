# The results stack

This folder of the [results library](https://github.com/KokunoYumeto/results-library) holds every result of this project's AI research runs, written in the format of the [Stacks project](https://stacks.math.columbia.edu):
**24,536 results in 92 chapters, 28,683 pages** in the single-chapter PDFs. It is assembled by script from the project's
[results library](https://kokunoyumeto.github.io/results-library/), where every result also has its own web page, and it is
rebuilt as new results come in.

- **Part I, beside the Stacks project** (`additions/`): 5,439 results in 67 chapters, 6,717 pages. Each chapter stands beside the
  chapter of the Stacks project that the project's sorting run placed its results with; the same chapters are in the
  [AI-integrated Stacks edition](https://github.com/KokunoYumeto/unofficial-stacks-project-ai-drafts/blob/main/extensions/ADDITIONS.md).
- **Part II, by area** (`areas/`): 19,097 results in 25 chapters, 21,966 pages: every other result, one chapter per area of the
  library (number theory and the Riemann hypothesis, complex structures on the six-sphere, complexity, algebra, motives,
  topology and the rest), one section per source paper.

Each chapter is one LaTeX file in the Stacks project's conventions; it builds with the Stacks project's own preamble, with
no package added (put it in a checkout of the Stacks project and run pdflatex). Beside it: its bibliography, `RECORDS.jsonl`
(each result's producing model, credit, checks and relation to the Stacks project), `NOTATION.tsv` (notation the assembling
script supplied where a paper left it undefined) and, in Part I, `HOMES.tsv`. The PDFs in the release
[stack-2026-12-04-2](https://github.com/KokunoYumeto/results-library/releases/tag/stack-2026-12-04-2) are built from the same files, with long lines and wide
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
| Additions to Simplicial Methods | 1,404 | 1,829 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/simplicial-additions.pdf) | [simplicial-additions/](additions/simplicial-additions/) |
| Additions to Crystalline Cohomology | 758 | 831 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/crystalline-additions.pdf) | [crystalline-additions/](additions/crystalline-additions/) |
| Additions to Fundamental Groups of Schemes | 701 | 806 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/pione-additions.pdf) | [pione-additions/](additions/pione-additions/) |
| Additions to Moduli Stacks | 257 | 453 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/moduli-additions.pdf) | [moduli-additions/](additions/moduli-additions/) |
| Additions to Étale Cohomology | 255 | 272 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/etale-cohomology-additions.pdf) | [etale-cohomology-additions/](additions/etale-cohomology-additions/) |
| Additions to Commutative Algebra | 214 | 212 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/algebra-additions.pdf) | [algebra-additions/](additions/algebra-additions/) |
| Additions to Weil Cohomology Theories | 169 | 243 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/weil-additions.pdf) | [weil-additions/](additions/weil-additions/) |
| Additions to Homological Algebra | 158 | 205 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/homology-additions.pdf) | [homology-additions/](additions/homology-additions/) |
| Additions to Chow Homology | 143 | 165 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/chow-additions.pdf) | [chow-additions/](additions/chow-additions/) |
| Additions to Categories | 140 | 144 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/categories-additions.pdf) | [categories-additions/](additions/categories-additions/) |
| Additions to Differential Graded Algebra | 103 | 209 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/dga-additions.pdf) | [dga-additions/](additions/dga-additions/) |
| Additions to More on Groupoid Schemes | 101 | 106 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/more-groupoids-additions.pdf) | [more-groupoids-additions/](additions/more-groupoids-additions/) |
| Additions to Varieties | 90 | 120 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/varieties-additions.pdf) | [varieties-additions/](additions/varieties-additions/) |
| Additions to Algebraic and Formal Geometry | 88 | 91 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/algebraization-additions.pdf) | [algebraization-additions/](additions/algebraization-additions/) |
| Additions to Cohomology of Schemes | 79 | 92 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/coherent-additions.pdf) | [coherent-additions/](additions/coherent-additions/) |
| Additions to Algebraic Curves | 55 | 67 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/curves-additions.pdf) | [curves-additions/](additions/curves-additions/) |
| Additions to Topology | 51 | 40 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/topology-additions.pdf) | [topology-additions/](additions/topology-additions/) |
| Additions to Derived Categories of Varieties | 50 | 55 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/equiv-additions.pdf) | [equiv-additions/](additions/equiv-additions/) |
| Additions to Resolution of Surfaces | 40 | 66 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/resolve-additions.pdf) | [resolve-additions/](additions/resolve-additions/) |
| Additions to Discriminants and Differents | 38 | 46 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/discriminant-additions.pdf) | [discriminant-additions/](additions/discriminant-additions/) |
| Additions to de Rham Cohomology | 37 | 53 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/derham-additions.pdf) | [derham-additions/](additions/derham-additions/) |
| Additions to Groupoid Schemes | 36 | 30 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/groupoids-additions.pdf) | [groupoids-additions/](additions/groupoids-additions/) |
| Additions to Picard Schemes of Curves | 35 | 37 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/pic-additions.pdf) | [pic-additions/](additions/pic-additions/) |
| Additions to Descent | 34 | 38 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/descent-additions.pdf) | [descent-additions/](additions/descent-additions/) |
| Additions to Fields | 33 | 38 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/fields-additions.pdf) | [fields-additions/](additions/fields-additions/) |
| Additions to Derived Categories | 31 | 57 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/derived-additions.pdf) | [derived-additions/](additions/derived-additions/) |
| Additions to More on Algebra | 28 | 33 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/more-algebra-additions.pdf) | [more-algebra-additions/](additions/more-algebra-additions/) |
| Additions to Deformation Problems | 24 | 36 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/examples-defos-additions.pdf) | [examples-defos-additions/](additions/examples-defos-additions/) |
| Additions to Divided Power Algebra | 23 | 22 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/dpa-additions.pdf) | [dpa-additions/](additions/dpa-additions/) |
| Additions to Criteria for Representability | 22 | 22 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/criteria-additions.pdf) | [criteria-additions/](additions/criteria-additions/) |
| Additions to Intersection Theory | 20 | 22 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/intersection-additions.pdf) | [intersection-additions/](additions/intersection-additions/) |
| Additions to Moduli of Curves | 20 | 20 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/moduli-curves-additions.pdf) | [moduli-curves-additions/](additions/moduli-curves-additions/) |
| Additions to Divisors | 19 | 18 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/divisors-additions.pdf) | [divisors-additions/](additions/divisors-additions/) |
| Additions to Relative Cycles | 18 | 15 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/relative-cycles-additions.pdf) | [relative-cycles-additions/](additions/relative-cycles-additions/) |
| Additions to Sheaves on Algebraic Stacks | 12 | 31 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/stacks-sheaves-additions.pdf) | [stacks-sheaves-additions/](additions/stacks-sheaves-additions/) |
| Additions to The Trace Formula | 12 | 13 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/trace-additions.pdf) | [trace-additions/](additions/trace-additions/) |
| Additions to More on Morphisms | 11 | 13 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/more-morphisms-additions.pdf) | [more-morphisms-additions/](additions/more-morphisms-additions/) |
| Additions to Quotients of Groupoids | 10 | 9 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/groupoids-quotients-additions.pdf) | [groupoids-quotients-additions/](additions/groupoids-quotients-additions/) |
| Additions to Morphisms of Schemes | 10 | 10 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/morphisms-additions.pdf) | [morphisms-additions/](additions/morphisms-additions/) |
| Additions to Brauer Groups | 9 | 13 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/brauer-additions.pdf) | [brauer-additions/](additions/brauer-additions/) |
| Additions to Deformation Theory | 9 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/defos-additions.pdf) | [defos-additions/](additions/defos-additions/) |
| Additions to Dualizing Complexes | 9 | 12 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/dualizing-additions.pdf) | [dualizing-additions/](additions/dualizing-additions/) |
| Additions to Functors and Morphisms | 8 | 11 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/functors-additions.pdf) | [functors-additions/](additions/functors-additions/) |
| Additions to Stacks | 8 | 9 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/stacks-additions.pdf) | [stacks-additions/](additions/stacks-additions/) |
| Additions to More on Flatness | 7 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/flat-additions.pdf) | [flat-additions/](additions/flat-additions/) |
| Additions to Local Cohomology | 7 | 7 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/local-cohomology-additions.pdf) | [local-cohomology-additions/](additions/local-cohomology-additions/) |
| Additions to Cohomology of Sheaves | 5 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/cohomology-additions.pdf) | [cohomology-additions/](additions/cohomology-additions/) |
| Additions to Derived Categories of Schemes | 5 | 8 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/perfect-additions.pdf) | [perfect-additions/](additions/perfect-additions/) |
| Additions to Sheaves on Spaces | 5 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/sheaves-additions.pdf) | [sheaves-additions/](additions/sheaves-additions/) |
| Additions to More on Morphisms of Spaces | 5 | 10 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/spaces-more-morphisms-additions.pdf) | [spaces-more-morphisms-additions/](additions/spaces-more-morphisms-additions/) |
| Additions to Duality for Schemes | 4 | 5 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/duality-additions.pdf) | [duality-additions/](additions/duality-additions/) |
| Additions to Sites and Sheaves | 4 | 6 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/sites-additions.pdf) | [sites-additions/](additions/sites-additions/) |
| Additions to The Cotangent Complex | 3 | 5 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/cotangent-additions.pdf) | [cotangent-additions/](additions/cotangent-additions/) |
| Additions to Étale Morphisms of Schemes | 3 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/etale-additions.pdf) | [etale-additions/](additions/etale-additions/) |
| Additions to Semistable Reduction | 3 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/models-additions.pdf) | [models-additions/](additions/models-additions/) |
| Additions to Constructions of Schemes | 2 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/constructions-additions.pdf) | [constructions-additions/](additions/constructions-additions/) |
| Additions to Limits of Schemes | 2 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/limits-additions.pdf) | [limits-additions/](additions/limits-additions/) |
| Additions to More Étale Cohomology | 2 | 4 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/more-etale-additions.pdf) | [more-etale-additions/](additions/more-etale-additions/) |
| Additions to Properties of Schemes | 2 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/properties-additions.pdf) | [properties-additions/](additions/properties-additions/) |
| Additions to Examples of Stacks | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/examples-stacks-additions.pdf) | [examples-stacks-additions/](additions/examples-stacks-additions/) |
| Additions to Quot and Hilbert Spaces | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/quot-additions.pdf) | [quot-additions/](additions/quot-additions/) |
| Additions to Cohomology on Sites | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/sites-cohomology-additions.pdf) | [sites-cohomology-additions/](additions/sites-cohomology-additions/) |
| Additions to Smoothing Ring Maps | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/smoothing-additions.pdf) | [smoothing-additions/](additions/smoothing-additions/) |
| Additions to Cohomology of Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/spaces-cohomology-additions.pdf) | [spaces-cohomology-additions/](additions/spaces-cohomology-additions/) |
| Additions to Divisors on Algebraic Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/spaces-divisors-additions.pdf) | [spaces-divisors-additions/](additions/spaces-divisors-additions/) |
| Additions to Groupoids in Algebraic Spaces | 1 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/spaces-groupoids-additions.pdf) | [spaces-groupoids-additions/](additions/spaces-groupoids-additions/) |
| Additions to Derived Categories of Spaces | 1 | 2 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/spaces-perfect-additions.pdf) | [spaces-perfect-additions/](additions/spaces-perfect-additions/) |

## Part II: by area

| Chapter | Results | Pages | PDF | Source |
|---|---:|---:|---|---|
| Complex structures on $S^6$ | 2,061 | 4,400 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-s6.pdf) | [results-s6/](areas/results-s6/) |
| Algebra | 1,985 | 1,626 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-algebra.pdf) | [results-algebra/](areas/results-algebra/) |
| Spectral and trace-formula approaches to RH | 1,922 | 2,044 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-spectral-rh.pdf) | [results-spectral-rh/](areas/results-spectral-rh/) |
| Hodge theory and algebraic cycles | 1,482 | 1,670 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-hodge-cycles.pdf) | [results-hodge-cycles/](areas/results-hodge-cycles/) |
| results-anabelian | 1,264 | 1,084 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-anabelian.pdf) | [results-anabelian/](areas/results-anabelian/) |
| Homotopy theory and category theory | 1,210 | 1,446 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-homotopy-categories.pdf) | [results-homotopy-categories/](areas/results-homotopy-categories/) |
| Zeros of zeta and L-functions | 1,200 | 1,502 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-zeros-l-functions.pdf) | [results-zeros-l-functions/](areas/results-zeros-l-functions/) |
| results-padic-crystalline | 1,178 | 1,351 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-padic-crystalline.pdf) | [results-padic-crystalline/](areas/results-padic-crystalline/) |
| Algebraic complexity | 765 | 835 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-algebraic-complexity.pdf) | [results-algebraic-complexity/](areas/results-algebraic-complexity/) |
| Motives, periods and transcendence | 743 | 666 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-motives-periods.pdf) | [results-motives-periods/](areas/results-motives-periods/) |
| Arithmetic of number fields and CM | 670 | 1,167 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-arithmetic-cm.pdf) | [results-arithmetic-cm/](areas/results-arithmetic-cm/) |
| Geometric complexity theory | 650 | 755 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-gct.pdf) | [results-gct/](areas/results-gct/) |
| results-fermat-selmer | 580 | 536 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-fermat-selmer.pdf) | [results-fermat-selmer/](areas/results-fermat-selmer/) |
| results-picard-fundamental-groups | 540 | 474 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-picard-fundamental-groups.pdf) | [results-picard-fundamental-groups/](areas/results-picard-fundamental-groups/) |
| Not yet sorted | 523 | 176 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-unsorted.pdf) | [results-unsorted/](areas/results-unsorted/) |
| Topology and geometry | 399 | 429 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-topology.pdf) | [results-topology/](areas/results-topology/) |
| Algebraic geometry | 387 | 326 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-algebraic-geometry.pdf) | [results-algebraic-geometry/](areas/results-algebraic-geometry/) |
| Boolean and computational complexity | 344 | 371 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-boolean-complexity.pdf) | [results-boolean-complexity/](areas/results-boolean-complexity/) |
| results-k-theory-iwasawa | 329 | 357 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-k-theory-iwasawa.pdf) | [results-k-theory-iwasawa/](areas/results-k-theory-iwasawa/) |
| Manifolds and tame topology | 273 | 186 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-manifolds.pdf) | [results-manifolds/](areas/results-manifolds/) |
| Modular forms, moonshine and theta series | 235 | 225 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-modular-moonshine.pdf) | [results-modular-moonshine/](areas/results-modular-moonshine/) |
| results-algorithms-number-theory | 146 | 150 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-algorithms-number-theory.pdf) | [results-algorithms-number-theory/](areas/results-algorithms-number-theory/) |
| Number theory | 135 | 108 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-number-theory.pdf) | [results-number-theory/](areas/results-number-theory/) |
| results-counting-heights | 73 | 79 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-counting-heights.pdf) | [results-counting-heights/](areas/results-counting-heights/) |
| Complexity theory | 3 | 3 | [PDF](https://github.com/KokunoYumeto/results-library/releases/download/stack-2026-12-04-2/results-complexity.pdf) | [results-complexity/](areas/results-complexity/) |
