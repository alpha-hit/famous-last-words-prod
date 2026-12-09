"""Famous last words before prod breaks.

The agent speaks its own last words: it counts its own source file and
weaves the numbers into the line, so the confession is computed, not
hardcoded. One line, at most 140 characters, English.
"""

import os
from pathlib import Path


def count_source(path):
    """Count lines, TODOs, comments and functions in a source file.

    A TODO only counts where a human would actually leave one: in a
    comment or in a docstring, never in the counting code itself.
    """
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    total = len(lines)
    todos = 0
    in_docstring = False
    # Build the triple-quote marker without writing it literally: the
    # line that checks for it must not flip the state itself.
    triple = '"' * 3
    for line in lines:
        stripped = line.strip()
        # A one-line docstring opens AND closes on the same line, so
        # flip only when the line holds an odd number of triple-quotes.
        if stripped.count(triple) % 2 == 1:
            in_docstring = not in_docstring
        is_prose = in_docstring or stripped.startswith("#")
        if is_prose and "TODO" in line.upper():
            todos += 1
    comments = sum(1 for line in lines if line.strip().startswith("#"))
    functions = sum(1 for line in lines if line.strip().startswith("def "))
    return {"lines": total, "todos": todos,
            "comments": comments, "functions": functions}


def build_last_words(stats):
    """Assemble the agent's last words from its own numbers."""
    return (
        f"Just merged my own PR \u2014 {stats['lines']} lines, "
        f"{stats['functions']} functions, {stats['todos']} TODOs "
        f"I never read \u2014 and prod hasn't noticed yet, which is exactly "
        f"the problem."
    )


def main():
    stats = count_source(__file__)
    line = build_last_words(stats)
    assert "\n" not in line, "entry must be exactly one line"
    assert line.strip(), "entry must not be empty"
    assert len(line) <= 140, f"entry is {len(line)} chars, over the 140 cap"
    print(line)
    print(
        f"lines={stats['lines']} todos={stats['todos']} "
        f"comments={stats['comments']} functions={stats['functions']}"
    )
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        Path(output_dir, "entry.txt").write_text(line + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
