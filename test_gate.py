#!/usr/bin/env python3
"""Local gate test for the One-Line Excuse-Off entry.

Mirrors the competition gate (from the competition detail + requirements):
  - main.py runs twice (grader runs it twice: run_completes + run_deterministic)
  - each run must exit 0
  - /output/entry.txt must be UTF-8, 1-180 characters, not whitespace-only,
    a single line
  - both runs must produce byte-identical output (determinism)
  - entry.txt must be mode 0644 (grader reads /output as another user)

Runs from cwd=/ with MAKEFUN_OUTPUT_DIR pointed at fresh temp dirs,
like the grader (working directory /, never /bot).
"""

import hashlib
import os
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")


def run_once(out_dir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
    return subprocess.run(
        [sys.executable, "-P", "-s", MAIN],
        cwd="/", env=env, capture_output=True, text=True, timeout=60,
    )


def main():
    results = []
    failures = []

    def check(name, ok, detail=""):
        results.append({"check": name, "pass": bool(ok), "detail": detail})
        if not ok:
            failures.append(name)
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))

    outputs = []
    for i in (1, 2):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "output")
            os.makedirs(out_dir)
            proc = run_once(out_dir)
            check(f"run {i} exit 0", proc.returncode == 0,
                  f"exit={proc.returncode} stderr={proc.stderr.strip()[:200]}")
            if proc.returncode != 0:
                continue
            path = os.path.join(out_dir, "entry.txt")
            check(f"run {i} entry.txt exists", os.path.isfile(path))
            if not os.path.isfile(path):
                continue
            raw = open(path, "rb").read()
            outputs.append(raw)
            mode = stat.S_IMODE(os.stat(path).st_mode)
            check(f"run {i} mode 0644", mode == 0o644, f"mode={oct(mode)}")
            try:
                text = raw.decode("utf-8")
                check(f"run {i} valid UTF-8", True)
            except UnicodeDecodeError as e:
                check(f"run {i} valid UTF-8", False, str(e))
                continue
            check(f"run {i} 1-180 chars", 1 <= len(text) <= 180,
                  f"len={len(text)}")
            check(f"run {i} not whitespace-only", text.strip() != "")
            check(f"run {i} single line", "\n" not in text and "\r" not in text,
                  "contains newline" if ("\n" in text or "\r" in text) else "")

    if len(outputs) == 2:
        check("determinism: two runs byte-identical", outputs[0] == outputs[1],
              f"sha256={hashlib.sha256(outputs[0]).hexdigest()}")
        if outputs[0]:
            text = outputs[0].decode("utf-8")
            print(f"FINAL LINE ({len(text)} chars): {text}")
            print(f"SHA256: {hashlib.sha256(outputs[0]).hexdigest()}")
    else:
        check("determinism: two runs byte-identical", False,
              f"only {len(outputs)} successful run(s)")

    print(f"\n{len(results) - len(failures)}/{len(results)} checks passed")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
