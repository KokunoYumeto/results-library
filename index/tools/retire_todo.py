"""Retire a to-do of the results index that has been done (main only).

usage: python -I -B ~/Documents/results_index/retire_todo.py "<start of the action text>" --why "<what did it>"

The row is removed wherever it is: from every reading slice's make_slice.py (the list element or T.append call whose first
string starts with the given text, located with Python's own parser), from the slices' TODO.tsv, and from the master
TODO.tsv (backed up to master_backups/before_retire_<UTC>). The retirement is logged in RETIRED_TODOS.tsv (when, the text,
what did it). Nothing is removed when the text matches no row or matches rows of more than one action.
Written by main 329fb1e6 (Claude Opus 5.5 at effort max), 26 Nov 2026."""
import ast
import datetime
import glob
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:]]
if not args or "--why" not in args:
    sys.exit(__doc__)
why = args[args.index("--why") + 1]
prefix = [a for i, a in enumerate(args) if a != "--why" and (i == 0 or args[i - 1] != "--why")][0]


def first_string(node):
    """The first string of a to-do row: a list literal ['action ...', ...] (strings may be implicitly concatenated)."""
    if isinstance(node, ast.List) and node.elts and isinstance(node.elts[0], ast.Constant) and isinstance(node.elts[0].value, str):
        return node.elts[0].value
    return None


def cut_script(path):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    lines = src.split("\n")
    offs = [0]
    for l in lines:
        offs.append(offs[-1] + len(l) + 1)
    pos = lambda ln, col: offs[ln - 1] + col
    spans = []
    for node in ast.walk(tree):
        # T.append([...]) as a statement
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and getattr(node.value.func, "attr", "") == "append":
            if node.value.args and (first_string(node.value.args[0]) or "").startswith(prefix):
                spans.append((pos(node.lineno, node.col_offset), pos(node.end_lineno, node.end_col_offset), "stmt"))
        # an element of a list literal (T = [ [...], [...] ])
        if isinstance(node, ast.List):
            for el in node.elts:
                if (first_string(el) or "").startswith(prefix):
                    spans.append((pos(el.lineno, el.col_offset), pos(el.end_lineno, el.end_col_offset), "elt"))
    if not spans:
        return 0
    for a, b, kind in sorted(spans, reverse=True):
        if kind == "elt":
            rest = src[b:]
            k = len(rest) - len(rest.lstrip(" "))
            if rest[k:k + 1] == ",":
                b += k + 1
        else:
            if src[b:b + 1] == "\n":
                b += 1
            a = src.rfind("\n", 0, a) + 1
        src = src[:a] + (("pass  # retired to-do: " + why[:80] + "\n") if kind == "stmt" else "") + src[b:]
    compile(src, path, "exec")
    open(path, "w", encoding="utf-8", newline="\n").write(src)
    return len(spans)


def cut_tsv(path):
    rows = open(path, encoding="utf-8").read().split("\n")
    keep = [rows[0]] + [r for r in rows[1:] if not r.startswith(prefix)]
    n = len(rows) - len(keep)
    if n:
        open(path, "w", encoding="utf-8", newline="\n").write("\n".join(keep))
    return n


master_rows = [r for r in open(os.path.join(HERE, "TODO.tsv"), encoding="utf-8").read().split("\n")[1:] if r.startswith(prefix)]
actions = {r.split("\t")[0] for r in master_rows}
if len(actions) > 1:
    sys.exit("not retired: the text matches %d different actions in the master; give more of it" % len(actions))
st = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
bk = os.path.join(HERE, "master_backups", "before_retire_" + st)
os.makedirs(bk, exist_ok=True)
shutil.copy2(os.path.join(HERE, "TODO.tsv"), bk)
done = {"master": cut_tsv(os.path.join(HERE, "TODO.tsv"))}
for d in sorted(glob.glob(os.path.join(HERE, "staging", "main*"))):
    n1 = cut_tsv(os.path.join(d, "TODO.tsv")) if os.path.exists(os.path.join(d, "TODO.tsv")) else 0
    n2 = sum(cut_script(p) for p in sorted(glob.glob(os.path.join(d, "*.py"))))  # make_slice.py, make_main_sample.py
    if n1 or n2:
        done[os.path.basename(d)] = (n1, n2)
log = os.path.join(HERE, "RETIRED_TODOS.tsv")
new = not os.path.exists(log)
with open(log, "a", encoding="utf-8", newline="\n") as f:
    if new:
        f.write("when\taction_start\twhat_did_it\tremoved_from\n")
    f.write("%s\t%s\t%s\t%s\n" % (st, prefix[:200].replace("\t", " "), why.replace("\t", " "), done))
print("retired:", done)
