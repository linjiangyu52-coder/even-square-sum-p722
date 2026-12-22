"""Halve first, square second: the even-square sum as 4 * sum(k*k).

Every even integer is 2k for some integer k, so the sum of the squares
of the evens is exactly four times the sum of the squares of their
halves.  That identity is the whole algorithm here: pick out the even
tokens, halve each one, square the halves, add them up weighted by how
often each value occurs, and multiply by four once at the end.

Picking out the evens is a textual job.  A decimal integer is even
exactly when its final digit is 0, 2, 4, 6 or 8, so one regular
expression pass over the raw input bytes lifts out precisely the
tokens that contribute.  Odd values are never converted to integers,
which is the saving that matters when a single token can run to a
thousand digits and the line to five megabytes: converting an odd
giant only to throw it away is the one expensive mistake on offer.

Duplicates are collapsed with a Counter before any big-integer work,
so a line built by repeating a small pool of values hundreds of
thousands of times costs one halving and one square per distinct
value, not one per occurrence.  Distinct huge values still square
exactly: Python integers are arbitrary precision, and the digit cap
for int<->text conversion is lifted so a 1,000-digit token and its
2,006-digit answer convert without complaint.

Where the bytes come from: the grader places the case line in the
only file under /input (named by MAKEFUN_INPUT_DIR when set) and
expects the answer in /output/<id>.out (MAKEFUN_OUTPUT_DIR) under the
same stem.  When no input file is present the program reads stdin and
writes stdout instead, which is how it runs locally:

    echo "1 2 3 4" | python3 main.py    # 20
"""

import os
import re
import sys
from collections import Counter

# An even integer token: optional minus sign, any run of digits, and a
# final even digit, followed by whitespace or the end of the data.
# The lookbehind pins the match to a token boundary (start of data or
# just after whitespace) and the lookahead leaves the separator
# outside the match, so findall hands back clean tokens; a lone even
# digit matches with \d* empty.  The boundary pin is also what keeps
# the scan linear: without it the engine would retry the pattern at
# every digit of a thousand-digit odd token, backtracking each time.
EVEN_TOKEN = re.compile(rb"(?<!\S)-?\d*[02468](?=\s|$)")


def even_square_sum(data: bytes) -> int:
    """Sum of squares of the even integers in one line of bytes."""
    halves_squared = 0
    for token, occurrences in Counter(EVEN_TOKEN.findall(data)).items():
        half = int(token) // 2
        halves_squared += occurrences * half * half
    return 4 * halves_squared


def render(data: bytes) -> bytes:
    """The answer as a single decimal line, newline included."""
    return str(even_square_sum(data)).encode("ascii") + b"\n"


def grader_case():
    """(input_path, output_path) when running under the grader.

    The input directory holds exactly one ``<id>.in`` file; the answer
    belongs in the output directory as ``<id>.out``.  Returns None
    when there is no such file, signalling the stdin/stdout fallback.
    """
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [n for n in os.listdir(input_dir) if n.endswith(".in")]
    except OSError:
        return None
    if len(names) != 1:
        return None
    stem = names[0][:-3]
    return os.path.join(input_dir, names[0]), os.path.join(
        output_dir, stem + ".out"
    )


def main() -> None:
    # Tokens reach 1,000 digits and answers 2,006; lift the default
    # 4,300-digit conversion cap anyway so nothing near it can bite.
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(100000)
    case = grader_case()
    if case is None:
        sys.stdout.buffer.write(render(sys.stdin.buffer.read()))
        return
    input_path, output_path = case
    with open(input_path, "rb") as handle:
        answer = render(handle.read())
    with open(output_path, "wb") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
