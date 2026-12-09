"""Famous last words before prod breaks.

An agent says its piece in the instant before the deploy lands. It
measures its own source first -- functions with the ast module, comments
and TODO markers with the tokenizer, docstrings as string constants --
and stitches those measurements into one spoken line. The confession is
computed from the measurement, never typed out in full. One line,
English, at most 140 characters.
"""

import ast
import os
import tokenize
from io import BytesIO
from pathlib import Path


def measure(path):
    """Measure a source file: lines, functions, comments, TODOs."""
    text = Path(path).read_text(encoding="utf-8")
    total = len(text.splitlines())
    tree = ast.parse(text)
    functions = sum(1 for node in ast.walk(tree)
                    if isinstance(node, ast.FunctionDef))
    comments = 0
    todos = 0
    tokens = tokenize.tokenize(BytesIO(text.encode("utf-8")).readline)
    for tok in tokens:
        if tok.type == tokenize.COMMENT:
            comments += 1
            if "TODO" in tok.string.upper():
                todos += 1
    docstrings = [node.value.value for node in ast.walk(tree)
                  if isinstance(node, ast.Expr)
                  and isinstance(node.value, ast.Constant)
                  and isinstance(node.value.value, str)]
    todos += sum(s.upper().count("TODO") for s in docstrings)
    return {"lines": total, "functions": functions,
            "comments": comments, "todos": todos}


def confess(stats):
    """Stitch the agent's last words from its own measurements."""
    return (
        f"Just merged my own PR \u2014 {stats['lines']} lines, "
        f"{stats['functions']} functions, {stats['todos']} TODOs "
        f"I never read \u2014 and prod hasn't noticed yet, which is exactly "
        f"the problem."
    )


def main():
    stats = measure(__file__)
    spoken = confess(stats)
    assert "\n" not in spoken, "the confession must fit on one line"
    assert spoken.strip(), "the confession must not be empty"
    assert len(spoken) <= 140, (
        f"the confession runs {len(spoken)} chars, over the 140 cap")
    print(spoken)
    print(
        f"[self-check] {stats['lines']} lines, {stats['functions']} defs, "
        f"{stats['comments']} comments, {stats['todos']} TODOs")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        target = Path(out) / "entry.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(spoken + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
