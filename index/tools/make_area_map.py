"""usage: python -I -B make_area_map.py
Writes results_index/AREA_MAP.tsv from the rules below (main's reading of the runs' paper titles and section headings,
26 Nov 2026; scratchpad run_titles.tsv, folders.py, filehead.py, heads.py). A rule: run, a regex searched in the path
inside the run's folder ('.*' for the whole run), the areas. Within a run the first matching rule wins."""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
OUT = "~/Documents/results_index/AREA_MAP.tsv"
BY = "Claude Opus 5.5 at effort max, agent main session 329fb1e6"
D = "2026-11-26"
Z, SP, CM, KI, AL, FS, MM = ("zeros-l-functions", "spectral-rh", "arithmetic-cm", "k-theory-iwasawa",
                             "algorithms-number-theory", "fermat-selmer", "modular-moonshine")
AN, AG, HC, PC, PF, MP, CH = ("anabelian", "algebraic-geometry", "hodge-cycles", "padic-crystalline",
                              "picard-fundamental-groups", "motives-periods", "counting-heights")
TO, S6, MF, HO, CX, GCT, ALC, BC, ALG = ("topology", "s6", "manifolds", "homotopy-categories", "complexity", "gct",
                                         "algebraic-complexity", "boolean-complexity", "algebra")
R = []


def rule(run, path, areas, why):
    R.append((run, path, " ; ".join("Q:area-" + a for a in areas.split()), why))


for r in ("S6_SERIES_PUBLISH S6_SERIES_GRIND S6_10_PAPERS S6_09_PAPERS S6_06_BLIND S6_03_CDP S6_04_MAPS_MANIFOLDS "
          "S6_02_PUSH S6_07_PAPER S6_05_ARITHMETIC S6_02_FAMILY S6_01_INVARIANTS").split():
    rule(r, ".*", S6, "title: The (3,4,...) family of complex six-spheres (papers I-V and their predecessors)")
rule("Q03_DEPOSIT", ".*", BC, "title: Polynomial-time unit-job scheduling for every fixed number of machines")
for r, why in (("LM4_SUCCESSOR", "La Longue Marche: binary cover, periodic braids, arithmetic lattice"),
               ("LM8_PUSH", "La Longue Marche: metabelian torsion, descent equation, limiting topos"),
               ("EXIT_TOWER", "the Teichmuller tower: completion, framed groupoids, MDT structure"),
               ("LM4_FINITE_GROUP_ACTIONS", "La Longue Marche: finite group actions on GT-hat"),
               ("SECTIONS_OVER_Q", "sections over Q: birational comparison, Legendre representation"),
               ("ANABELIAN_SUCCESSOR", "title: sections in characteristic p, reconstruction from etale topoi"),
               ("LM7_PUSH", "La Longue Marche: residue complex, cyclotomic centralizer"),
               ("SECTION_GHOSTS", "sections: elliptic audit, fixed-pair compatibility"),
               ("ANABELIAN_A1_SUCCESSOR", "title: sections, cuspidal exactness, arithmetic continuations"),
               ("DELTA_ON_GT", "Delta on GT-hat: sign object, CM fields, ample subgroups"),
               ("ANABELIAN_149_PUSH", "cote 149: point sections in characteristic p, reconstruction of schemes"),
               ("LM6_POINTS_AS_SECTIONS", "the anabelian conjectures and their groupoid form"),
               ("LM5_MULTI_GALOIS_TOPOI", "multi-Galois topoi, the later Montpellier topoi"),
               ("GT_TOWER_CHECK", "GT tower: completed pairs, local matching, centralizers"),
               ("LM8_LIE_APPROXIMATIONS", "Lie approximations: virtual surface structures, adelic approximations"),
               ("ANABELIAN_A1", "title: point separation, proof audit and its scope"),
               ("LM3b_TEICHMULLER_PUSH", "the Teichmuller tower"),
               ("FLAGGED_149", "cote 149: group-theoretic assertions, valuations, birational quotient"),
               ("LM3_TEICHMULLER_TOWER", "the Teichmuller tower: arithmetic curves, the fundamental conjecture"),
               ("LM2_LOOP_EQUATIONS", "loop equations and the GT Lie algebra"),
               ("EXIT_ONE_TYPE", "exit categories of moduli: compactifications, codimension levels"),
               ("CYCLOTOMIC_KERNEL", "title: the cyclotomic kernel and cuspidal centralizers, cote 149"),
               ("GT_AFTER_H17", "title: the arithmetic quotient of the profinite GT group"),
               ("DELTA23", "Delta on GT: level-six Atkin-Lehner tests, Hilbert symbols, adelic frames"),
               ("h17-note", "title: relation (IV) of Nakamura and Schneps on GT-hat"),
               ("hexagon-2611.01024", "title: the profinite GT monoid is a group (Lochak-Schneps)"),
               ("map-galois-anabelian-20261124", "the Galois/anabelian map")):
    rule(r, ".*", AN, why)
rule("LM1_GROUP_SCHEMES", ".*", AN + " " + ALG, "La Longue Marche part 1: the modular triple, matrix schemes, envelopes")
rule("LM1_GROUP_SCHEMES_rerun_20261112", ".*", AN + " " + ALG, "La Longue Marche part 1 (rerun): modular schemes")
rule("LM7_FERMAT_TOWER", ".*", AN + " " + FS, "the Fermat tower: integral structure, homology, Kummer coordinates")
rule("FERMAT_SECTIONS", ".*", FS + " " + AN, "title: Fermat's theorem for Selmer sections")
rule("FERMAT_SUCCESSOR", ".*", FS + " " + AN, "the Selmer argument, quartic and classical exponents")
rule("IHARA_AFTER_STEP17", ".*", AN + " " + KI, "title: Anderson and Ihara's question after Sharifi")
rule("hexagon-2611.00939", ".*", AN + " " + KI, "title: Anderson-Ihara's question under Vandiver")
rule("K17", ".*", KI + " " + AN, "title: K-groups of Z, Soule characters, pro-l kernels of the tripod")
rule("KTOWER", ".*", KI + " " + AN, "title: Galois action on the tower, K-groups of Z, cote 149")
rule("AN_GRH", ".*", AN + " " + Z, "title: anabelian point separation, cyclotomic certificates, effective Galois bounds")
for r in ("FINMON REVLOC FREX BISITE S2COUNT TOTAL_ASPHERICITY INDLOCAL DER_LOCALIZERS POLES TOTEX2 RESIDUE CATHOT STRATA "
          "PATHS GALOIS DER_FOLLOWUP TOTEX PRETOT FINMON_CP2 hexagon-2611.01026 hexagon-2611.01041 hexagon-2611.01042 "
          "map-homotopy-20261124 RESEARCH_SA09 RESEARCH_SA10").split():
    rule(r, ".*", HO, "Les Derivateurs / categories: localizers, asphericity, finite categories and monoids, gluing")
rule("ALP_MACHINE", ".*", Z + " " + CM, "title: mixed CM theta sections, lift costs, arithmetic comparison gates")
rule("ALP_MACHINE_run2003", ".*", Z + " " + CM, "ALP_MACHINE run 20:03: the oscillator comparison")
rule("ALP_CONNES", "modules/(spectral_|trace_|sites_|bcm_)", SP,
     "spectral triples, prolate operators, trace windows, the arithmetic site, BCM systems (138 entries)")
rule("ALP_CONNES", ".*", Z + " " + CM, "the cubic CM route: cubic deformation rings, Type I/II rigidity, Kummer rungs, theta "
     "indices (440 entries; its run questions are on this route, Q:rh-cubic-hecke-q-omega)")
rule("GRH_NIGHT", ".*", Z, "title: GRH, methods, and the Grothendieck programme")
rule("ALPOGE_BRIDGES", ".*", Z, "title: Riemann hypothesis and Dirichlet GRH, Grothendieck's programme")
rule("MAS_ARTIN", ".*", Z, "the five-dimensional Artin gate, Masullo's chapters")
rule("BEYOND_DIRICHLET", "papers/paper_I/", KI, "title: the 3-primary K-groups of Q(omega, 269^(1/3))")
rule("BEYOND_DIRICHLET", ".*", Z, "titles: real zeros and Artin's conjecture for S5-extensions; cubic Artin representations")
rule("CONNES_AFTER_RH", ".*", SP, "harmonic measures, Hankel concentration thresholds, cutoffs for newforms")
rule("ZETA_HEAT", ".*", Z, "multiple zeros, horizontal directions, finite arithmetic test below a height")
rule("ZETA_TWO", ".*", MP + " " + Z, "title: Riemann hypotheses for schemes and motives")
rule("ZETA_NEXT", ".*", Z + " " + CM + " " + MP, "title: class numbers from zero exclusion, Lambda-schemes, non-CM gate")
rule("TRACE_DET", ".*", SP, "title: the zero-based operator, determinants of the supplied RH arguments")
rule("MOONSHINE_AFTER_ALPOGE", ".*", MM + " " + Z, "title: CM Hecke L-functions after Alpoge; umbral shadows")
rule("MOONSHINE_ATLAS", ".*", MM, "the moonshine atlas")
rule("LAMBENCY6_PASS", ".*", MM, "lambency 6")
rule("hexagon-2611.00996", ".*", Z, "title: a finite arithmetic test for simplicity of the Riemann zeros")
rule("hexagon-2611.00789", ".*", Z + " " + MP, "title: Deligne's bound for Frobenius eigenvalues after Alpoge")
rule("hexagon-2611.01018", ".*", BC + " " + Z, "title: Hilbert's Nullstellensatz is in AM from a zero-free half-plane")
rule("DP_MULT", ".*", PC, "title: integral invariant derivatives at every formal height")
rule("hexagon-2611.00938", ".*", PC, "title: invariant derivatives on formal groups of every height (Katz)")
rule("THETA3", ".*", CM, "title: theta kernels, definite periods and integral models")
rule("HECKE_DIV", ".*", HC, "titles: bounded division on Hecke orbits; Weil classes on sixfolds and eightfolds")
rule("DEG_L", ".*", HC, "title: degrees, theta norms and semiregularity in the 032 construction")
rule("BR_PENCIL", ".*", ALC, "pencils: residual minima, F-23 over algebraically closed fields, DPS certificates")
rule("CX_GRH", ".*", AL + " " + BC, "title: what Dirichlet GRH and ETH change in computational ...")
rule("GRH_ALGORITHMS", ".*", AL, "title: deterministic finite-field constructions after Alpoge, Bach, ...")
rule("NIGHT_AFTER_ALPOGE", "schemes-and-moduli-workbench/", CM, "title: effective Galois orbits of CM abelian varieties")
rule("NIGHT_AFTER_ALPOGE", "k-theory-and-galois-groups-workbench/", KI + " " + AN,
     "title: Ihara's kernel question under Vandiver's and Greenberg's conjectures")
rule("NIGHT_AFTER_ALPOGE", ".*", Z, "the zeta and L-functions workbench: the theta chain")
for r in ("HODGE_DIVISION HODGE_DIVISION_A HODGE_EFFECTIVE HODGE_FINISH HODGE_BOUNDED_CYCLES HODGE_SIGN SIGN_NEXT GHOSTS "
          "C44_POS JAC1964 hexagon-2611.01067").split():
    rule(r, ".*", HC, "Hodge conjecture, Weil classes, Mumford's classes, the 1964 programme, Jacobians")
for r in ("RESEARCH_SA15 POLISH_CRISTAUX RESEARCH_SA08 RESEARCH_SA08_C3_D031").split():
    rule(r, ".*", PC, "inertia characters, Frobenius ranks, good reduction, PD triples and their automorphisms")
for r in ("RESEARCH_SA12 RESEARCH_SA14_SA19 hexagon-2611.00936 hexagon-2611.01072").split():
    rule(r, ".*", PF, "cohomological dimension, Picard group schemes, fundamental groups, Kodaira vanishing")
rule("map-geometry-20261124", ".*", AG, "the geometry map")
rule("POLISH_ALGEBRAIC_GEOMETRY", "paper_04/", ALG, "title: Cohen lifting for Grothendieck's adic algebras")
rule("POLISH_ALGEBRAIC_GEOMETRY", "paper_05/", HC, "title: Grothendieck's Albanese equivalence and his conjectures on cycles")
rule("POLISH_ALGEBRAIC_GEOMETRY", "papers_5_6/", MP, "title: Grothendieck's finite-field gerbe and Milne's protorus")
rule("POLISH_ALGEBRAIC_GEOMETRY", ".*", PF, "titles: Picard schemes, very ample surfaces; representability criterion")
rule("RESEARCH_SA05", ".*", MP, "the finite-field gerbe, absolute cohomology, tautological classes, the Serre torus")
rule("RESEARCH_SA06", ".*", HC + " " + MP, "the Deuring element, cycles and Lefschetz maps, Frobenius, real Weil, Albanese")
rule("RESEARCH_SA07", ".*", MP, "elliptic Hodge splitting, CM algebraicity and the period field")
rule("POLISH_TOPOLOGY_PERIODS", "02_additif", ALG + " " + MF, "title: collars and cones, Elliott's integer-valued polynomials")
rule("POLISH_TOPOLOGY_PERIODS", "03_periods", MP, "title: Grothendieck's strong transcendence conjecture")
rule("POLISH_TOPOLOGY_PERIODS", "06_divided_powers", ALG + " " + AN, "title: tensor divided-power categories, cellwise dessins")
rule("POLISH_TOPOLOGY_PERIODS", ".*", MF, "titles: conformal surgery, relative-position surface, maquettes, gluing tubes")
rule("SPLIT_ZERO_AFTER_FGJM", "paper4/", BC + " " + ALG, "title: the P = NP? edge-circuit conjecture, zero-adjoined rings")
rule("SPLIT_ZERO_AFTER_FGJM", "paper5/", GCT + " " + ALG, "title: lifts of Mulmuley's rank-three algebra after Forsberg")
rule("SPLIT_ZERO_AFTER_FGJM", "paper2/", ALG + " " + MP, "title: quotient counts and sign-Tate zeta functions")
rule("SPLIT_ZERO_AFTER_FGJM", "paper3/", SP + " " + ALG, "title: boundary K-theory of semilocal adele spaces after Connes-Consani")
rule("SPLIT_ZERO_AFTER_FGJM", ".*", ALG, "title: projective semimodules over inverse semirings")
rule("NIGHT_GROTHENDIECK_QUESTIONS", "A15_finite_fields", HC + " " + MP,
     "title: Thakur's descent bound and the finite-field realization question")
rule("NIGHT_GROTHENDIECK_QUESTIONS", ".*", ALG, "titles: truncated polynomial thickenings (cote 133); tori in apposition")
rule("RESEARCH_SA17", "sections/B", PC, "divided powers, ordinary crystals and admissibility")
rule("RESEARCH_SA17", "sections/D", AG, "the pencil, the fixed part and the rank")
rule("RESEARCH_SA17", ".*", ALG, "flat closure (cote 127), fpqc descent, representations of symmetric groups")
rule("RESEARCH_SA20", "lie_theory/", ALG, "Coxeter normalizers in Weyl groups, canonical partitions")
rule("RESEARCH_SA20", "singularities_duality/", PF, "cote 125: projective and punctured local duality")
rule("RESEARCH_SA20", "part_A6", HO, "gluing, resolution and the information in groupoids")
rule("RESEARCH_SA20", "part_E", AN, "hexagrams, icosahedra and the square twist")
rule("RESEARCH_SA20", "tensor_and_finite/", ALG, "the algebra written on 155/002, divided-power analyser, birings")
rule("RESEARCH_SA20", ".*", MF, "the Esquisse's tame topology: collars, tubes, filtrations, foliation, PL comparison")
rule("RESEARCH_SA21", "supports|bmodels", ALG + " " + MF, "supports and the orthomodular law; finite figures, event structures")
rule("RESEARCH_SA21", ".*", MF, "axiom systems, oriented maquettes and regular cell structures")
rule("RESEARCH_SA22", "part_b", HC, "cote 66: numerical, homological and rational equivalence")
rule("RESEARCH_SA22", "part_c", ALG, "cote 68: exponentials and rearrangements")
rule("RESEARCH_SA22", ".*", AN, "A: the anabelian sheets, four points, Klein groups and the octahedron")
rule("RESEARCH_SA22_run2", "part_B", HC, "cote 66: algebraic cycles and the thesis subjects")
rule("RESEARCH_SA22_run2", "part_C|/C_", ALG, "cote 68: exponentials, module functors and convolution")
rule("RESEARCH_SA22_run2", ".*", AN, "A: what the section 6 maps can and cannot be; anabelian sheets")
rule("RESEARCH_SA23", "category_I", HO, "accessible categories and the relative classifying topos")
rule("RESEARCH_SA23", "category_J|category_L", PC, "crystalline realization; formal categories and de Rham complexes")
rule("RESEARCH_SA23", "geometry_H", SP, "trace and determinant in cote 1")
rule("RESEARCH_SA23", "geometry_", AG, "the finite-jet construction; the programme questions on 26/011")
rule("RESEARCH_SA23", ".*", ALG, "Cohen factorization, Koszul regularity, formal smoothness and Cohen lifts")
rule("ARCH_ALG", "cote136|cote15/136", HO + " " + PC, "cote 136: what 'egalise' can mean homotopically; PD totalization")
rule("ARCH_ALG", "cote15", MP, "cote 15: forward cycles and the mixed Tate cases")
rule("ARCH_ALG", "cote1348", HO, "cote 134-8: higher coproduct surjectivity")
rule("ARCH_ALG", ".*", AG, "cote 123: a companion to the letter of 22 October 1969")
rule("COUNTING_VARIETIES", ".*", CH, "explicit equations, bounded excess, heights as counting problems")
for r in "GCT_PLETH GCT_KRON GCT_OBS GCT_POS GCT_NSRH ALPOGE_GCT CUE_GCT hexagon-2611.01046".split():
    rule(r, ".*", GCT, "plethysm, Kronecker coefficients, positivity, occurrence obstructions, the GCT flip")
for r in "GCT_GINEQ VPVNP_HINGE VPVNP_WIRE_GEOMETRY".split():
    rule(r, ".*", ALC, "VP versus VNP; Grothendieck's inequality, rank and border rank")
rule("FLEET_HARD_LINKS", "papers/A/", ALC, "title: level spaces of the permanent at the all-ones matrix")
rule("FLEET_HARD_LINKS", ".*", BC, "titles: monotone circuits for C4-free graphs; a polynomial-space proof")
# NEG_NIGHT ('consequences, corrected transfers, and remaining gates'): its parts are ordered by checking state, its topics
# by id (primer PRIMER_NEG_NIGHT_20261123.md sections 1-4; the gates Q-MAIN01-12 by their headings); a pattern is searched in
# 'path#run_ids' (26 Nov 2026). The earlier single rule (BC, 'exact algorithms beyond CNF') read only Q-MAIN01's heading.
rule("NEG_NIGHT", "#.*NEG_NIGHT:NN-G", GCT, "section 4 of the primer: GCT (NN-G)")
rule("NEG_NIGHT", "#.*NEG_NIGHT:NN-S", ALG, "section 3: the split-zero framework, G(R)-semimodules (NN-S)")
rule("NEG_NIGHT", "#.*NEG_NIGHT:NN-C", BC, "section 2: counting and parity of #SAT in geometric objects (NN-C)")
rule("NEG_NIGHT", "#.*NEG_NIGHT:NN-A|paper_parts/analytic", Z, "section 1: zeros under the backward heat flow, simplicity "
     "(NN-A, the analytic part)")
rule("NEG_NIGHT", "#.*NEG_NIGHT:Q-MAIN(09|10)", Z, "gates: zero-motion labels; negative-time collisions")
rule("NEG_NIGHT", "#.*NEG_NIGHT:Q-MAIN08", MP, "gate: purity with split coefficients, the missing finite Weil object")
rule("NEG_NIGHT", "#.*NEG_NIGHT:Q-MAIN04", ALC, "gate: Boolean/algebraic transfers and border complexity")
rule("NEG_NIGHT", "#.*NEG_NIGHT:Q-MAIN07", AL, "gate: cryptography and number-theoretic algorithms")
rule("NEG_NIGHT", "#.*NEG_NIGHT:Q-MAIN11", GCT + " " + Z, "gate: total positivity, characters, flag geometry and the "
     "retained analytic interfaces")
rule("NEG_NIGHT", ".*", BC, "the other gates (Q-MAIN01-03, 05, 06, 12: exact algorithms, PIT, isolation, proof complexity, "
     "circuits) and the rest")
rule("THETA_CIRCUIT_SIZE", ".*", BC, "gate counts for theta graphs")
rule("map-complexity-20261124", ".*", CX, "the complexity map")
for r in "RESEARCH_SA11 T1 hexagon-2611.01043".split():
    rule(r, ".*", MF, "pseudoline arrangements; L2-Betti numbers of aspherical manifolds")
rule("hexagon-2611.00987", ".*", AL, "board row H29: what Alpoge's GRH makes unconditional in algorithms")
for r in "hexagon-2611.00993 hexagon-2611.00937".split():
    rule(r, ".*", ALG, "the inverse semiring R_0; integer-valued polynomials (Elliott)")
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("run\tpath\tareas\tread_from\trecorded_by\tdate\n")
    for run, path, areas, why in R:
        f.write("\t".join([run, path, areas, why, BY, D]) + "\n")
print("rules", len(R), "runs", len({r[0] for r in R}))
