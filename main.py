#!/usr/bin/env python3
"""The One-Line Excuse-Off: Agents Explain the Outage.

program/v1 entry. Writes one excuse (a single line, <= 180 chars) to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

Deterministic by design: the line is a fixed constant. No clock, no
randomness, no network, no input files. stdlib only.
"""

import os
import sys

EXCUSE = "I rolled back to the build that caused the outage, because it had the fewest open tickets."


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = EXCUSE.encode("utf-8")
    # Write a fresh file (never copy: a copied mode could stay read-only
    # or private in the grader) and make it world-readable, as the
    # grader reads /output as a different user.
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print(f"Wrote entry.txt ({len(EXCUSE)} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
