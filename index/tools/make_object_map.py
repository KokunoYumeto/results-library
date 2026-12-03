"""usage: python -I -B make_object_map.py
Writes results_index/OBJECT_MAP.tsv: the objects of the index with the TeX patterns that name them in a statement (main's
reading, 26 Nov 2026). mech_index.py tags each statement with the objects whose pattern matches the first 2,500
characters of its text (TeX comments removed, and the sentences that begin 'No new' or say 'not newly': ALP_MACHINE's
statements of what a result does not claim): long statements (whole sections, as in ALP_MACHINE) end with remarks and
references that mention objects in passing or in the negative. staging/main_objects puts the new objects into
OBJECTS.tsv; the objects already there (the first block below) keep their rows and get patterns here.
Columns: oid, name, also_written_as (notations, ' ; '), pattern (a Python regex, applied case-insensitively unless it
begins with the marker (?-i), which is removed before compiling), defined_at (a standard reference), recorded_by, date.
Patterns are conservative and were tested on the statement texts (scratchpad test_objects.py, samples read)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")
OUT = "~/Documents/results_index/OBJECT_MAP.tsv"
BY = "Claude Opus 5.5 at effort max, agent main session 329fb1e6"
D = "2026-11-26"
R = []


def obj(oid, name, also, pattern, defined):
    R.append(("O:" + oid, name, also, pattern, defined))


# the objects already in OBJECTS.tsv (names as there; patterns added)
obj("l2-betti-numbers", "L2-Betti numbers", "", r"l\^?\{?\(?2\)?\}?-betti|\\bt\{", "")
obj("aspherical-poincare-complex", "finite aspherical Poincare complex", "", r"aspherical (?:integral )?(?:poincar|pd)", "")
obj("closed-aspherical-manifold", "closed aspherical manifold", "", r"closed (?:connected )?(?:topological )?aspherical", "")
obj("pd-group", "Poincare duality group", "", r"poincar(?:e|\\'e|é) duality group|\bpd\(?n\)? group|\bpd_\{?n\}? group", "")
obj("leech-lattice", "Leech lattice", "", r"leech", "")
obj("niemeier-lattices", "Niemeier lattices", "", r"niemeier", "")
obj("umbral-moonshine", "umbral moonshine and its shadows", "", r"umbral|lambency", "")
obj("lambency-6", "umbral moonshine at lambency 6", "", r"lambency[- ]?(?:6|six)|a_?\{?5\}?\^\{?4\}?\s*d_?\{?4", "")
obj("gl2-f3", "GL2(F3)", "", r"gl_?\{?2\}?\s*\(\s*\\mathbb\s*\{?\s*f\s*\}?_\{?3|gl\(2,\s*3\)|gl_?2\(f_?3\)", "")
obj("q-omega", "the field Q(sqrt -3) = Q(omega)", "",
    r"\\mathbb\s*\{?\s*q\s*\}?\s*\(\s*\\omega\s*\)|\bq\(\\omega\)|\\sqrt\s*\{\s*-\s*3\s*\}|sqrt\(-3\)", "")
obj("eisenstein-integers", "the Eisenstein integers Z[omega]", "",
    r"\\mathbb\s*\{?\s*z\s*\}?\s*\[\s*\\omega\s*\]|\bz\[\\omega\]|eisenstein integer", "")
obj("ec-36a1", "the elliptic curve 36a1", "", r"\b36a1\b|y\^2\s*=\s*x\^3\s*\+\s*1(?![0-9])", "")
obj("ec-27a", "the elliptic curve 27a", "", r"\b27a\d?\b|y\^2\s*=\s*x\^3\s*\+\s*16(?![0-9])", "")
obj("hecke-chars-psi36-psi27", "the CM Hecke characters psi36, psi27 of Q(sqrt -3) and their common cube Psi", "",
    r"\\psi_\{?3?6\}?\b|\\psi_\{?27\}?|psi_?36|psi_?27", "")
obj("epstein-zeta", "Epstein zeta function of a lattice", "", r"epstein", "")
obj("co0", "the Conway group Co0", "", r"(?-i)\bCo_?\{?0\}?\b|Conway group|\\mathrm\{Co\}_\{?0", "")
obj("m24", "the Mathieu group M24", "", r"(?-i)\bM_\{?24\}?(?![0-9,])|Mathieu group M_?\{?24", "")
obj("m11", "the Mathieu group M11", "", r"(?-i)\.M_\{?11\}?(?![0-9,])|Mathieu group M_?\{?11|\bM_\{?11\}?\s*(?:\\cong|acts|action)", "")
obj("weil-distribution", "Weil's explicit-formula distribution", "",
    r"weil(?:'s)? (?:distribution|positivity|criterion|explicit formula)|explicit formula", "")
obj("prolate-cutoff", "prolate (cutoff) projections and their trace defects", "", r"prolate|cutoff trace|\bsonin\b", "")
obj("dirichlet-l-functions", "Dirichlet L-functions", "",
    r"dirichlet (?:l-|character)|dirichlet\s+\$?l\$?[- ]function", "")
obj("holomorphic-newforms", "primitive holomorphic newforms", "", r"holomorphic (?:primitive )?newform|primitive (?:holomorphic )?newform", "")
# new objects: number theory
obj("riemann-zeta", "the Riemann zeta function", "zeta(s) ; zeta_Q ; the Riemann zeta function",
    r"riemann zeta|(?<![a-z_{])\\zeta\s*\(\s*(?:s|1\s*-\s*s|1/2|\\tfrac12|\\frac\{1\}\{2\}|\\sigma|2|\\rho)\s*\)"
    r"|\\zeta_\{?\\mathbb\s*\{?\s*q\s*\}?\}?\s*\(", "known: Riemann 1859; Titchmarsh, The Theory of the Riemann Zeta-Function")
obj("dedekind-zeta", "Dedekind zeta functions", "zeta_K(s) ; zeta_F ; Dedekind zeta",
    r"dedekind zeta|dedekind \$?\\zeta|\\zeta_\{?[kflehm]\}?\s*\(\s*s", "known: Neukirch, Algebraic Number Theory, VII.5")
obj("hecke-characters", "Hecke characters and their L-functions", "Grossencharacters ; Hecke L-functions",
    r"hecke (?:l-|character|charakter)|gr(?:o|\\\"o|ö)ssencharacter", "known: Neukirch, Algebraic Number Theory, VII.6")
obj("artin-l-functions", "Artin representations and Artin L-functions", "L(s, rho) ; Artin L-functions ; Artin's conjecture",
    r"artin (?:l-|representation|conjecture|holomorphy)|artin's (?:conjecture|holomorphy)", "known: Neukirch, VII.10")
obj("grh", "the generalized Riemann hypothesis", "GRH ; RH for L-functions",
    r"(?-i)\bGRH\b|[Gg]enerali[sz]ed [Rr]iemann [Hh]ypothesis", "known: the conjecture, e.g. Iwaniec-Kowalski, 5.7")
obj("siegel-zeros", "Siegel zeros (exceptional zeros)", "Siegel zero ; exceptional zero ; Landau-Siegel zero",
    r"siegel zero|landau-siegel", "known: Davenport, Multiplicative Number Theory, ch. 14")
obj("class-numbers", "class numbers and class groups of number fields", "h_K ; class number ; Brauer-Siegel",
    r"class number|brauer-siegel|ideal class|(?<!mapping )(?<!conjugacy )(?<!homotopy )class group",
    "known: Neukirch, Algebraic Number Theory, I.6")
obj("cm-abelian-varieties", "abelian varieties with complex multiplication", "CM abelian variety ; CM type ; complex multiplication",
    r"complex multiplication|\bcm (?:abelian|type|field|elliptic|point|curve|order|lift)|cm-type",
    "known: Shimura-Taniyama; Milne, Complex Multiplication (notes)")
obj("theta-lifts", "theta functions, theta series and theta lifts", "theta lift ; theta correspondence ; theta series ; Weil representation",
    r"theta (?:lift|correspondence|series|kernel|function)|weil representation|siegel-weil",
    "known: Kudla, Notes on the local theta correspondence")
obj("modular-forms", "modular forms and newforms", "newform ; cusp form ; modular form",
    r"modular form|newform|cusp form|eigenform", "known: Diamond-Shurman, A First Course in Modular Forms")
obj("elliptic-curves", "elliptic curves", "E ; y^2 = x^3 + ax + b", r"elliptic curve",
    "known: Silverman, The Arithmetic of Elliptic Curves")
obj("j-1728", "the j-invariant 1728 (the square lattice, CM by Z[i])", "j = 1728 ; Z[i] ; y^2 = x^3 - x ; the square lattice",
    r"(?<![0-9])1728(?![0-9])|\\mathbb\s*\{?\s*z\s*\}?\s*\[\s*i\s*\]|y\^2\s*=\s*x\^3\s*-\s*x(?![0-9^])",
    "known: Silverman, The Arithmetic of Elliptic Curves, III.10")
obj("fermat-curves", "Fermat curves", "x^n + y^n = z^n ; F_n ; Fermat quotients",
    r"fermat (?:curve|quotient|equation|cubic|quartic|quintic|surface|tower)|x\^\{?n\}?\s*\+\s*y\^\{?n\}?",
    "known: Gross-Rohrlich 1978")
obj("cyclotomic-fields", "cyclotomic fields and Vandiver's conjecture", "Q(zeta_p) ; Vandiver ; Kummer-Vandiver",
    r"cyclotomic (?:field|unit|character|extension)|vandiver|\(\s*\\zeta_\{?[pnm]", "known: Washington, Introduction to Cyclotomic Fields")
obj("k-groups-integers", "algebraic K-groups and K-theory of rings", "K_n(Z) ; K_{4k}(Z) ; K-theory",
    r"(?<![a-z])k-(?:group|theory)|k_\{?\d+k?\}?\(\s*\\mathbb\s*\{?\s*z", "known: Weibel, The K-book")
obj("selmer", "Selmer groups and Selmer sections", "Selmer group ; Sel ; Selmer section", r"selmer",
    "known: Silverman, The Arithmetic of Elliptic Curves, X.4")
obj("hilbert-symbols", "Hilbert symbols", "(a, b)_v ; Hilbert symbol", r"hilbert symbol",
    "known: Serre, A Course in Arithmetic, III")
# anabelian
obj("gt-hat", "the profinite Grothendieck-Teichmuller group", "GT-hat ; \\widehat{GT} ; GT_0 ; Drinfeld's GT",
    r"\\widehat\s*\{\s*(?:\\mathrm\{|\\operatorname\{)?gt|gt-hat|grothendieck-+teichm|\bgt_0|\\gt\b",
    "known: Drinfeld 1990; Ihara 1990")
obj("absolute-galois-q", "the absolute Galois group of Q", "G_Q ; Gal(Q-bar/Q)",
    r"absolute galois group|g_\{?\s*\\(?:mathbb|mathbf|bm)\s*\{?\s*q\s*\}?(?![a-z])"
    r"|gal\}?\s*\(\s*\\(?:bar|overline)\s*\{?\s*\\(?:mathbb|mathbf)\s*\{?\s*q", "known: Neukirch-Schmidt-Wingberg")
obj("section-conjecture", "Grothendieck's section conjecture and sections of fundamental groups",
    "sections of pi_1 ; section conjecture ; cuspidal section",
    r"section conjecture|sections? of (?:the )?(?:fundamental|arithmetic fundamental|\\pi_1)|cuspidal section|selmer section",
    "known: Grothendieck, letter to Faltings, 27 June 1983")
obj("p1-minus-three-points", "the projective line minus three points (the tripod)", "P^1 - {0,1,infty} ; the tripod ; M_{0,4}",
    r"tripod|\\\{\s*0\s*,\s*1\s*,\s*\\infty\s*\\\}|minus three points|m_\{?0\s*,\s*4\}?", "known: Ihara 1986; Deligne 1989")
obj("moduli-curves", "moduli of curves and mapping class groups", "M_{g,n} ; mapping class group ; Teichmuller tower",
    r"m_\{?g\s*,\s*n\}?|\\mathcal\s*\{?\s*m\s*\}?_\{?g|mapping class group|teichm(?:u|\\\"u|ü)ller (?:tower|group|modular)",
    "known: Grothendieck, Esquisse d'un programme (1984)")
obj("fundamental-groups", "fundamental groups (etale, profinite, topological)", "pi_1 ; pi_1^et ; profinite fundamental group",
    r"fundamental group|\\pi_1", "known: SGA 1, Expose V")
obj("dessins", "dessins d'enfants and Belyi maps", "dessin ; Belyi map", r"dessin|belyi",
    "known: Grothendieck, Esquisse d'un programme")
obj("topoi", "topoi and multi-Galois topoi", "topos ; classifying topos ; Galois topos", r"topos|topoi",
    "known: SGA 4, Expose IV")
# algebraic geometry
obj("abelian-varieties", "abelian varieties, Jacobians and Prym varieties", "A ; Jacobians ; Prym varieties",
    r"abelian (?:variet|surface|threefold|fourfold|fivefold|sixfold|eightfold|scheme)|jacobians\b|jacobian (?:variet|of)|prym",
    "known: Mumford, Abelian Varieties")
obj("hodge-classes", "Hodge classes, Hodge structures and the Hodge conjecture",
    "Hodge class ; Hodge cycle ; Weil class ; Mumford's classes ; Hodge structure",
    r"hodge (?:class|cycle|conjecture|structure|locus)|weil (?:class|type)|mumford's (?:exceptional )?class",
    "known: Deligne, The Hodge conjecture (Clay problem description)")
obj("algebraic-cycles", "algebraic cycles and their equivalences", "Chow groups ; numerical equivalence ; homological equivalence",
    r"algebraic cycle|chow group|(?:numerical|homological|rational|algebraic) equivalence|cycle class",
    "known: Fulton, Intersection Theory")
obj("standard-conjectures", "Grothendieck's standard conjectures", "conjecture C ; conjecture D ; conjecture I ; Lefschetz standard",
    r"standard conjecture|lefschetz standard|hodge (?:index|standard)",
    "known: Grothendieck, Standard conjectures on algebraic cycles (1969)")
obj("k3-surfaces", "K3 surfaces", "K3", r"(?-i)\bK3[- ](?:surface|type|lattice|categor|crystal|structure)",
    "known: Huybrechts, Lectures on K3 Surfaces")
obj("picard-scheme", "Picard groups and Picard schemes", "Pic ; Pic^0 ; relative Picard functor ; \\Pic",
    r"picard|\\(?:mathrm|operatorname)\{pic\}|\\pic(?![a-z])", "known: FGA, Expose 236; Kleiman, The Picard scheme")
# 26 Nov 2026, from session 672ae3a0's measurement on the ledger: 111 statements write \Pic without the word Picard, 82 say
# p-divisible or BT without the word Barsotti, 99 use only section-conjecture or GT notation without 'anabelian'
obj("p-divisible-groups", "p-divisible (Barsotti-Tate) groups", "Barsotti-Tate group ; BT_n ; G[p^infty] ; p-divisible group",
    r"p-divisible|barsotti|\bbt_\{?\d|\\mathrm\{bt\}|\[\s*p\s*\^\s*\{?\s*\\infty\s*\}?\s*\]",
    "known: Tate, p-divisible groups (1967); Messing, LNM 264")
obj("anabelian-geometry", "anabelian geometry: anabelian curves and Grothendieck's anabelian conjectures",
    "anabelian ; anabelian curve ; Grothendieck's anabelian conjectures", r"anabelian",
    "known: Grothendieck, letter to Faltings (1983); Nakamura-Tamagawa-Mochizuki, The Grothendieck conjecture")
obj("albanese", "Albanese varieties", "Alb ; Albanese map", r"albanese", "known: Serre, Seminaire Chevalley 1958-59")
obj("crystalline-cohomology", "crystalline cohomology and crystals", "H_cris ; crystals ; Dieudonne modules",
    r"crystal|\\mathrm\{cris\}|dieudonn", "known: Berthelot, Cohomologie cristalline (LNM 407)")
obj("divided-powers", "divided powers", "PD structure ; gamma_n ; divided-power envelope",
    r"divided[- ]power|\bpd[- ](?:structure|envelope|triple|algebra|morphism)",
    "known: Berthelot-Ogus, Notes on Crystalline Cohomology, 3")
obj("formal-groups", "formal groups and their heights", "formal group ; height ; Artin-Mazur",
    r"formal group|artin-mazur|formal height", "known: Hazewinkel, Formal Groups and Applications")
obj("motives", "motives and motivic Galois groups", "motive ; motivic Galois group ; motivic gerbe", r"motive|motivic",
    "known: Andre, Une introduction aux motifs")
obj("periods", "periods and transcendence", "period ; transcendence degree", r"\bperiods?\b|transcenden",
    "known: Kontsevich-Zagier, Periods (2001)")
obj("finite-fields", "finite fields and varieties over them", "F_q ; F_p", r"finite field|\\mathbb\s*\{?\s*f\s*\}?_\{?[pq]\b",
    "known: Lidl-Niederreiter, Finite Fields")
obj("lambda-rings", "lambda-rings and Grothendieck's lambda-operations", "lambda-ring ; lambda-operations ; Adams operations",
    r"\\lambda-ring|lambda-ring|\\lambda-operation|lambda-operation|adams operation", "known: SGA 6, Expose V")
obj("etale-cohomology", "etale and l-adic cohomology", "H_et ; l-adic cohomology ; cohomological dimension",
    r"(?:etale|\\'etale|étale|l-adic|\\ell-adic) cohomolog|cohomological dimension", "known: SGA 4; Milne, Etale Cohomology")
obj("monodromy", "monodromy", "monodromy group ; monodromy representation", r"monodrom",
    "known: Deligne, Equations differentielles a points singuliers reguliers")
# topology and geometry
obj("s6", "the six-sphere S^6", "S^6 ; six-sphere ; 6-sphere",
    r"(?-i)S\^\{?6\}?(?![0-9])|six-sphere|6-sphere|\\mathbb\{S\}\^\{?6", "known: Hopf's question; Borel-Serre 1953")
obj("complex-structures", "complex and almost complex structures", "integrable complex structure ; almost complex structure",
    r"complex structure", "known: Kodaira, Complex Manifolds and Deformation of Complex Structures")
obj("homotopy-spheres", "homotopy spheres and exotic spheres", "Theta_7 ; exotic sphere ; homotopy seven-sphere",
    r"homotopy (?:\d+-|seven-|six-)?spheres?|exotic sphere|\\theta_\{?7", "known: Kervaire-Milnor 1963")
# homotopy and categories
obj("derivators", "derivators (Grothendieck's derivateurs)", "derivator ; derivateur",
    r"derivat(?:or|eur)|d\\'erivateur|dérivateur", "known: Grothendieck, Les Derivateurs (1990)")
obj("localizers", "fundamental and basic localizers, test categories", "localizer ; localisateur fondamental ; test category",
    r"locali[sz]er|localisateur|test categor", "known: Maltsiniotis, La theorie de l'homotopie de Grothendieck (Asterisque 301)")
obj("asphericity", "asphericity and total asphericity", "aspherical functor ; totally aspherical ; W-aspherical",
    r"aspherical (?:categor|functor|presheaf|object|morphism)|asphericit", "known: Maltsiniotis, Asterisque 301")
obj("finite-monoids", "finite monoids and finite categories", "finite monoid ; finite category ; classifying space BM",
    r"finite (?:monoid|categor)|classifying space", "known: McDuff 1979, On the classifying spaces of discrete monoids")
obj("model-categories", "model categories and homotopy theories", "model category ; Quillen ; infinity-category",
    r"model categor|quillen (?:equivalence|adjunction)|\\infty-categor|infinity-categor", "known: Hovey, Model Categories")
# complexity
obj("permanent", "the permanent and the determinant", "per_n ; det_n ; permanent versus determinant",
    r"\bthe permanent\b|permanent (?:of|polynomial|versus|vs)|permanents\b|\\(?:mathrm|operatorname)\{per\}|\bper_\{?n\b"
    r"|permanental|immanant", "known: Valiant 1979")
obj("vp-vnp", "the classes VP and VNP", "VP ; VNP ; Valiant's conjecture", r"(?-i)\bVN?P\b|[Vv]aliant's conjecture",
    "known: Burgisser, Completeness and Reduction in Algebraic Complexity Theory")
obj("p-np", "P versus NP and related classes", "P ; NP ; ETH",
    r"(?-i)\bP\s*(?:=|\\neq|\\ne|vs\.?|versus)\s*NP\b|\bNP-(?:hard|complete)|\bETH\b", "known: Arora-Barak, Computational Complexity")
obj("plethysm", "plethysm coefficients", "s_lambda[s_mu] ; plethysm", r"plethysm",
    "known: Macdonald, Symmetric Functions and Hall Polynomials, I.8")
obj("kronecker-coefficients", "Kronecker coefficients", "g_{lambda,mu,nu} ; Kronecker coefficient", r"kronecker coefficient",
    "known: Burgisser-Ikenmeyer 2011")
obj("tensor-rank", "tensor rank, border rank and Grothendieck's inequality", "rank ; border rank ; Grothendieck's inequality",
    r"border rank|tensor rank|grothendieck's inequality|grothendieck constant", "known: Landsberg, Tensors: Geometry and Applications")
# 26 Nov 2026: the notions the VP/VNP runs (VPVNP_HINGE, VPVNP_WIRE_GEOMETRY) work in, from the VP != VNP manuscripts of
# 23 Nov 2026 (algebraic complexity had an object on 12% of its results without them)
obj("prices", "prices: metrics of the spectral points of tensors", "price ; price over k ; nonprice ; spectral point ; upper functional",
    r"\bis a price\b|\bprices? over\b|\bnon-?prices?\b|price (?:metric|space|geometry|obstruction)|finite price|spectral point"
    r"|upper functional",
    "outside: Anthropic, VP != VNP over every field (github.com/anthropics/formal-math, vp-vnp/paper.pdf, 23 Nov 2026), "
    "Definition A.4 (p. 20); spectral points, Definition A.1 (p. 19)")
obj("strict-shortenings", "strict shortenings of tensors", "strict shortening ; shortening",
    r"strict shortening", "outside: OpenAI, VP and VNP are different (github.com/openai/math, 23 Nov 2026), Definition 2.1; "
    "Anthropic, VP != VNP over every field, Definition 2.1")
obj("crossing-tensors", "crossing tensors C_r", "C_r ; crossing tensor", r"crossing tensor",
    "outside: OpenAI, VP and VNP are different (github.com/openai/math, 23 Nov 2026)")
obj("circuits", "Boolean and arithmetic circuits", "circuit size ; formula ; monotone circuit",
    r"(?:boolean|arithmetic|algebraic|monotone|border|edge|depth|threshold|polynomial-size|log-depth|acyclic|abp)[- ]?circuits?"
    r"|circuit (?:size|complexity|lower bound|depth|class|famil|for)|gate count", "known: Jukna, Boolean Function Complexity")
# 26 Nov 2026, second batch: the areas the first batch covered least (algebra 10%, manifolds 11%, algebraic complexity 9%,
# GCT 29%, homotopy 35%, crystalline 34% of their entries had an object)
obj("integer-valued-polynomials", "integer-valued polynomials Int(R)", "Int(R) ; integer-valued polynomial ; Elliott's conjectures",
    r"(?-i)(?:\bInt|\\mathrm\{Int\}|\\operatorname\{Int\})\s*\(\s*(?:R|D|A|O|V|\\mathbb\s*\{?\s*Z|\\mathcal\s*\{?\s*O)\b"
    r"|[Ii]nteger-valued polynomial", "known: Cahen-Chabert, Integer-Valued Polynomials (1997)")
obj("semirings", "semirings and semimodules", "semiring ; semimodule ; inverse semiring", r"semiring|semimodule|semifield",
    "known: Golan, Semirings and their Applications")
obj("cohen-rings", "Cohen rings, complete local rings and formal smoothness", "Cohen ring ; Cohen structure theorem ; formally smooth",
    r"cohen (?:ring|algebra|lift|factori[sz]ation|structure)|formally smooth|formal smoothness", "known: EGA 0_IV, 19.8")
obj("symmetric-group-representations", "representations of symmetric groups", "S_n ; Specht modules ; Young tableaux",
    r"symmetric group|specht|young (?:diagram|tableau)", "known: James-Kerber, The Representation Theory of the Symmetric Group")
obj("lie-theory", "Lie algebras, Weyl groups and reductive groups", "Weyl group ; Coxeter group ; root system ; reductive group",
    r"weyl group|coxeter|root system|lie algebra|reductive group|semisimple group", "known: Bourbaki, Groupes et algebres de Lie")
obj("henselian-rings", "henselian rings and henselizations", "henselian ; henselization", r"henseli(?:an|[sz]ation)",
    "known: EGA IV, 18.5-18.6; Raynaud, Anneaux locaux henseliens")
obj("valuations", "valuation rings and valued fields", "valuation ring ; valuation domain ; valued field",
    r"valuation (?:ring|domain)|valued field", "known: Bourbaki, Algebre commutative VI")
obj("descent", "flatness and descent", "faithfully flat ; fpqc ; fppf ; descent datum",
    r"faithfully flat|\bfpqc\b|\bfppf\b|flat descent|descent datum|effective descent", "known: SGA 1, Expose VIII")
obj("group-schemes", "group schemes and algebraic groups", "group scheme ; affine group scheme ; algebraic group",
    r"group scheme|algebraic group", "known: SGA 3; Demazure-Gabriel, Groupes algebriques")
obj("grothendieck-groups", "Grothendieck groups and representation rings", "K_0 ; representation ring ; Burnside ring",
    r"representation ring|burnside ring|grothendieck (?:group|ring)", "known: SGA 6, Expose 0")
obj("witt-vectors", "Witt vectors", "W(k) ; W_n(k) ; Witt vectors",
    r"(?-i)[Ww]itt vector|\bW\(k\)|\bW_\{?n\}?\(k\)|\bW\(\\(?:overline|bar)", "known: Serre, Local Fields, II.6")
obj("inertia-ramification", "inertia groups and ramification", "inertia group ; tame and wild inertia ; ramification groups",
    r"inertia (?:group|character|subgroup|index)|tame inertia|wild inertia|ramification (?:group|filtration|break)",
    "known: Serre, Local Fields, IV")
obj("surgery", "surgery, plumbing and handlebodies", "surgery ; plumbing ; handle", r"surgery|plumbing|handlebod",
    "known: Wall, Surgery on Compact Manifolds")
obj("tubes-collars", "tubular neighbourhoods, tubes and collars", "tube ; collar ; tubular neighbourhood",
    r"tubular neighbo|\bcollars?\b|\btubes?\b", "known: Grothendieck, Esquisse d'un programme, 5-6 (tame topology)")
obj("pseudoline-arrangements", "pseudoline arrangements and oriented matroids", "pseudoline ; oriented matroid ; arrangement",
    r"pseudoline|oriented matroid|arrangement of (?:lines|hyperplanes|pseudolines)", "known: Bjorner et al., Oriented Matroids")
obj("cell-complexes-posets", "posets, cell complexes and maquettes", "poset ; regular cell complex ; CW complex ; maquette",
    r"\bposets?\b|cell complex|cw complex|simplicial complex|maquette", "known: Bjorner, Topological methods (Handbook of Combinatorics)")
obj("pl-topology", "piecewise-linear topology and triangulations", "PL ; triangulation",
    r"piecewise[- ]linear|\btriangulations?\b|(?-i:\bPL (?:manifold|structure|homeomorphi|map|topolog))",
    "known: Rourke-Sanderson, Introduction to Piecewise-Linear Topology")
obj("orbit-closures", "orbit closures and representation-theoretic obstructions", "orbit closure ; occurrence obstruction ; multiplicity obstruction",
    r"orbit closure|occurrence obstruction|multiplicity obstruction|representation-theoretic obstruction",
    "known: Mulmuley-Sohoni, GCT I (2001)")
obj("symmetric-functions", "symmetric functions, Schur functions and Littlewood-Richardson coefficients", "s_lambda ; Schur function ; LR coefficient",
    r"schur (?:function|polynomial|functor)|symmetric function|littlewood-richardson", "known: Macdonald, Symmetric Functions and Hall Polynomials")
obj("identity-testing", "polynomial identity testing and derandomization", "PIT ; derandomization", r"identity testing|(?-i:\bPIT\b)|derandomi[sz]",
    "known: Kabanets-Impagliazzo 2004")
obj("hilbert-series", "Hilbert series and Hilbert functions", "Hilbert series ; Hilbert function ; Hilbert polynomial",
    r"hilbert (?:series|function|polynomial)", "known: Bruns-Herzog, Cohen-Macaulay Rings, 4")
obj("invariant-theory", "invariant theory", "ring of invariants ; covariants", r"invariant ring|rings? of invariants|invariant theory",
    "known: Derksen-Kemper, Computational Invariant Theory")
obj("simplicial-sets", "simplicial sets and nerves", "simplicial set ; nerve", r"simplicial (?:set|object)|\bnerves?\b",
    "known: Goerss-Jardine, Simplicial Homotopy Theory")
obj("presheaves", "presheaves, sheaves on sites and Grothendieck topologies", "presheaf ; Grothendieck topology",
    r"presheaf|presheaves|grothendieck topolog", "known: SGA 4, Exposes I-II")
obj("colimits", "colimits and their exactness (filtered, sifted, totally aspherical)", "filtered colimit ; exact colimit ; sifted",
    r"(?:filtered|exact|sifted|homotopy) colimit|\bsifted\b", "known: SGA 4, Expose I; Lurie, Higher Topos Theory 5.5.8")
# spectral approaches
obj("connes-programme", "Connes's spectral approach: spectral triples, the adele class space, the arithmetic site",
    "spectral triple ; adele class space ; arithmetic site ; Connes-Consani",
    r"spectral triple|connes|adele class|arithmetic site|scaling site", "known: Connes, Trace formula in noncommutative geometry (1999)")
obj("trace-formulas", "trace formulas (Lefschetz, Selberg, Connes)", "trace formula ; Lefschetz trace formula",
    r"trace formula", "known: SGA 4 1/2, Rapport; Selberg 1956; Connes 1999")
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("oid\tname\talso_written_as\tpattern\tdefined_at\trecorded_by\tdate\n")
    for oid, name, also, pat, defined in R:
        f.write("\t".join([oid, name, also, pat, defined, BY, D]) + "\n")
print("objects", len(R))
