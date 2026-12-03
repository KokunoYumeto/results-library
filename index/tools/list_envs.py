"""List the labelled statement environments of TeX files with their line ranges (exact syntax only; a helper for
finding places, never for deciding what a result is). usage: python -I -B list_envs.py FILE.tex [...] [--all]
Prints, tab-separated: path:first-last  env  id  first words  src  mark  argid
  src: label (a \\label), arg (the run's id as the first argument), head (a heading that opens with the run's id), -
  mark: known / open when the statement's own status words say Known / Open (exact syntax), else empty.
  argid: the run's id in the first argument also when a \\label gives the id ([B.2.1; Proved]\\label{push:B21}).
--all also lists definitions, remarks and examples.
26 Nov 2026 (main 329fb1e6, Claude Opus 5.5 at effort max): a heading's place runs to the next heading of the same or a
higher level (it stopped at any heading, so '\\section{NN-G024: ...}' ended at its own '\\paragraph{Statement.}');
headings 'ID (Proved; title)' and 'ID and ID: title'; the src and mark columns."""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
DOCS = r"~/Documents"
MAIN = r"theorem|theoremx|proposition|lemma|corollary|conjecture|claim|maintheorem|thm|prop|lem|cor|conj|statement|result"
# \begin{statement}{A.1}{Proved}{title} (Longue Marche runs) and \begin{statement}[B.9 (Proved): title] (S6 runs):
# the run's own id is the first argument; it stands in for a \label.
ARGID = re.compile(r"^\s*(?:\{([^{}]{1,40})\}|\[\s*([A-Z][A-Za-z0-9]*\.[0-9][0-9A-Za-z.]*[a-z]?)\b"
                   # 26 Nov 2026: [KT-SMALL-ORDER-COMPONENT-REDUCTION], [JAC-P09], [C03: title], [R20] (KTOWER, JAC1964,
                   # GHOSTS): a hyphenated id with a digit or in capitals only, or letters followed by digits
                   # 26 Nov 2026: a dotted part too ([JAC-T4.1: title], JAC1964)
                   r"|\[\s*([A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*)+|[A-Z]{1,4}\d+[A-Za-z]?)(?=\s*[\];:,]|\s+\())"
                   # [\fid{F04}: title] (GCT_NSRH, 88 findings; the only id macro in the papers, 26 Nov 2026)
                   r"|\[\s*\\fid\{([A-Za-z][A-Za-z0-9.-]*)\}")


def argid_of(a):
    if not a:
        return ""
    if a.group(4):
        return a.group(4)
    if a.group(3):
        x = a.group(3)
        return x if (re.search(r"\d", x) or re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", x)) else ""
    return (a.group(1) or a.group(2) or "").strip()
# status words right after the id or as the optional argument: {A.1}{Known}, [B.9 (Open): ...], [Known: ...]
MARK_ARG = re.compile(r"^\s*(?:\{\s*(Known|Open)\b|\(\s*(Known|Open)\b)")
MARK_OPT = re.compile(r"^\s*\[\s*(Known|Open)\b")
EXTRA = r"|definition|defn|remark|example|question|problem"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
# environments the papers themselves declare with \newtheorem (exact syntax), and common custom names
NEWTH = re.compile(r"\\(?:newtheorem|declaretheorem)\*?\{([A-Za-z]+)\}")
declared = set()
for path in args:
    try:
        declared |= set(NEWTH.findall(open(path, encoding="utf-8", errors="replace").read()))
    except OSError:
        pass
declared -= {"definition", "defn", "remark", "example", "notation", "convention", "question", "problem", "exercise", "proof", "assumption", "hypothesis"}
# --examples (mech_index, 26 Nov 2026) also lists example environments, for the ones titled as refutations
envs = MAIN + "|finding|fact|observation|criterion|obstruction|principle" + ("|" + "|".join(sorted(declared)) if declared else "") + (EXTRA if "--all" in sys.argv else ("|example" if "--examples" in sys.argv else ""))
BEGIN = re.compile(r"\\begin\{(" + envs + r")\*?\}")
# headings and their levels; the end of the document and the bibliography close every heading
LEVEL = {"part": -1, "chapter": 0, "section": 1, "subsection": 2, "subsubsection": 3, "paragraph": 4, "subparagraph": 5}
HEADLINE = re.compile(r"\s*\\(part|chapter|section|subsection|subsubsection|paragraph|subparagraph)\*?[\[{]")
CLOSER = re.compile(r"\s*\\(?:end\{document\}|begin\{thebibliography\}|bibliography\{|printbibliography)")
HEAD = r"\s*\\(?:part|chapter|section|subsection|subsubsection|paragraph|subparagraph)\*?\{\s*"
ID_ = r"[A-Z][A-Za-z0-9]*(?:[-.][A-Za-z0-9]+)*"
S1 = re.compile(HEAD + "(" + ID_ + r")[.:]\s")                              # ID. Title / ID: Title
S2 = re.compile(HEAD + "(" + ID_ + r")\s+\(")                               # ID (Proved; title)
S3 = re.compile(HEAD + "(" + ID_ + r")\s+and\s+(" + ID_ + r")[.:]\s")       # ID and ID: Title
S5 = re.compile(HEAD + "(" + ID_ + r")\s+(?:---|--|—|–)\s")          # ID --- Title (26 Nov 2026)
# Theorem D.2.26 (Proved: ...), Finding F-SM-19 (...), Statement A.1.3 (Proved). (S6_04, ALPOGE_BRIDGES, GCT_KRON ...)
S4 = re.compile(HEAD + r"(Finding|Statement|Theorem|Proposition|Lemma|Corollary|Claim|Result|Counterexample|Conjecture|"
                r"Observation|Fact)\s+(" + ID_ + r")(?=[\s.:,;(}])")
WORD_ENV = {"Finding": "finding", "Statement": "statement", "Theorem": "theorem", "Proposition": "proposition",
            "Lemma": "lemma", "Corollary": "corollary", "Claim": "claim", "Result": "result",
            "Counterexample": "counterexample", "Conjecture": "conjecture", "Observation": "observation", "Fact": "fact"}
PROOF = re.compile(r"\s*\\begin\{proof\}")
OPEN = re.compile(r"\s*(?:Open|OPEN)\b")
KNOWN = re.compile(r"\s*(?:Known|KNOWN)\b")


def mark_of(m):
    return "" if not m else (m.group(1) or (m.group(2) if m.lastindex and m.lastindex >= 2 else "") or "").lower()


for path in args:
    rel = os.path.relpath(os.path.abspath(path), DOCS).replace("\\", "/")
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    envlabs = set()  # the labels inside statement environments (a heading with one of these ids is that statement)
    i = 0
    # 30 Nov 2026: a \begin or \end inside a TeX comment is no environment (EGA_PTBR_I_II_FINISH's assembly prefix explains
    # its macros in a comment, '% \begin{proposition}[2.1.3] starts with ...': taken for a statement running past the
    # file's end, which stopped rebuild 68); and an environment that never ends is skipped, not run to the end of the file
    def code(s):
        k = re.search(r"(?<!\\)%", s)
        return s[:k.start()] if k else s
    while i < len(lines):
        m = BEGIN.search(code(lines[i]))
        if m:
            env = m.group(1)
            end = re.compile(r"\\end\{" + env + r"\*?\}")
            j = i
            while j < len(lines) and not end.search(code(lines[j])):
                j += 1
            if j >= len(lines):
                i += 1
                continue
            body = " ".join(lines[i:j + 1])
            envlabs |= set(re.findall(r"\\label\{([^}]*)\}", body))
            lab = re.search(r"\\label\{([^}]*)\}", body)
            name, src, mark = (lab.group(1), "label", "") if lab else ("-", "-", "")
            after = lines[i][m.end():]
            a = ARGID.match(after)
            aid = argid_of(a)
            if name == "-" and aid:
                name, src = aid, "arg"
            if a and aid:
                mark = mark_of(MARK_ARG.match(after[a.end():]))
            if not mark:
                mark = mark_of(MARK_OPT.match(after))
            words = re.sub(r"\\begin\{[^}]*\}(\[[^\]]*\])?|\\label\{[^}]*\}", "", body)
            argid = aid
            if not (re.match(r"^[A-Za-z][A-Za-z0-9]*(?:[-.:][A-Za-z0-9]+)*$", argid) and
                    (re.search(r"\d", argid) or re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", argid))):
                argid = ""
            # 26 Nov 2026: further labels of the statement itself, on its \begin line and the label-only lines after it
            # (POLISH_CRISTAUX paper 2: \begin{theorem}[...]\label{thm:wild-primitive-recovery}\label{thm:all-index-upper},
            # its crosswalk names the second); labels later in the body (displayed equations) are not the statement's
            head_ = lines[i][m.end():]
            k_ = i + 1
            while k_ <= j and k_ < len(lines) and re.fullmatch(r"\s*(?:\\label\{[^}]*\}\s*)*", lines[k_]):
                head_ += " " + lines[k_]
                k_ += 1
            more = [x for x in re.findall(r"\\label\{([^}]*)\}", head_) if x != name]
            print("%s:%d-%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s" % (rel, i + 1, j + 1, env, name, " ".join(words.split())[:90], src,
                                                        mark, argid, ",".join(more)))
            i = j
        i += 1
    # statements written as a command, \statement{A.137}{Proved}{title} (LM4_SUCCESSOR, LM3_TEICHMULLER_TOWER; 26 Nov
    # 2026): the place runs to the next such command, section or subsection heading, or the end of the document
    CMD = re.compile(r"^\s*\\statement\{([^{}]{1,40})\}\{([^{}]{0,40})\}")
    STOP = re.compile(r"^\s*(?:\\statement\{|\\(?:part|chapter|section|subsection)\*?[\[{]|\\end\{document\}|"
                      r"\\begin\{thebibliography\}|\\bibliography\{|\\printbibliography)")
    for k, ln_ in enumerate(lines):
        cm = CMD.match(ln_)
        if not cm:
            continue
        j = k + 1
        while j < len(lines) and not STOP.match(lines[j]):
            j += 1
        while j - 1 > k and not lines[j - 1].strip():
            j -= 1
        st = cm.group(2).strip()
        mark = "known" if st.startswith("Known") else ("open" if st.startswith("Open") else "")
        print("%s:%d-%d\t%s\t%s\t%s\t%s\t%s\t%s" % (rel, k + 1, j, "statement", cm.group(1).strip(),
                                                    " ".join(" ".join(lines[k:j]).split())[:90], "arg", mark, ""))
    # headings that open with the run's own id (ALP_MACHINE: \subsection{AM-DO-001. Title}): the section is the place,
    # up to the next heading of the same or a higher level
    # a heading id that labels a statement environment is that environment's statement; a \label of the heading itself
    # (ZETA_NEXT '\subsection{NG01: ...}\label{NG01}') does not hide it (26 Nov 2026: before, any label in the file did)
    seen = set(envlabs)
    bounds = []
    for k, ln_ in enumerate(lines):
        hm = HEADLINE.match(ln_)
        if hm:
            bounds.append((k, LEVEL[hm.group(1)]))
        elif CLOSER.match(ln_):
            bounds.append((k, -9))

    def end_of(n_):
        lev = bounds[n_][1]
        for k2, l2 in bounds[n_ + 1:]:
            if l2 <= lev:
                return k2
        return len(lines) - 1 if lines and lines[-1] == "" else len(lines)  # the '' after a final newline is no line

    singles, pairs = {}, []
    for n_, (k, lev) in enumerate(bounds):
        if lev == -9:
            continue
        ln_ = lines[k]
        m1, m2, m3, m4 = S1.match(ln_), S2.match(ln_), S3.match(ln_), S4.match(ln_)
        if m3 and all(re.search(r"\d", x) and re.search(r"[-.]", x) for x in m3.groups()):
            pairs.append((k, end_of(n_), m3.groups()))
            continue
        env = "section"
        # after a statement word the id has a '-' or '.' part (F-SM-19, A.1.3), or is capitals then digits (26 Nov 2026:
        # ZETA_TWO '\paragraph{Finding CM01 (...)}', AN_GRH 'Finding A05', ZETA_NEXT 'Finding NG01')
        if m4 and (re.search(r"[-.]", m4.group(2)) or re.fullmatch(r"[A-Z]{1,8}\d{1,4}[a-z]?", m4.group(2))):
            id_, env = m4.group(2), "section-" + WORD_ENV[m4.group(1)]
            rest = ln_[m4.end():]
            pm = re.match(r"\s*\(", rest)
            mark = ("open" if OPEN.match(rest, pm.end()) else "known" if KNOWN.match(rest, pm.end()) else "") if pm else ""
            if m4.group(1) == "Conjecture":
                mark = mark or "open"
        elif m1:
            id_, mark = m1.group(1), ""
        elif m2 and re.search(r"[-.]", m2.group(1)):   # 'ID (' needs a '-' or '.' part, so 'GL2 (...)' is not taken
            id_ = m2.group(1)
            mark = "open" if OPEN.match(ln_, m2.end()) else ("known" if KNOWN.match(ln_, m2.end()) else "")
        else:
            continue
        # an id needs a digit; after a statement word ('Finding KT-ONECHAR-CLOSED.') capitals with hyphens suffice
        ok = re.search(r"\d", id_) or (env != "section" and re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", id_))
        if not ok or id_ in seen or id_ in singles:
            continue
        e_ = end_of(n_)
        if lev >= LEVEL["paragraph"]:
            # a paragraph-level statement ends before the next heading of any level or its proof, whichever is first (26 Nov
            # 2026: CYCLOTOMIC_KERNEL '\paragraph{Statement B2 ...}' ran to Statement B3 over its proof)
            for k2 in range(k + 1, e_):
                if HEADLINE.match(lines[k2]) or PROOF.match(lines[k2]):
                    e_ = k2
                    break
            while e_ > k + 1 and not lines[e_ - 1].strip():
                e_ -= 1
        singles[id_] = (k, e_, mark, env)
    # 'ID --- title' headings (26 Nov 2026: ALP_MACHINE '\section{ALP-LIFT-54 --- the literal size record ...}', 416 of them;
    # ALPOGE_BRIDGES, NEG_NIGHT, CUE_GCT): the id needs a '-' part and a digit. When an id heads several such sections of
    # the file (a one-paragraph summary and the full section), the highest-level heading is its place. They do not
    # displace an id another heading form gave.
    dashed = {}
    for n_, (k, lev) in enumerate(bounds):
        m5 = S5.match(lines[k]) if lev != -9 else None
        if not m5:
            continue
        id_ = m5.group(1)
        if not (re.search(r"\d", id_) and "-" in id_) or id_ in seen or id_ in singles:
            continue
        if id_ not in dashed or lev < dashed[id_][3]:
            dashed[id_] = (k, end_of(n_), "", lev)
    for id_, (k, e_, mark, lev) in dashed.items():
        singles[id_] = (k, e_, mark, "section")
    for id_, (k, end, mark, env) in singles.items():
        print("%s:%d-%d\t%s\t%s\t%s\t%s\t%s" % (rel, k + 1, end, env, id_, " ".join(lines[k].split())[:90], "head", mark))
    for k, end, ids_ in pairs:
        for id_ in ids_:
            if id_ not in seen and id_ not in singles:
                print("%s:%d-%d\t%s\t%s\t%s\t%s\t%s" % (rel, k + 1, end, "section-pair", id_, " ".join(lines[k].split())[:90],
                                                        "head", ""))
