# Areas of the results index

The areas are the roots of the question tree. Each is a question of the form "what did our runs prove, reduce or refute in
this area?". Every root question of the index has an area as its parent. Every result carries the area of its paper in
`questions`, and its specific questions too, where it has them. Main 329fb1e6 (Claude Opus 5.5 at effort max) wrote this
file on 26 Nov 2026 from the runs' paper titles and section headings.

How the tags are set:
- AREA_MAP.tsv maps each run, or a folder or file inside it, to its areas. It records main's reading of the paper's title
  and headings. mech_index.py applies it at every rebuild, so a new checkpoint is tagged without a new reading.
- Main's slices tag the entries they make by the same table: staging/main_areas.
- A root question gets its area through staging/main_areas:
  - Q:run-RUN-* and Q:open-RUN-* through their run;
  - questions on cotes through the cote's subject;
  - the named questions by reading.

Each line below is one area: its qid, its parent, and what it covers. The line is the area question's `asked_at` place.

- Q:area-number-theory (root): number theory: what our runs proved, reduced or refuted
- Q:area-zeros-l-functions (parent Q:area-number-theory): zeros of zeta and L-functions: the Riemann hypothesis and its generalizations (Dirichlet, Hecke, Artin, automorphic, Dedekind, schemes and motives over Z), zero-free regions, simplicity and positions of zeros, Alpoge's proof and its steps
- Q:area-spectral-rh (parent Q:area-zeros-l-functions): spectral and trace-formula approaches to RH: Connes's cutoff and prolate operators, Connes-Consani, trace and determinant formulas (cote 1), positivity of Weil's distribution, positive Hilbert completions of the zeros
- Q:area-arithmetic-cm (parent Q:area-number-theory): arithmetic of number fields and CM: class numbers and Brauer-Siegel, CM abelian varieties, theta functions and theta lifts, Galois orbits, effective Andre-Oort
- Q:area-k-theory-iwasawa (parent Q:area-number-theory): K-groups of rings of integers, Iwasawa theory and cyclotomic fields: Vandiver, Greenberg, Soule characters, Anderson-Ihara
- Q:area-algorithms-number-theory (parent Q:area-number-theory): algorithms in number theory and finite fields under (G)RH: deterministic constructions, factoring, certificates
- Q:area-fermat-selmer (parent Q:area-number-theory): Fermat curves, Selmer sections and rational points
- Q:area-modular-moonshine (parent Q:area-number-theory): modular forms, moonshine and theta series: umbral moonshine, lambency, Niemeier lattices, eta products
- Q:area-anabelian (root): anabelian geometry and the Grothendieck-Teichmuller group: the section conjecture, GT-hat and its relations, Ihara's question, Teichmuller towers, multi-Galois topoi, dessins (La Longue Marche, the Esquisse, cote 149)
- Q:area-algebraic-geometry (root): algebraic geometry: what our runs proved, reduced or refuted
- Q:area-hodge-cycles (parent Q:area-algebraic-geometry): Hodge theory and algebraic cycles: the Hodge conjecture (abelian varieties, Weil classes, Mumford's classes), the standard conjectures, equivalences of cycles, Albanese and Jacobians
- Q:area-padic-crystalline (parent Q:area-algebraic-geometry): p-adic and crystalline cohomology, divided powers, Frobenius and inertia: Dieudonne theory, formal groups and heights, unit-root parts, Grothendieck's crystalline questions
- Q:area-picard-fundamental-groups (parent Q:area-algebraic-geometry): Picard and Albanese schemes, fundamental groups, cohomological dimension, Lefschetz theorems, duality and vanishing, mostly in positive characteristic
- Q:area-motives-periods (parent Q:area-algebraic-geometry): motives, periods and transcendence: motivic Galois gerbes, absolute cohomology, CM periods, zeta functions of schemes
- Q:area-counting-heights (parent Q:area-algebraic-geometry): counting varieties and points, equations and heights
- Q:area-topology (root): topology and geometry: what our runs proved, reduced or refuted
- Q:area-s6 (parent Q:area-topology): complex structures on S^6: the (3,4,...) family, its periods and moduli, torus-fibred threefolds, monodromy in the group of homotopy spheres, the resulting manifolds
- Q:area-manifolds (parent Q:area-topology): manifolds and tame topology: surgery, tubes, collars and stratified spaces, L2-invariants, pseudoline arrangements, posets and maquettes
- Q:area-homotopy-categories (root): homotopy theory and category theory: derivators, localizers and test categories, asphericity, topoi and accessible categories, finite categories and monoids (Les Derivateurs, Pursuing Stacks)
- Q:area-complexity (root): complexity theory: what our runs proved, reduced or refuted
- Q:area-gct (parent Q:area-complexity): geometric complexity theory: plethysm and Kronecker coefficients, positivity and occurrence obstructions, Mulmuley's nonstandard RH, the GCT flip
- Q:area-algebraic-complexity (parent Q:area-complexity): algebraic complexity: VP versus VNP and permanent versus determinant, tensor rank and border rank, Grothendieck's inequality
- Q:area-boolean-complexity (parent Q:area-complexity): Boolean and computational complexity: P versus NP, circuits, SAT and exact algorithms, scheduling
- Q:area-algebra (root): algebra: commutative algebra (integer-valued polynomials, Cohen rings, flatness, descent), semirings, lattices and representation rings, Lie theory and group schemes
