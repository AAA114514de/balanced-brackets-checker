#!/usr/bin/env python3
"""Balanced brackets checker.

Reads the single ``<id>.in`` file from the input directory and writes
``<id>.out`` to the output directory, with one lowercase ``true`` or
``false`` line per input line.

The input/output directories default to ``/input`` and ``/output`` and can
be overridden with the ``MAKEFUN_INPUT_DIR`` and ``MAKEFUN_OUTPUT_DIR``
environment variables (useful for local testing).

Lines are split only on LF (``b"\\n"``).  Every other character, including
other control or separator characters, is ordinary line content and is
ignored unless it is one of the six bracket characters ``()[]{}``.
"""

import os
import sys

# Translation table mapping bracket bytes to small codes:
#   '(' -> 0, ')' -> 1, '[' -> 2, ']' -> 3, '{' -> 4, '}' -> 5
# LF is kept as itself so it can act as the line separator afterwards.
# Every other byte is deleted by the translate call.  Working on raw bytes
# means multi-byte UTF-8 sequences and characters such as VT, FF, U+0085,
# U+2028, U+2029, NUL, or a BOM are simply ignored, never treated as line
# boundaries.
_TABLE = bytes.maketrans(b"()[]{}", b"\x00\x01\x02\x03\x04\x05")
_DELETE = bytes(
    b for b in range(256) if b not in b"()[]{}\n"
)

# Adjacent matched pairs in coded form, used for fast reduction of long
# lines.
_PAIRS = (b"\x00\x01", b"\x02\x03", b"\x04\x05")

# Lines at least this long (in bracket count) first go through C-speed
# adjacent-pair reduction; shorter lines go straight to the stack loop.
_REDUCE_MIN = 512


def _is_balanced(s):
    """Return True if coded bracket bytes ``s`` are balanced."""
    if not s:
        return True
    if len(s) & 1:
        return False
    # A non-empty balanced sequence starts with an opener (even code)
    # and ends with a closer (odd code).  This O(1) check rejects e.g.
    # long closer-first lines without scanning them.
    if (s[0] & 1) or not (s[-1] & 1):
        return False

    if len(s) >= _REDUCE_MIN:
        # Repeatedly delete adjacent matched pairs.  Deleting such a pair
        # preserves balancedness, and every non-empty balanced sequence
        # contains one, so:
        #   - reducing to empty proves the line is balanced;
        #   - a pass that deletes nothing proves it is not.
        # If a pass deletes only a little (e.g. a deep nest, where each
        # pass removes just the innermost pair), stop reducing and let
        # the linear stack loop below finish the job.
        while s:
            before = len(s)
            for pair in _PAIRS:
                s = s.replace(pair, b"")
            if not s:
                return True
            if len(s) == before:
                return False
            if len(s) > before - before // 8:
                break
        # No parity re-check needed: each deletion removes two codes,
        # so the even length established above is preserved.

    # Iterative stack check.  Openers have even codes, closers odd codes,
    # and a closer's matching opener is ``code - 1``.
    stack = bytearray()
    append = stack.append
    pop = stack.pop
    for code in s:
        if code & 1:
            if stack and stack[-1] == code - 1:
                pop()
            else:
                return False
        else:
            append(code)
    return not stack


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    # The input directory contains exactly one file, named <id>.in.
    # Only regular files with a non-empty stem qualify; anything else in
    # the directory is ignored rather than guessed at.  Visible names win
    # over hidden ones so a stray ".backup.in" cannot shadow the real
    # input, while a hidden file that is the only candidate still works.
    # (Multiple visible candidates should not occur; sorted order keeps
    # the choice deterministic if they do.)
    visible = []
    hidden = []
    for entry in os.scandir(input_dir):
        name = entry.name
        if len(name) > 3 and name.endswith(".in") and entry.is_file():
            (hidden if name.startswith(".") else visible).append(name)
    names = sorted(visible or hidden)
    if not names:
        return 1
    name = names[0]
    stem = name[:-3]

    # Create the output directory up front so an unusable output path
    # fails before the (potentially large) input is processed.
    os.makedirs(output_dir, exist_ok=True)

    with open(os.path.join(input_dir, name), "rb") as f:
        data = f.read()

    if data:
        # Filter to bracket codes plus LF separators in one C-speed pass,
        # then split only on LF.
        filtered = data.translate(_TABLE, _DELETE)
        lines = filtered.split(b"\n")
        if data.endswith(b"\n"):
            # The segment after the final LF is not a line.  (A file
            # ending in two LFs therefore yields a final empty line.)
            lines.pop()
    else:
        # Empty file: zero input lines, hence a zero-byte output file
        # (no trailing LF, since there is no line to terminate).
        lines = []

    out = [
        b"true\n" if _is_balanced(line) else b"false\n" for line in lines
    ]

    with open(os.path.join(output_dir, stem + ".out"), "wb") as f:
        f.write(b"".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
